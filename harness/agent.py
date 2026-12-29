"""Run a bounded tool-use loop with the Anthropic Messages API."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import anthropic

from .context import build_request, load_project_rules, user_message
from .metrics import summarize, usage_record
from .tools import TOOL_DEFINITIONS, execute_tool, run_tests


DEFAULT_SYSTEM = "You are a coding agent working only inside the provided task workspace. Inspect relevant files, make the smallest correct change, and use run_tests to verify it. When finished, give a concise summary that names the file and line of the bug."


def run_agent(
    client: anthropic.Anthropic,
    *,
    task: str,
    workspace: Path,
    model: str,
    run_id: str,
    max_turns: int = 10,
    max_tokens: int = 8000,
    system: str = DEFAULT_SYSTEM,
    prices: dict[str, float] | None = None,
    cache: bool = True,
    timestamp_position: str = "end",
    on_turn: Callable[[dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    """Run one API request per turn, executing each requested tool call."""
    workspace = workspace.resolve()
    project_rules = load_project_rules(workspace)
    now = lambda: datetime.now(timezone.utc).isoformat()
    messages = [user_message([{"type": "text", "text": task}], timestamp=now(), timestamp_position=timestamp_position)]
    transcript: list[dict[str, Any]] = []
    final_text = ""
    stop_reason = "max_turns"
    error = None

    for turn in range(1, max_turns + 1):
        request = build_request(
            model=model, max_tokens=max_tokens, system=system, tools=TOOL_DEFINITIONS,
            messages=messages, run_id=run_id, timestamp=now(), project_rules=project_rules,
            cache=cache, timestamp_position=timestamp_position,
        )
        started = time.perf_counter()
        try:
            response = client.messages.create(**request)
        except anthropic.APIError as exc:
            # Keep the turns that did complete; the failed one has no usage to record.
            stop_reason = "api_error"
            error = {"type": type(exc).__name__, "message": str(exc)}
            break
        metrics = usage_record(response.usage, (time.perf_counter() - started) * 1000, prices)
        content = [block.to_dict() for block in response.content]
        record = {"turn": turn, "stop_reason": response.stop_reason, "content": content,
                  "metrics": metrics, "tool_results": [], "request": request}
        transcript.append(record)
        messages.append({"role": "assistant", "content": content})
        final_text = "\n".join(block["text"] for block in content if block["type"] == "text")

        calls = [block for block in content if block["type"] == "tool_use"]
        done = response.stop_reason != "tool_use" or not calls
        if not done:
            results = []
            for call in calls:
                result = execute_tool(workspace, call["name"], call["input"])
                record["tool_results"].append({"tool": call["name"], "input": call["input"], "result": result})
                results.append({"type": "tool_result", "tool_use_id": call["id"],
                                "content": json.dumps(result, ensure_ascii=False), "is_error": "error" in result})
            messages.append(user_message(results, timestamp=now(), timestamp_position=timestamp_position))
        if on_turn:
            on_turn(record)
        if done:
            stop_reason = response.stop_reason
            break

    return {
        "model": model,
        "turns": len(transcript),
        "stop_reason": stop_reason,
        "error": error,
        "final_response": final_text,
        # Graded by the harness, not by the model's own claim.
        "test_result": run_tests(workspace),
        "transcript": transcript,
        "metrics": summarize([record["metrics"] for record in transcript]),
    }
