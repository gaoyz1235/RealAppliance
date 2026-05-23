"""Benchmark for Task 3: Part Alignment."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from tqdm import tqdm

from benchmark_utils import (
    ROOT_DIR,
    build_image_content,
    compute_iou,
    encode_image,
    get_gpt_answer,
    get_human_prompt,
    llm_response,
    load_tasks,
    parse_bbox,
    pdf_to_images,
    resolve_path,
    save_json,
)

IOU_THRESHOLD = 0.5


def evaluate_bbox(pred_bbox: list[int] | None, gt_bbox: list[int]) -> dict:
    if pred_bbox is None:
        return {"valid_prediction": False, "iou": 0.0, "success": False}

    iou = compute_iou(pred_bbox, gt_bbox)
    return {
        "valid_prediction": True,
        "iou": iou,
        "success": iou >= IOU_THRESHOLD,
    }


def run_task(task: dict, model: str, cache_root: Path) -> dict:
    task_id = task["id"]
    prompt = get_human_prompt(task)
    gt_bbox = parse_bbox(get_gpt_answer(task))
    if gt_bbox is None:
        raise ValueError(f"Invalid ground-truth bbox for task {task_id}")

    pdf_path = resolve_path(task["pdf"])
    content: list[dict] = []

    for image_rel in task.get("image", []):
        image_path = resolve_path(image_rel)
        encoded = encode_image(image_path)
        content.append({"type": "text", "text": f"Camera image ({image_path.name}):"})
        content.append(
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/png;base64,{encoded}",
                    "detail": "low",
                },
            }
        )

    manual_pages = pdf_to_images(pdf_path, cache_dir=cache_root / task_id / "manual")
    content.append({"type": "text", "text": "Manual reference pages:"})
    content.extend(build_image_content(manual_pages, detail="low"))
    content.append({"type": "text", "text": prompt})

    messages = [{"role": "user", "content": content}]
    raw_response = llm_response(messages, model=model)
    pred_bbox = parse_bbox(raw_response)

    metrics = evaluate_bbox(pred_bbox, gt_bbox)
    return {
        "id": task_id,
        "pdf": str(pdf_path),
        "gt_bbox": gt_bbox,
        "pred_bbox": pred_bbox,
        "raw_response": raw_response,
        **metrics,
    }


def summarize(results: list[dict]) -> dict:
    total = len(results)
    if total == 0:
        return {"total": 0, "iou_threshold": IOU_THRESHOLD}

    valid = [item for item in results if item.get("valid_prediction")]
    return {
        "total": total,
        "iou_threshold": IOU_THRESHOLD,
        "valid_prediction_count": len(valid),
        "success_count": sum(1 for item in results if item.get("success")),
        "success_rate": sum(1 for item in results if item.get("success")) / total,
        "mean_iou": sum(item.get("iou", 0.0) for item in results) / total,
        "mean_iou_valid_only": (sum(item["iou"] for item in valid) / len(valid)) if valid else 0.0,
    }


def filter_by_manual_id(tasks: list[dict], manual_id: str) -> list[dict]:
    return [task for task in tasks if task["id"].startswith(manual_id)]


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark Task 3: Part Alignment")
    parser.add_argument("--llm", default="gpt-4o-mini", type=str)
    parser.add_argument("--manual_id", default="", type=str)
    args = parser.parse_args()

    tasks = load_tasks(ROOT_DIR / "task_3_part_alignment.json")
    if args.manual_id:
        tasks = filter_by_manual_id(tasks, args.manual_id)

    output_dir = ROOT_DIR / "result" / f"{args.llm}_task3"
    if args.manual_id:
        output_dir = output_dir / args.manual_id
    cache_root = output_dir / "pdf_cache"
    output_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for task in tqdm(tasks, desc="Task3"):
        try:
            result = run_task(task, args.llm, cache_root)
            results.append(result)
            save_json(output_dir / "detailed_results.json", results)
        except Exception as exc:  # noqa: BLE001
            results.append({"id": task.get("id"), "error": str(exc)})
            save_json(output_dir / "detailed_results.json", results)

    summary = summarize([item for item in results if "error" not in item])
    save_json(output_dir / "summary.json", summary)
    save_json(ROOT_DIR / f"benchmark_task3_{args.llm}.json", summary)

    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
