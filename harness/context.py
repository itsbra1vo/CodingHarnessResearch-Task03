"""Build Anthropic requests; the layout here is what the experiments vary."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

EPHEMERAL = {"type": "ephemeral"}


def load_project_rules(workspace: Path) -> str:
    """Load task-local project rules when present."""
    path = workspace / "AGENTS.md"
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def user_message(blocks: list[dict[str, Any]], *, timestamp: str, timestamp_position: str) -> dict[str, Any]:
    """Create a user turn. In "end" mode the timestamp is appended here and never rewritten."""
    if timestamp_position == "end":
        blocks = [*blocks, {"type": "text", "text": f"Current timestamp (UTC): {timestamp}"}]
    return {"role": "user", "content": blocks}


def build_request(
    *, model: str, max_tokens: int, system: str, tools: list[dict[str, Any]],
    messages: list[dict[str, Any]], run_id: str, timestamp: str,
    project_rules: str = "", cache: bool = True, timestamp_position: str = "end",
) -> dict[str, Any]:
    """Return one Messages API request (rendered as tools -> system -> messages).

    run_id sits at the top of the system prompt so runs never share a cache entry.
    There is no breakpoint on the tools: that prefix has no run_id and could be
    reused by another run. In "start" mode the changing timestamp comes first,
    which invalidates the system prompt and the whole history on every turn.
    """
    if timestamp_position not in {"start", "end"}:
        raise ValueError("timestamp_position must be 'start' or 'end'")
    text = f"run_id: {run_id}\n\n{system}"
    if project_rules.strip():
        text += "\n\nProject rules (AGENTS.md):\n" + project_rules.strip()
    if timestamp_position == "start":
        text = f"Current timestamp (UTC): {timestamp}\n\n{text}"
    system_block: dict[str, Any] = {"type": "text", "text": text}
    messages = deepcopy(messages)
    if cache:
        system_block["cache_control"] = EPHEMERAL
        messages[-1]["content"][-1]["cache_control"] = EPHEMERAL
    return {
        "model": model,
        "max_tokens": max_tokens,
        # Thinking blocks are bound to an unchanged system prompt, which config B
        # deliberately changes. Off for every config so the comparison stays fair.
        "thinking": {"type": "disabled"},
        "tools": deepcopy(tools),
        "system": [system_block],
        "messages": messages,
    }
