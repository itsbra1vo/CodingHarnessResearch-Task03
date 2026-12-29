import json

import anthropic
import httpx2
import pytest

from fake_client import FakeClient
from harness.runner import run_one
from harness.tools import execute_tool


def run(tmp_path, experiment, client=None):
    client = client or FakeClient()
    result = run_one(client=client, model="claude-sonnet-5", task_name="invoice_discount_bug",
                     experiment_name=experiment, runs_dir=tmp_path / "runs", logs_dir=tmp_path / "logs")
    return result, client.requests


def without_markers(value):
    if isinstance(value, dict):
        return {k: without_markers(v) for k, v in value.items() if k != "cache_control"}
    return [without_markers(v) for v in value] if isinstance(value, list) else value


def test_agent_fixes_bug_and_log_is_replayable(tmp_path):
    result, _ = run(tmp_path, "baseline")
    assert not result["initial_test"]["passed"] and result["test_result"]["passed"]
    assert result["failures"][0]["file"] == "test_invoice.py"
    assert [loc["file"] for loc in result["bug_locations"]] == ["invoice.py"]
    assert "subtotal - discount" in result["bug_locations"][0]["old"]
    assert json.loads((tmp_path / "logs" / f"{result['run_id']}.json").read_text(encoding="utf-8")) == result
    assert result["turns"] == 5
    assert result["metrics"]["cache_read_input_tokens"] == 150
    assert result["metrics"]["estimated_cost_usd"] == pytest.approx(5 * (10*2 + 20*2.5 + 30*.2 + 5*10) / 1e6)


def test_baseline_prefix_is_append_only(tmp_path):
    result, requests = run(tmp_path, "baseline")
    for before, after in zip(requests, requests[1:]):
        assert before["system"] == after["system"] and before["tools"] == after["tools"]
        old = without_markers(before["messages"])
        assert without_markers(after["messages"])[:len(old)] == old
    assert json.dumps(requests[-1]).count("cache_control") == 2
    assert result["run_id"] in requests[0]["system"][0]["text"]


def test_no_cache_config_only_removes_markers(tmp_path):
    _, requests = run(tmp_path, "A")
    assert "cache_control" not in json.dumps(requests)
    assert len({r["system"][0]["text"] for r in requests}) == 1


def test_timestamp_first_changes_system_every_turn(tmp_path):
    _, requests = run(tmp_path, "B")
    assert all(r["system"][0]["text"].startswith("Current timestamp") for r in requests)
    assert len({r["system"][0]["text"] for r in requests}) == len(requests)


def test_api_error_is_logged_without_fake_zeroes(tmp_path):
    class Broken(FakeClient):
        def create(self, **request):
            raise anthropic.APIConnectionError(request=httpx2.Request("POST", "https://example.invalid"))
    result, _ = run(tmp_path, "baseline", Broken())
    assert result["error"]["type"] == "APIConnectionError"
    assert result["metrics"]["input_tokens"] is None


def test_tools_reject_escape_and_test_edits(tmp_path):
    (tmp_path / "test_x.py").write_text("")
    assert "error" in execute_tool(tmp_path, "read_file", {"path": "../secret"})
    assert "error" in execute_tool(tmp_path, "edit_file", {"path": "test_x.py", "content": "x"})
