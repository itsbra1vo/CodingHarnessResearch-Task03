"""Run one task/configuration in an isolated workspace and save a replayable log."""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import shutil
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import anthropic
from dotenv import load_dotenv

from .agent import DEFAULT_SYSTEM, run_agent
from .tools import run_tests


ROOT = Path(__file__).resolve().parent.parent
LOGS_DIR = ROOT / "logs" / "runs"
RUNS_DIR = ROOT / "runs"
TIMESTAMP_LINE = "Current timestamp (UTC): {timestamp}"


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


TASKS = read_json(ROOT / "configs/tasks.json")
EXPERIMENTS = read_json(ROOT / "configs/experiments.json")


def load_settings() -> tuple[str | None, str | None]:
    """Return (api_key, model). utf-8-sig because Windows editors may add a BOM to .env."""
    load_dotenv(ROOT / ".env", encoding="utf-8-sig", override=True)
    return os.getenv("ANTHROPIC_API_KEY") or None, os.getenv("ANTHROPIC_MODEL") or None


def default_system(experiment_name: str) -> str:
    """Config C is the normal prompt plus one timestamp line on top."""
    if EXPERIMENTS[experiment_name]["timestamp_position"] == "start":
        return TIMESTAMP_LINE + "\n\n" + DEFAULT_SYSTEM
    return DEFAULT_SYSTEM


def make_client(api_key: str) -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=api_key, timeout=120)


def compare_sources(before: Path, after: Path) -> tuple[str, list[dict[str, Any]]]:
    """Return a unified diff and the original file/line of every changed block."""
    diff: list[str] = []
    locations: list[dict[str, Any]] = []
    for new in sorted(after.rglob("*.py")):
        rel = new.relative_to(after).as_posix()
        old_lines = (before / rel).read_text(encoding="utf-8").splitlines()
        new_lines = new.read_text(encoding="utf-8").splitlines()
        diff += difflib.unified_diff(old_lines, new_lines, f"a/{rel}", f"b/{rel}", lineterm="")
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False).get_opcodes():
            if tag != "equal":
                locations.append({"file": rel, "line": i1 + 1, "end_line": max(i1 + 1, i2),
                                  "old": "\n".join(old_lines[i1:i2]), "new": "\n".join(new_lines[j1:j2])})
    return "\n".join(diff), locations


def test_failures(output: str) -> list[dict[str, Any]]:
    """Extract "file.py:line: Error" locations from pytest output."""
    return [{"file": file, "line": int(line), "error": error}
            for file, line, error in re.findall(r"^([\w./\\-]+\.py):(\d+): (\w+)\s*$", output, re.MULTILINE)]


def run_one(
    *, client: anthropic.Anthropic, model: str, task_name: str, experiment_name: str,
    task: str | None = None, system: str | None = None, max_turns: int = 10,
    on_turn: Callable[[dict[str, Any]], None] | None = None,
    runs_dir: Path = RUNS_DIR, logs_dir: Path = LOGS_DIR,
) -> dict[str, Any]:
    """Run the agent on a fresh copy of the task and write its JSON log."""
    task = task or TASKS[task_name]["task"]
    system = system or default_system(experiment_name)
    source = ROOT / TASKS[task_name]["workspace"]
    started_at = datetime.now(timezone.utc)
    run_id = f"{started_at:%Y%m%dT%H%M%S}-{task_name}-{experiment_name}-{uuid.uuid4().hex[:8]}"
    workspace = runs_dir / run_id / "workspace"
    shutil.copytree(source, workspace, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))

    initial_test = run_tests(workspace)
    prices = read_json(ROOT / "configs/model.example.json")["pricing_usd_per_million_tokens"].get(model)
    result = run_agent(client, task=task, workspace=workspace, model=model, run_id=run_id,
                       system=system, max_turns=max_turns, prices=prices, on_turn=on_turn,
                       **EXPERIMENTS[experiment_name])
    diff, locations = compare_sources(source, workspace)
    result = {"run_id": run_id, "started_at": started_at.isoformat(), "task_name": task_name,
              "experiment": experiment_name, "task": task, "system": system, **result,
              "initial_test": initial_test, "failures": test_failures(initial_test["output"]),
              "diff": diff, "bug_locations": locations}
    logs_dir.mkdir(parents=True, exist_ok=True)
    (logs_dir / f"{run_id}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the coding agent on a sample bug.")
    parser.add_argument("--task", choices=TASKS, default="invoice_discount_bug")
    parser.add_argument("--experiment", choices=EXPERIMENTS, action="append", help="Repeat to run several; default B.")
    parser.add_argument("--max-turns", type=int, default=10)
    args = parser.parse_args()
    api_key, model = load_settings()
    if not api_key or not model:
        parser.error("set ANTHROPIC_API_KEY and ANTHROPIC_MODEL in .env")
    ok = True
    for name in args.experiment or ["B"]:
        result = run_one(client=make_client(api_key), model=model, task_name=args.task,
                         experiment_name=name, max_turns=args.max_turns)
        passed = result["test_result"]["passed"] and not result["error"]
        ok = ok and passed
        print(json.dumps({key: result[key] for key in ("run_id", "turns", "stop_reason", "error", "metrics", "bug_locations")}
                         | {"passed": passed}, ensure_ascii=True, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
