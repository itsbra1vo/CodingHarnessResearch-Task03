"""Run isolated task/configuration/repetition experiments."""

from __future__ import annotations

import argparse
import difflib
import json
import shutil
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import anthropic
from dotenv import load_dotenv

from .agent import run_agent


ROOT = Path(__file__).resolve().parent.parent


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _tree_diff(before: Path, after: Path) -> str:
    """Create a unified diff for changed, added, and removed text files."""
    old_files = {p.relative_to(before) for p in before.rglob("*") if p.is_file()}
    new_files = {p.relative_to(after) for p in after.rglob("*") if p.is_file()}
    chunks: list[str] = []
    for rel in sorted(old_files | new_files, key=str):
        old = before / rel
        new = after / rel
        old_lines = old.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True) if old.exists() else []
        new_lines = new.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True) if new.exists() else []
        chunks.extend(difflib.unified_diff(old_lines, new_lines, fromfile=f"a/{rel}", tofile=f"b/{rel}"))
    return "".join(chunks)


def run_one(
    *, client: anthropic.Anthropic, task_name: str, task_config: dict[str, Any],
    experiment_name: str, experiment: dict[str, Any], iteration: int,
    model: str, max_turns: int, max_tokens: int, prices: dict[str, float] | None,
    runs_dir: Path, logs_dir: Path,
) -> dict[str, Any]:
    run_id = f"{task_name}-{experiment_name}-i{iteration}-{datetime.now(timezone.utc):%Y%m%dT%H%M%S}-{uuid.uuid4().hex[:8]}"
    run_dir = runs_dir / run_id
    workspace = run_dir / "workspace"
    source = (ROOT / task_config["workspace"]).resolve()
    if not source.is_dir():
        raise FileNotFoundError(f"task workspace does not exist: {source}")
    run_dir.mkdir(parents=True, exist_ok=False)
    shutil.copytree(source, workspace)

    try:
        result = run_agent(
            client,
            task=task_config["task"],
            workspace=workspace,
            model=model,
            max_turns=max_turns,
            max_tokens=max_tokens,
            prices=prices,
            cache=experiment["cache"],
            timestamp_position=experiment["timestamp_position"],
            tool_order=experiment["tool_order"],
            trim_old_tool_outputs=experiment["trim_old_tool_outputs"],
        )
    except Exception as exc:
        result = {
            "model": model,
            "turns": 0,
            "stop_reason": "api_error",
            "final_response": "",
            "test_result": {"passed": False, "not_run": True},
            "transcript": [],
            "metrics": {"input_tokens": 0, "cache_read_input_tokens": 0,
                        "cache_creation_input_tokens": 0, "output_tokens": 0,
                        "latency_ms": 0, "estimated_cost_usd": None},
            "error": {"type": type(exc).__name__, "message": str(exc)},
        }
    result.update({
        "run_id": run_id,
        "task_name": task_name,
        "experiment": experiment_name,
        "iteration": iteration,
        "request_task": task_config["task"],
        "workspace": str(workspace),
        "diff": _tree_diff(source, workspace),
    })
    log_path = logs_dir / f"{run_id}.json"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {key: result[key] for key in (
        "run_id", "task_name", "experiment", "iteration", "turns", "metrics", "test_result"
    )} | {"log": str(log_path), **({"error": result["error"]} if "error" in result else {})}


def main() -> int:
    parser = argparse.ArgumentParser(description="Run isolated coding-agent experiments.")
    parser.add_argument("--tasks", type=Path, default=ROOT / "configs/tasks.json")
    parser.add_argument("--experiments", type=Path, default=ROOT / "configs/experiments.json")
    parser.add_argument("--pricing", type=Path, default=ROOT / "configs/model.example.json")
    parser.add_argument("--task", action="append", dest="task_names", help="Task key; repeat to select several.")
    parser.add_argument("--experiment", action="append", dest="experiment_names", help="Config key; repeat to select several.")
    parser.add_argument("--iterations", type=int, default=1)
    parser.add_argument("--all", action="store_true", help="Run every task/configuration/iteration combination.")
    parser.add_argument("--model", default=None)
    parser.add_argument("--max-turns", type=int, default=8)
    parser.add_argument("--max-tokens", type=int, default=2048)
    parser.add_argument("--runs-dir", type=Path, default=ROOT / "runs")
    parser.add_argument("--logs-dir", type=Path, default=ROOT / "logs/experiments")
    args = parser.parse_args()
    if args.iterations < 1:
        parser.error("--iterations must be at least 1")

    load_dotenv(ROOT / ".env")
    tasks = _read_json(args.tasks)
    experiments = _read_json(args.experiments)
    pricing_data = _read_json(args.pricing) if args.pricing else None
    prices = pricing_data.get("pricing_usd_per_million_tokens", pricing_data) if pricing_data else None
    task_names = args.task_names or list(tasks)
    experiment_names = args.experiment_names or (list(experiments) if args.all else ["baseline"])
    unknown_tasks = set(task_names) - set(tasks)
    unknown_experiments = set(experiment_names) - set(experiments)
    if unknown_tasks or unknown_experiments:
        parser.error(f"unknown tasks={sorted(unknown_tasks)}, experiments={sorted(unknown_experiments)}")
    if not args.all and (len(task_names) != 1 or len(experiment_names) != 1 or args.iterations != 1):
        parser.error("estimate mode runs one task, one configuration, and one iteration; use --all for a matrix")

    import os
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        parser.error("ANTHROPIC_API_KEY is not set; add it to the environment or local .env file")
    model = args.model or os.getenv("ANTHROPIC_MODEL") or "claude-sonnet-4-5"
    client = anthropic.Anthropic(api_key=api_key)
    summaries = []
    for task_name in task_names:
        for experiment_name in experiment_names:
            for iteration in range(1, args.iterations + 1):
                summaries.append(run_one(
                    client=client, task_name=task_name, task_config=tasks[task_name],
                    experiment_name=experiment_name, experiment=experiments[experiment_name],
                    iteration=iteration, model=model, max_turns=args.max_turns,
                    max_tokens=args.max_tokens, prices=prices,
                    runs_dir=args.runs_dir.resolve(), logs_dir=args.logs_dir.resolve(),
                ))
    total_cost = sum(item["metrics"].get("estimated_cost_usd") or 0 for item in summaries)
    print(json.dumps({"runs": summaries, "estimated_total_cost_usd": round(total_cost, 8)}, ensure_ascii=False, indent=2))
    return 0 if all(item["test_result"]["passed"] for item in summaries) else 1


if __name__ == "__main__":
    raise SystemExit(main())
