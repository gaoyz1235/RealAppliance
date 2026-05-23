"""Benchmark for Task 2: Open Planning."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from tqdm import tqdm

from benchmark_utils import (
    ROOT_DIR,
    build_image_content,
    encode_image,
    get_gpt_answer,
    get_human_prompt,
    llm_response,
    load_tasks,
    parse_action_plan,
    pdf_to_images,
    resolve_path,
    save_json,
)


def normalize_action(action: str) -> str:
    action = action.strip().lower()
    action = action.replace("，", ",")
    action = re.sub(r"\s+", "", action)
    return action


def evaluate_plan(pred_actions: list[str], gt_actions: list[str]) -> dict:
    gt_norm = [normalize_action(action) for action in gt_actions]
    pred_norm = [normalize_action(action) for action in pred_actions]

    matched_steps = 0
    for idx, gt_step in enumerate(gt_norm):
        if idx < len(pred_norm) and pred_norm[idx] == gt_step:
            matched_steps += 1

    step_acc = matched_steps / len(gt_norm) if gt_norm else 0.0
    exact_match = pred_norm == gt_norm

    return {
        "exact_match": exact_match,
        "step_accuracy": step_acc,
        "matched_steps": matched_steps,
        "gt_steps": len(gt_norm),
        "pred_steps": len(pred_norm),
    }


def run_task(task: dict, model: str, cache_root: Path) -> dict:
    task_id = task["id"]
    prompt = get_human_prompt(task).replace("<image>", "").strip()
    gt_actions = parse_action_plan(get_gpt_answer(task))
    pdf_path = resolve_path(task["pdf"])

    content: list[dict] = []
    for image_rel in task.get("image", []):
        image_path = resolve_path(image_rel)
        encoded = encode_image(image_path)
        content.append({"type": "text", "text": "Observation image:"})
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
    content.extend(build_image_content(manual_pages, detail="low"))
    content.append({"type": "text", "text": prompt})

    messages = [{"role": "user", "content": content}]
    raw_response = llm_response(messages, model=model)
    pred_actions = parse_action_plan(raw_response)

    metrics = evaluate_plan(pred_actions, gt_actions)
    return {
        "id": task_id,
        "pdf": str(pdf_path),
        "gt_plan": gt_actions,
        "pred_plan": pred_actions,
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
        "mean_step_accuracy": sum(item["step_accuracy"] for item in results) / total,
    }


def filter_by_manual_id(tasks: list[dict], manual_id: str) -> list[dict]:
    return [task for task in tasks if task["id"].startswith(manual_id)]


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark Task 2: Open Planning")
    parser.add_argument("--llm", default="gpt-4o-mini", type=str)
    parser.add_argument("--manual_id", default="", type=str)
    args = parser.parse_args()

    tasks = load_tasks(ROOT_DIR / "task_2_open_planning.json")
    if args.manual_id:
        tasks = filter_by_manual_id(tasks, args.manual_id)

    output_dir = ROOT_DIR / "result" / f"{args.llm}_task2"
    if args.manual_id:
        output_dir = output_dir / args.manual_id
    cache_root = output_dir / "pdf_cache"
    output_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for task in tqdm(tasks, desc="Task2"):
        try:
            result = run_task(task, args.llm, cache_root)
            results.append(result)
            save_json(output_dir / "detailed_results.json", results)
        except Exception as exc:  # noqa: BLE001
            results.append({"id": task.get("id"), "error": str(exc)})
            save_json(output_dir / "detailed_results.json", results)

    summary = summarize([item for item in results if "error" not in item])
    save_json(output_dir / "summary.json", summary)
    save_json(ROOT_DIR / f"benchmark_task2_{args.llm}.json", summary)

    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
