"""Run a bounded tool-use loop with the Anthropic Messages API."""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from typing import Any

import anthropic
from dotenv import load_dotenv

from .tools import TOOL_DEFINITIONS, execute_tool, run_tests
from .context import build_request, load_project_rules
from .metrics import summarize, usage_record


DEFAULT_SYSTEM = "You are a coding agent working only inside the provided task workspace. Inspect relevant files, make the smallest correct change, and use run_tests to verify it. When finished, give a concise summary."


def run_agent(
    client: anthropic.Anthropic,
    *,
    task: str,
    workspace: Path,
    model: str,
    max_turns: int = 8,
    max_tokens: int = 2048,
    system: str = DEFAULT_SYSTEM,
    prices: dict[str, float] | None = None,
    cache: bool = True,
    timestamp_position: str = "end",
    tool_order: str = "fixed",
    trim_old_tool_outputs: bool = False,
) -> dict[str, Any]:
    """Run one API request per turn, executing each requested tool call."""
    if max_turns < 1:
        raise ValueError("max_turns must be at least 1")

    workspace = workspace.resolve()
    messages: list[dict[str, Any]] = [{"role": "user", "content": task}]
    transcript: list[dict[str, Any]] = []
    final_text = ""
    stop_reason = "max_turns"
    project_rules = load_project_rules(workspace)
    usage_records: list[dict[str, Any]] = []
    run_timestamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

    for turn in range(1, max_turns + 1):
        request_messages = messages
        if trim_old_tool_outputs:
            request_messages = json.loads(json.dumps(messages))
            result_locations = [(mi, ci) for mi, message in enumerate(request_messages)
                                if message.get("role") == "user" and isinstance(message.get("content"), list)
                                for ci, block in enumerate(message["content"])
                                if isinstance(block, dict) and block.get("type") == "tool_result"]
            for mi, ci in result_locations[:-2]:
                block = request_messages[mi]["content"][ci]
                block["content"] = "[Older tool output omitted from history.]"
        request = build_request(model=model, max_tokens=max_tokens, system=system,
                                tools=TOOL_DEFINITIONS, messages=request_messages,
                                project_rules=project_rules, cache=cache,
                                timestamp_position=timestamp_position, tool_order=tool_order,
                                timestamp=run_timestamp)
        started = time.perf_counter()
        response = client.messages.create(**request)
        metrics = usage_record(response.usage, (time.perf_counter() - started) * 1000, prices)
        usage_records.append(metrics)
        content = [block.model_dump() for block in response.content]
        transcript.append({"turn": turn, "stop_reason": response.stop_reason, "content": content,
                           "usage": response.usage.model_dump(), "metrics": metrics,
                           "request": request})
        messages.append({"role": "assistant", "content": content})
        final_text = "\n".join(block.text for block in response.content if getattr(block, "type", None) == "text")

        calls = [block for block in response.content if getattr(block, "type", None) == "tool_use"]
        if response.stop_reason != "tool_use" or not calls:
            stop_reason = response.stop_reason or "completed"
            break

        results = []
        for call in calls:
            result = execute_tool(workspace, call.name, call.input)
            transcript[-1].setdefault("tool_results", []).append({"tool": call.name, "input": call.input, "result": result})
            results.append({"type": "tool_result", "tool_use_id": call.id, "content": json.dumps(result, ensure_ascii=False)})
        messages.append({"role": "user", "content": results})

    # Grade the workspace after the model has finished or exhausted its turn budget.
    grading = run_tests(workspace)
    return {
        "model": model,
        "turns": len(transcript),
        "stop_reason": stop_reason,
        "final_response": final_text,
        "test_result": grading,
        "transcript": transcript,
        "metrics": summarize(usage_records),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a Claude coding agent in a bounded task workspace.")
    parser.add_argument("--task", required=True, help="Natural-language task for the agent.")
    parser.add_argument("--workspace", type=Path, default=Path("tasks/cart_total_bug"), help="Task root directory (default: tasks/cart_total_bug).")
    parser.add_argument("--model", default=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5"))
    parser.add_argument("--max-turns", type=int, default=8)
    parser.add_argument("--max-tokens", type=int, default=2048)
    parser.add_argument("--output", type=Path, help="Optional JSON result file.")
    parser.add_argument("--pricing", type=Path, help="Optional JSON rates per million tokens: input, cache_read, cache_write, output.")
    parser.add_argument("--no-cache", action="store_true", help="Disable prompt cache breakpoints.")
    parser.add_argument("--experiment", choices=("baseline", "A", "B", "C", "D"), default="baseline",
                        help="Load one of the controlled experiment configurations in configs/experiments.json.")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        parser.error("ANTHROPIC_API_KEY is not set; add it to the environment or local .env file")
    workspace = args.workspace.resolve()
    if not workspace.is_dir():
        parser.error(f"workspace directory does not exist: {workspace}")

    pricing_data = json.loads(args.pricing.read_text(encoding="utf-8")) if args.pricing else None
    prices = pricing_data.get("pricing_usd_per_million_tokens", pricing_data) if pricing_data else None
    experiment_path = Path(__file__).resolve().parent.parent / "configs" / "experiments.json"
    experiments = json.loads(experiment_path.read_text(encoding="utf-8"))
    experiment = experiments[args.experiment]
    result = run_agent(
        anthropic.Anthropic(api_key=api_key),
        task=args.task,
        workspace=workspace,
        model=args.model,
        max_turns=args.max_turns,
        max_tokens=args.max_tokens,
        prices=prices,
        cache=experiment["cache"] and not args.no_cache,
        timestamp_position=experiment["timestamp_position"],
        tool_order=experiment["tool_order"],
        trim_old_tool_outputs=experiment["trim_old_tool_outputs"],
    )
    serialized = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "transcript"}, ensure_ascii=False, indent=2))
    return 0 if result["test_result"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
