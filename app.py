"""Streamlit demo: run the agent live, replay saved logs, compare two runs."""

from __future__ import annotations

import difflib
import html
import time
from typing import Any

import altair as alt
import pandas as pd
import streamlit as st

from harness import runner

LABELS = {"A": "A · tắt cache", "B": "B · cache đúng cách", "C": "C · timestamp đầu system prompt"}
METRICS = {
    "input_tokens": "Input thường", "cache_creation_input_tokens": "Cache write",
    "cache_read_input_tokens": "Cache read", "output_tokens": "Output", "cache_hit_rate": "Hit rate",
    "latency_ms": "Độ trễ API (ms)", "input_cost_usd": "Chi phí input (USD)", "estimated_cost_usd": "Tổng chi phí (USD)",
}
TOKEN_COLORS = {"Cache read": "#257de0", "Input thường": "#f47230", "Cache write": "#00b894"}
RUN_COLORS = ["#257de0", "#f47230"]


def load_logs() -> dict[str, dict[str, Any]]:
    """Saved runs, newest first (run_id starts with the UTC time)."""
    paths = sorted(runner.LOGS_DIR.glob("*.json"), reverse=True)
    return {path.stem: runner.read_json(path) for path in paths}


def show(value: Any, key: str = "") -> str:
    if value is None:
        return "N/A"
    if key == "cache_hit_rate":
        return f"{value:.1%}"
    return f"{value:,.6f}".rstrip("0").rstrip(".") if isinstance(value, float) else f"{value:,}"


def config_label(run: dict[str, Any]) -> str:
    if run["experiment"] == "C" and "{timestamp}" not in run["system"]:
        return "C đã sửa · xóa timestamp"
    return LABELS.get(run["experiment"], run["experiment"])


def run_name(name: str) -> str:
    run = logs[name]
    return f"{config_label(run)} · {run['started_at'][11:19]} UTC · {name[-8:]}"


def summary(run: dict[str, Any]) -> dict[str, str]:
    return {"Cấu hình": config_label(run), "Số lượt": str(run["turns"]),
            "Test": "PASS" if run["test_result"]["passed"] else "FAIL",
            **{label: show(run["metrics"][key], key) for key, label in METRICS.items()}}


def token_chart(run: dict[str, Any]) -> alt.Chart:
    """Prompt tokens sent on each turn, split by how they are billed."""
    rows = [{"Lượt": r["turn"], "Loại": METRICS[key], "Token": r["metrics"][key]}
            for r in run["transcript"] for key in ("cache_read_input_tokens", "cache_creation_input_tokens", "input_tokens")]
    return alt.Chart(pd.DataFrame(rows)).mark_bar(size=36, stroke="#ffffff", strokeWidth=2).encode(
        x=alt.X("Lượt:O", axis=alt.Axis(labelAngle=0)), y=alt.Y("Token:Q", title="Token input"),
        color=alt.Color("Loại:N", scale=alt.Scale(domain=list(TOKEN_COLORS), range=list(TOKEN_COLORS.values())), legend=alt.Legend(orient="top", title=None)),
        tooltip=["Lượt", "Loại", alt.Tooltip("Token:Q", format=",")]).properties(height=260)


def cumulative_chart(runs: list[dict[str, Any]], keys: tuple[str, ...], title: str, number: str) -> alt.Chart:
    names = [f"Lần {i} · {config_label(run).split(' · ')[0]}" for i, run in enumerate(runs, 1)]
    rows = []
    for name, run in zip(names, runs):
        total = 0
        for record in run["transcript"]:
            total += sum(record["metrics"][key] or 0 for key in keys)
            rows.append({"Lượt": record["turn"], "Lần chạy": name, title: total})
    return alt.Chart(pd.DataFrame(rows)).mark_line(strokeWidth=2, point=alt.OverlayMarkDef(size=64)).encode(
        x=alt.X("Lượt:O", axis=alt.Axis(labelAngle=0)), y=alt.Y(f"{title}:Q", axis=alt.Axis(format=number)),
        color=alt.Color("Lần chạy:N", scale=alt.Scale(domain=names, range=RUN_COLORS), legend=alt.Legend(orient="top", title=None)),
        tooltip=["Lượt", "Lần chạy", alt.Tooltip(f"{title}:Q", format=number)]).properties(height=260)


def render_system_prompt(run: dict[str, Any]) -> None:
    """Show turn 2's system prompt; lines that differ from turn 1 are red."""
    prompts = [r["request"]["system"][0]["text"].splitlines() for r in run["transcript"][:2]]
    if len(prompts) < 2:
        st.caption("Cần ít nhất 2 lượt để biết dòng nào thay đổi.")
        return
    changed = [i for i, (old, new) in enumerate(zip(*prompts)) if old != new]
    if changed:
        st.error(f"Dòng {', '.join(str(i + 1) for i in changed)} đổi ở mỗi lượt, nên mọi thứ từ đó trở đi không đọc lại được từ cache.")
    else:
        st.success("System prompt giống hệt nhau giữa lượt 1 và lượt 2.")
    lines = [f'<div style="{"background:#dc3c3d;color:#fff;font-weight:600" if i in changed else ""}">{html.escape(line) or "&nbsp;"}</div>'
             for i, line in enumerate(prompts[1])]
    st.html(f'<div style="font-family:monospace;font-size:13px;max-height:260px;overflow:auto;border:1px solid #c2c2c2;padding:8px">{"".join(lines)}</div>')


