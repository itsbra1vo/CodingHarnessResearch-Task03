"""Streamlit demo: run the agent live, replay saved logs, compare two runs."""

from __future__ import annotations

import difflib
import time
from typing import Any

import pandas as pd
import streamlit as st

from harness import runner
from harness.agent import DEFAULT_SYSTEM
from harness.metrics import TOKEN_KEYS

LABELS = {"baseline": "Baseline · cache bật, timestamp cuối", "A": "A · tắt cache", "B": "B · timestamp đầu system prompt"}
METRICS = [*TOKEN_KEYS, "latency_ms", "cache_hit_rate", "estimated_cost_usd"]


def load_logs() -> dict[str, dict[str, Any]]:
    """Saved runs, newest first (run_id starts with the UTC time)."""
    paths = sorted(runner.LOGS_DIR.glob("*.json"), reverse=True)
    return {path.stem: runner.read_json(path) for path in paths}


def show(value: Any) -> str:
    if value is None:
        return "N/A"
    return f"{value:,.6f}".rstrip("0").rstrip(".") if isinstance(value, float) else f"{value:,}"


def render_turn(record: dict[str, Any]) -> None:
    """Draw one agent turn. Live runs and replay share this function."""
    metrics = record["metrics"]
    st.markdown(f"**Lượt {record['turn']}**")
    st.caption(" · ".join(f"{key}: {show(metrics[key])}" for key in (*TOKEN_KEYS, "latency_ms")))
    for block in record["content"]:
        if block["type"] == "text":
            st.markdown(block["text"])
    for call in record["tool_results"]:
        result = call["result"]
        target = call["input"].get("path", "")
        if "error" in result:
            st.error(f"{call['tool']} {target}: {result['error']}")
        elif call["tool"] == "run_tests":
            (st.success if result["passed"] else st.warning)(f"run_tests → {'PASS' if result['passed'] else 'FAIL'}")
            with st.expander("Output pytest"):
                st.code(result["output"])
        else:
            with st.expander(f"{call['tool']} {target}"):
                st.code(result.get("content") or call["input"].get("content", ""), language="python")


def render_result(run: dict[str, Any]) -> None:
    if run["error"]:
        st.error(f"Lỗi API: {run['error']['type']}: {run['error']['message']}")
    if run["test_result"]["passed"]:
        st.success(f"Test cuối: PASS sau {run['turns']} lượt")
    else:
        st.error(f"Test cuối: FAIL · dừng vì {run['stop_reason']}")
    st.markdown("**Vị trí lỗi** (dòng gốc mà agent đã sửa)")
    for loc in run["bug_locations"]:
        st.markdown(f"`{loc['file']}` dòng {loc['line']}–{loc['end_line']}")
        st.code("\n".join([*(f"- {line}" for line in loc["old"].splitlines()),
                           *(f"+ {line}" for line in loc["new"].splitlines())]), language="diff")
    if not run["bug_locations"]:
        st.caption("Agent chưa sửa file nào.")
    for failure in run["failures"]:
        st.caption(f"Test fail trước khi sửa: {failure['file']}:{failure['line']} ({failure['error']})")
    st.dataframe(pd.DataFrame([{"lượt": r["turn"], **r["metrics"]} for r in run["transcript"]]), hide_index=True)


st.set_page_config(page_title="Cache-aware Mini Harness", layout="wide")
st.title("Cache-aware Mini Harness")
api_key, model = runner.load_settings()
st.caption(f"Model (từ .env): {model or 'chưa đặt'}")
run_tab, replay_tab, compare_tab = st.tabs(["Chạy agent", "Replay", "So sánh 2 lần chạy"])

with run_tab:
    left, right = st.columns(2)
    task_name = left.selectbox("Bug mẫu", list(runner.TASKS), index=list(runner.TASKS).index("invoice_discount_bug"))
    experiment = right.selectbox("Cấu hình", list(runner.EXPERIMENTS), format_func=LABELS.get)
    task = st.text_area("Yêu cầu cho agent", runner.TASKS[task_name]["task"], key=f"task-{task_name}")
    system = st.text_area("System prompt", DEFAULT_SYSTEM, height=120)
    if not api_key or not model:
        st.warning("Điền ANTHROPIC_API_KEY và ANTHROPIC_MODEL vào .env rồi tải lại trang.")
    if st.button("Chạy agent", type="primary", disabled=not (api_key and model and task.strip() and system.strip())):
        with st.status("Agent đang chạy…", expanded=True) as status:
            run = runner.run_one(client=runner.make_client(api_key), model=model, task_name=task_name,
                                 experiment_name=experiment, task=task, system=system, on_turn=render_turn)
            status.update(label=f"Xong · {run['run_id']}", state="error" if run["error"] else "complete")
        render_result(run)

logs = load_logs()

with replay_tab:
    if not logs:
        st.info("Chưa có log. Hãy chạy agent trước.")
    else:
        run = logs[st.selectbox("Lần chạy", list(logs), key="replay")]
        st.caption(f"{LABELS.get(run['experiment'], run['experiment'])} · {run['model']} · đọc từ log, không gọi API")
        delay = 1.0 if st.button("Phát lại từng bước") else 0
        for record in run["transcript"]:
            render_turn(record)
            time.sleep(delay)
        render_result(run)
        with st.expander("Prompt đã dùng"):
            st.code(run["system"], language=None)
            st.code(run["task"], language=None)

with compare_tab:
    if len(logs) < 2:
        st.info("Cần ít nhất 2 lần chạy để so sánh.")
    else:
        left, right = st.columns(2)
        names = (left.selectbox("Lần chạy 1", list(logs), index=1), right.selectbox("Lần chạy 2", list(logs), index=0))
        first, second = (logs[name] for name in names)
        rows = [("cấu hình", first["experiment"], second["experiment"]), ("model", first["model"], second["model"]),
                ("bug", first["task_name"], second["task_name"]),
                ("test", *("PASS" if r["test_result"]["passed"] else "FAIL" for r in (first, second))),
                ("số lượt", str(first["turns"]), str(second["turns"])),
                *((key, show(first["metrics"][key]), show(second["metrics"][key])) for key in METRICS)]
        st.dataframe(pd.DataFrame(rows, columns=["", "Lần chạy 1", "Lần chạy 2"]), hide_index=True)
        if (first["model"], first["task_name"], first["system"], first["task"]) != (second["model"], second["task_name"], second["system"], second["task"]):
            st.warning("Hai lần chạy khác model, bug hoặc prompt, nên chênh lệch không chỉ do cấu hình cache.")
        st.caption("Mỗi bên là một lần chạy; chênh lệch nhỏ có thể chỉ là nhiễu.")
        st.markdown("**Token đọc từ cache theo lượt**")
        st.bar_chart(pd.DataFrame({f"{i} · {r['experiment']}": {t["turn"]: t["metrics"]["cache_read_input_tokens"] for t in r["transcript"]}
                                   for i, r in enumerate((first, second), 1)}), stack=False, x_label="lượt", y_label="token")
        prompts = [f"{r['system']}\n\n{r['task']}".splitlines() for r in (first, second)]
        for title, diff in (("Khác biệt prompt", "\n".join(difflib.unified_diff(*prompts, "lần 1", "lần 2", lineterm=""))),
                            ("Bản sửa của lần chạy 1", first["diff"]), ("Bản sửa của lần chạy 2", second["diff"])):
            with st.expander(title):
                st.code(diff or "Không có khác biệt.", language="diff")
