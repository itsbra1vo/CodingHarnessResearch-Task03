"""File and test tools exposed to the coding agent."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Any


TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "read_file",
        "description": "Read a UTF-8 text file inside the task workspace.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Path relative to the task workspace."}},
            "required": ["path"],
        },
    },
    {
        "name": "edit_file",
        "description": "Replace the complete contents of a UTF-8 text file inside the task workspace.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Path relative to the task workspace."},
                "content": {"type": "string", "description": "New complete file contents."},
            },
            "required": ["path", "content"],
        },
    },
    {
        "name": "run_tests",
        "description": "Run pytest in the task workspace. Optionally select a test path inside that workspace.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Optional test file or directory, relative to the task workspace."}},
            "additionalProperties": False,
        },
    },
]


def _resolve(root: Path, relative_path: str) -> Path:
    """Resolve a tool path and reject traversal or symlink escapes."""
    candidate = (root / relative_path).resolve()
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise ValueError("path must stay inside the task workspace") from exc
    return candidate


def read_file(root: Path, path: str) -> dict[str, Any]:
    target = _resolve(root, path)
    if not target.is_file():
        raise FileNotFoundError(f"file not found: {path}")
    return {"path": path, "content": target.read_text(encoding="utf-8")}


def edit_file(root: Path, path: str, content: str) -> dict[str, Any]:
    target = _resolve(root, path)
    if not target.is_file():
        raise FileNotFoundError(f"file not found: {path}")
    if target.name.startswith("test_"):
        raise ValueError("test files are read-only; fix the source code instead")
    target.write_text(content, encoding="utf-8", newline="")
    return {"path": path, "written": True, "characters": len(content)}


def run_tests(root: Path, path: str | None = None, timeout: int = 30) -> dict[str, Any]:
    command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    if path:
        target = _resolve(root, path)
        if not target.exists():
            raise FileNotFoundError(f"test path not found: {path}")
        command.append(str(target))
    # Code under test is model-written: do not hand it the API key.
    env = {key: value for key, value in os.environ.items() if not key.startswith("ANTHROPIC_")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    try:
        result = subprocess.run(
            command,
            cwd=root,
            env=env,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=timeout,
            check=False,
        )
        output = (result.stdout + result.stderr).strip()
        return {"command": " ".join(command), "exit_code": result.returncode, "passed": result.returncode == 0, "output": output[-12000:]}
    except subprocess.TimeoutExpired as exc:
        output = "".join(part.decode(errors="replace") if isinstance(part, bytes) else (part or "") for part in (exc.stdout, exc.stderr))
        return {"command": " ".join(command), "exit_code": None, "passed": False, "timed_out": True, "output": output[-12000:]}


def execute_tool(root: Path, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    try:
        if name == "read_file":
            return read_file(root, arguments["path"])
        if name == "edit_file":
            return edit_file(root, arguments["path"], arguments["content"])
        if name == "run_tests":
            return run_tests(root, arguments.get("path"))
        return {"error": f"unknown tool: {name}"}
    except (KeyError, TypeError, ValueError, OSError) as exc:
        return {"error": f"{type(exc).__name__}: {exc}"}