def render_turn(record: dict[str, Any]) -> None:
    """Draw one agent turn. Live runs and replay share this function."""
    metrics = record["metrics"]
    st.markdown(f"**Lượt {record['turn']}**")
    st.caption(" · ".join(f"{label}: {show(metrics[key], key)}" for key, label in METRICS.items()))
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
    st.dataframe(pd.DataFrame([{"Lượt": r["turn"], **{label: show(r["metrics"][key], key) for key, label in METRICS.items()}}
                               for r in run["transcript"]]), hide_index=True)


st.set_page_config(page_title="Cache-aware Mini Harness", layout="wide")
st.title("Cache-aware Mini Harness")
api_key, model = runner.load_settings()
st.caption(f"Model (từ .env): {model or 'chưa đặt'}")
run_tab, replay_tab, compare_tab, summary_tab = st.tabs(["Chạy agent", "Replay", "So sánh 2 lần chạy", "Tổng hợp"])

with run_tab:
    left, right = st.columns(2)
    task_name = left.selectbox("Bug mẫu", list(runner.TASKS), index=list(runner.TASKS).index("invoice_discount_bug"))
    experiment = right.selectbox("Cấu hình", list(runner.EXPERIMENTS), index=1, format_func=LABELS.get)
    task = st.text_area("Yêu cầu cho agent", runner.TASKS[task_name]["task"], key=f"task-{task_name}")
    system = st.text_area("System prompt ({timestamp} được thay bằng giờ hiện tại ở mỗi lượt)",
                          runner.default_system(experiment), height=150, key=f"system-{experiment}")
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
        run = logs[st.selectbox("Lần chạy", list(logs), format_func=run_name, key="replay")]
        st.caption(f"{config_label(run)} · {run['model']} · đọc từ log, không gọi API")
        if run["transcript"]:
            left, right = st.columns(2)
            with left:
                st.markdown("**Token input gửi lại ở mỗi lượt**")
                st.altair_chart(token_chart(run))
            with right:
                st.markdown("**System prompt đã gửi ở lượt 2**")
                render_system_prompt(run)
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
        names = (left.selectbox("Lần chạy 1", list(logs), index=1, format_func=run_name), right.selectbox("Lần chạy 2", list(logs), index=0, format_func=run_name))
        first, second = (logs[name] for name in names)
        if (first["model"], first["task_name"], first["system"], first["task"]) != (second["model"], second["task_name"], second["system"], second["task"]):
            st.warning("Hai lần chạy khác model, bug hoặc prompt, xem mục Khác biệt prompt bên dưới.")
        st.caption("Mỗi bên là một lần chạy; chênh lệch nhỏ có thể chỉ là nhiễu.")
        if first["transcript"] and second["transcript"]:
            left, right = st.columns(2)
            left.markdown("**Token không đọc từ cache, cộng dồn** (input thường + cache write)")
            left.altair_chart(cumulative_chart([first, second], ("input_tokens", "cache_creation_input_tokens"), "Token", ",.0f"))
            right.markdown("**Tổng chi phí cộng dồn (USD)**")
            right.altair_chart(cumulative_chart([first, second], ("estimated_cost_usd",), "USD", ".4f"))
        st.table(pd.DataFrame({"Lần 1": summary(first), "Lần 2": summary(second)}))
        if first["transcript"] and second["transcript"]:
            for column, run in zip(st.columns(2), (first, second)):
                with column:
                    st.markdown(f"**System prompt · {config_label(run)}**")
                    render_system_prompt(run)
        prompts = [f"{r['system']}\n\n{r['task']}".splitlines() for r in (first, second)]
        for title, diff in (("Khác biệt prompt", "\n".join(difflib.unified_diff(*prompts, "lần 1", "lần 2", lineterm=""))),
                            ("Bản sửa của lần chạy 1", first["diff"]), ("Bản sửa của lần chạy 2", second["diff"])):
            with st.expander(title):
                st.code(diff or "Không có khác biệt.", language="diff")

with summary_tab:
    done = {name: run for name, run in logs.items() if not run["error"]}
    latest = {config_label(run): name for name, run in reversed(done.items())}  # newest run per configuration
    chosen = st.multiselect("Lần chạy", list(done), default=list(latest.values()), format_func=run_name)
    if chosen:
        st.dataframe(pd.DataFrame([{**summary(done[name]), "run_id": name} for name in sorted(chosen, key=lambda n: config_label(done[n]))]), hide_index=True)
    prices = runner.read_json(runner.ROOT / "configs/model.example.json")
    st.caption(f"Đơn giá USD/1M token: {prices['pricing_usd_per_million_tokens'].get(model, 'chưa có cho model này')} · nguồn {prices['source']}, xem ngày {prices['checked_on']}")
    st.caption("Số liệu từ ít lần chạy, chỉ mang tính minh họa.")
