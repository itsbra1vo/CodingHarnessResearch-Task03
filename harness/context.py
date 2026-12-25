"""Build cache-aware Anthropic requests independently from the agent loop."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def load_project_rules(workspace: Path) -> str:
    """Load task-local project rules when present."""
    path = workspace / "AGENTS.md"
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def build_request(
    *, model: str, max_tokens: int, system: str, tools: list[dict[str, Any]],
    messages: list[dict[str, Any]], project_rules: str = "", cache: bool = True,
    timestamp_position: str = "end", tool_order: str = "fixed",
    timestamp: str | None = None,
) -> dict[str, Any]:
    """Return an API request ordered from stable to changing context.

    Anthropic separates tools/system/messages in its API schema. Cache breakpoints
    mark the end of stable tool and system prefixes; history and the latest user
    content remain in messages and are appended by the caller.
    """
    request_tools = deepcopy(tools)
    if tool_order == "reverse":
        request_tools.reverse()
    elif tool_order != "fixed":
        raise ValueError("tool_order must be 'fixed' or 'reverse'")
    if cache and request_tools:
        request_tools[-1]["cache_control"] = {"type": "ephemeral"}

    system_text = system
    timestamp = timestamp or datetime.now(timezone.utc).isoformat()
    if timestamp_position == "start":
        system_text = f"Current timestamp (UTC): {timestamp}\n\n" + system_text
    elif timestamp_position != "end":
        raise ValueError("timestamp_position must be 'start' or 'end'")
    if project_rules.strip():
        system_text += "\n\nProject rules (AGENTS.md):\n" + project_rules.strip()
    if timestamp_position == "end":
        system_text += f"\n\nCurrent timestamp (UTC): {timestamp}"
    request_system: Any = system_text
    if cache:
        request_system = [{"type": "text", "text": system_text, "cache_control": {"type": "ephemeral"}}]

    return {
        "model": model,
        "max_tokens": max_tokens,
        "tools": request_tools,
        "system": request_system,
        "messages": deepcopy(messages),
    }
