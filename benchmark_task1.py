"""Benchmark for Task 1: Key Page Finding."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from tqdm import tqdm

from benchmark_utils import (
    ROOT_DIR,
    build_image_content,
    get_gpt_answer,
    get_human_prompt,
    llm_response,
    load_tasks,
    parse_int_list,
    pdf_to_images,
    resolve_path,
    save_json,
)


def evaluate_keypage(pred_pages: list[int], gt_pages: list[int]) -> dict:
    pred_set = set(pred_pages)
    gt_set = set(gt_pages)
    tp = len(pred_set & gt_set)
    fp = len(pred_set - gt_set)
    fn = len(gt_set - pred_set)

    precision = tp / (tp + fp) if (tp + fp) else 1.0
    recall = tp / (tp + fn) if (tp + fn) else 1.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0

    return {
        "exact_match": pred_set == gt_set,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }


def run_task(task: dict, model: str, cache_root: Path) -> dict:
    task_id = task["id"]
    prompt = get_human_prompt(task)
    gt_pages = parse_int_list(get_gpt_answer(task))
    pdf_path = resolve_path(task["pdf"])

    page_images = pdf_to_images(pdf_path, cache_dir=cache_root / task_id)
    content = build_image_content(page_images, detail="low")
    content.append({"type": "text", "text": prompt})

    messages = [{"role": "user", "content": content}]
    raw_response = llm_response(messages, model=model)
    pred_pages = parse_int_list(raw_response)

    metrics = evaluate_keypage(pred_pages, gt_pages)
    return {
        "id": task_id,
        "pdf": str(pdf_path),
        "num_pages": len(page_images),
        "gt_pages": gt_pages,
        "pred_pages": pred_pages,
        "raw_response": raw_response,
        **metrics,
    }


def summarize(results: list[dict]) -> dict:
    total = len(results)
    if total == 0:
        return {"total": 0}

    return {
        "total": total,
        "exact_match_count": sum(1 for item in results if item["exact_match"]),
        "exact_match_rate": sum(1 for item in results if item["exact_match"]) / total,
        "mean_precision": sum(item["precision"] for item in results) / total,
        "mean_recall": sum(item["recall"] for item in results) / total,
        "mean_f1": sum(item["f1"] for item in results) / total,
    }


def filter_by_manual_id(tasks: list[dict], manual_id: str) -> list[dict]:
    return [task for task in tasks if task["id"].startswith(manual_id)]


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark Task 1: Key Page Finding")
    parser.add_argument("--llm", default="gpt-4o-mini", type=str)
    parser.add_argument("--manual_id", default="", type=str)
    args = parser.parse_args()

    tasks = load_tasks(ROOT_DIR / "task_1_keypage.json")
    if args.manual_id:
        tasks = filter_by_manual_id(tasks, args.manual_id)

    output_dir = ROOT_DIR / "result" / f"{args.llm}_task1"
    if args.manual_id:
        output_dir = output_dir / args.manual_id
    cache_root = output_dir / "pdf_cache"
    output_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for task in tqdm(tasks, desc="Task1"):
        try:
            result = run_task(task, args.llm, cache_root)
            results.append(result)
            save_json(output_dir / "detailed_results.json", results)
        except Exception as exc:  # noqa: BLE001
            results.append({"id": task.get("id"), "error": str(exc)})
            save_json(output_dir / "detailed_results.json", results)

    summary = summarize([item for item in results if "error" not in item])
    save_json(output_dir / "summary.json", summary)
    save_json(ROOT_DIR / f"benchmark_task1_{args.llm}.json", summary)

    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
