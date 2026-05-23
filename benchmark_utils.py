"""Shared utilities for Task 1/2/3 benchmark scripts."""

from __future__ import annotations

import ast
import base64
import json
import os
import re
from pathlib import Path
from typing import Any

try:
    import fitz  # PyMuPDF
except ImportError as exc:
    raise ImportError("Please install pymupdf: pip install pymupdf") from exc

from openai import OpenAI
from PIL import Image


ROOT_DIR = Path(__file__).resolve().parent


def resolve_path(path_str: str) -> Path:
    """Resolve dataset-relative paths (handles Windows-style separators)."""
    normalized = path_str.replace("\\", os.sep)
    candidate = ROOT_DIR / normalized
    if candidate.exists():
        return candidate

    # Task 2 references manuals_pdfs_only; fall back to manuals_pdfs.
    alt = normalized.replace("manuals_pdfs_only", "manuals_pdfs")
    alt_candidate = ROOT_DIR / alt
    if alt_candidate.exists():
        return alt_candidate

    return candidate


def load_tasks(json_path: str | Path) -> list[dict[str, Any]]:
    with open(json_path, "r", encoding="utf-8") as file:
        return json.load(file)


def encode_image(image_path: str | Path) -> str:
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def pdf_to_images(
    pdf_path: str | Path,
    cache_dir: str | Path | None = None,
    dpi: int = 150,
) -> list[Path]:
    """Convert a PDF into PNG images, one file per page."""
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if cache_dir is None:
        cache_dir = ROOT_DIR / "cache" / pdf_path.stem
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(pdf_path)
    image_paths: list[Path] = []
    matrix = fitz.Matrix(dpi / 72, dpi / 72)

    for page_idx in range(len(doc)):
        out_path = cache_dir / f"page_{page_idx:03d}.png"
        if not out_path.exists():
            pix = doc[page_idx].get_pixmap(matrix=matrix, alpha=False)
            pix.save(out_path)
        image_paths.append(out_path)

    doc.close()
    return image_paths


def build_image_content(image_paths: list[Path], detail: str = "low") -> list[dict[str, Any]]:
    content: list[dict[str, Any]] = []
    for idx, image_path in enumerate(image_paths, start=1):
        encoded = encode_image(image_path)
        content.append({"type": "text", "text": f"Image{idx}:"})
        content.append(
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/png;base64,{encoded}",
                    "detail": detail,
                },
            }
        )
    return content


def llm_response(
    messages: list[dict[str, Any]],
    model: str,
    api_key: str | None = None,
    base_url: str | None = None,
) -> str:
    """Call an OpenAI-compatible vision API."""
    client = OpenAI(
        api_key=api_key or os.environ.get("OPENAI_API_KEY"),
        base_url=base_url or os.environ.get("OPENAI_BASE_URL"),
    )
    response = client.chat.completions.create(model=model, messages=messages)
    return response.choices[0].message.content or ""


def parse_int_list(text: str) -> list[int]:
    """Parse a list of integers from model output or ground truth."""
    text = text.strip()
    if text.lower() in {"none", "null", ""}:
        return []

    bracket_match = re.search(r"\[[^\]]*\]", text)
    if bracket_match:
        try:
            values = ast.literal_eval(bracket_match.group())
            if isinstance(values, int):
                return [values]
            if isinstance(values, list):
                return [int(v) for v in values]
        except (SyntaxError, ValueError, TypeError):
            pass

    image_indices = re.findall(r"Image(\d+)", text, flags=re.IGNORECASE)
    if image_indices:
        return sorted({int(idx) - 1 for idx in image_indices})

    return []


def parse_bbox(text: str) -> list[int] | None:
    match = re.search(r"\[\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*\]", text)
    if not match:
        return None
    return [int(match.group(i)) for i in range(1, 5)]


def parse_action_plan(text: str) -> list[str]:
    actions: list[str] = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("```"):
            continue
        actions.append(line)
    return actions


def compute_iou(box_a: list[int], box_b: list[int]) -> float:
    ax1, ay1, ax2, ay2 = box_a
    bx1, by1, bx2, by2 = box_b

    inter_x1 = max(ax1, bx1)
    inter_y1 = max(ay1, by1)
    inter_x2 = min(ax2, bx2)
    inter_y2 = min(ay2, by2)

    if inter_x2 <= inter_x1 or inter_y2 <= inter_y1:
        return 0.0

    inter_area = (inter_x2 - inter_x1) * (inter_y2 - inter_y1)
    area_a = max(0, ax2 - ax1) * max(0, ay2 - ay1)
    area_b = max(0, bx2 - bx1) * max(0, by2 - by1)
    union = area_a + area_b - inter_area
    if union <= 0:
        return 0.0
    return inter_area / union


def save_json(path: str | Path, data: Any) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def get_human_prompt(task: dict[str, Any]) -> str:
    for turn in task["conversations"]:
        if turn["from"] == "human":
            return turn["value"]
    raise KeyError(f"No human prompt found for task {task.get('id')}")


def get_gpt_answer(task: dict[str, Any]) -> str:
    for turn in task["conversations"]:
        if turn["from"] == "gpt":
            return turn["value"]
    raise KeyError(f"No ground truth found for task {task.get('id')}")
