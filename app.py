"""Streamlit dashboard for saved experiment logs. Reads local JSON only."""

from __future__ import annotations

import difflib
import json
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent
DEFAULT_LOGS = ROOT / "logs" / "experiments"
CONFIG_ORDER = ["baseline", "A", "B", "C", "D"]
LABELS = {
    "baseline": "Baseline", "A": "A · tắt cache", "B": "B · timestamp đầu",
    "C": "C · đảo tool", "D": "D · cắt tool output cũ",
}


def load_logs(directory: Path) -> tuple[list[dict[str, Any]], list[str]]:
    records, errors = [], []
    if not directory.exists():
        return records, [f"Không tìm thấy thư mục log: {directory}"]
    for path in sorted(directory.glob("*.json")):
        try:
            item = json.loads(path.read_text(encoding="utf-8-sig"))
            if not isinstance(item, dict):
                raise ValueError("JSON root không phải object")
            item["_log_file"] = path.name
            item["_modified"] = path.stat().st_mtime
            records.append(item)
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            errors.append(f"{path.name}: {exc}")
    return records, errors


def latest_per_cell(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Keep newest retry for each intended task/config/iteration cell."""
    cells: dict[tuple[Any, ...], dict[str, Any]] = {}
    for record in records:
        key = (record.get("task_name"), record.get("experiment"), record.get("iteration"))
        if key not in cells or record.get("_modified", 0) >= cells[key].get("_modified", 0):
            cells[key] = record
    return list(cells.values())


def is_success(record: dict[str, Any]) -> bool:
    return bool(record.get("test_result", {}).get("passed")) and not record.get("test_result", {}).get("not_run")


def summary_frame(records: list[dict[str, Any]]) -> pd.DataFrame:
    rows = []
    for config in CONFIG_ORDER:
        subset = [r for r in records if r.get("experiment") == config]
        metrics = [r.get("metrics", {}) for r in subset]
        completed = sum(is_success(r) for r in subset)
        responses = sum(int(r.get("turns") or 0) > 0 for r in subset)
        token_runs = [m for m in metrics if any(m.get(k) for k in (
            "input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens"))]
        costs = [m["estimated_cost_usd"] for m in metrics if m.get("estimated_cost_usd") is not None]
        hit_rates = [m["cache_hit_rate"] for m in token_runs if m.get("cache_hit_rate") is not None]
        latencies = [m["latency_ms"] for m in token_runs if m.get("latency_ms") is not None]
        rows.append({
            "Cấu hình": LABELS[config], "Số lượt": len(subset), "Có response": responses,
            "Test pass": f"{completed}/{len(subset)}" if subset else "—",
            "Hoàn tất": completed,
            "Cache hit rate": sum(hit_rates) / len(hit_rates) if hit_rates else None,
            "Chi phí (USD)": sum(costs) if costs else None,
            "Độ trễ TB (ms)": sum(latencies) / len(latencies) if latencies else None,
        })
    return pd.DataFrame(rows)


def request_prefix(record: dict[str, Any]) -> str | None:
    transcript = record.get("transcript") or []
    if not transcript:
        return None
    request = transcript[0].get("request")
    if not isinstance(request, dict):
        return None
    # Tool + system form the stable prefix whose layout the experiments vary.
    return json.dumps({"tools": request.get("tools", []), "system": request.get("system", "")},
                      ensure_ascii=False, indent=2, sort_keys=True)


def run_label(record: dict[str, Any]) -> str:
    return f"{record.get('experiment')} · iter {record.get('iteration')} · {record.get('run_id', record.get('_log_file'))}"


st.set_page_config(page_title="Harness experiment dashboard", page_icon="📊", layout="wide")
st.title("Coding harness · Dashboard thí nghiệm")
st.caption("Đọc log JSON cục bộ và replay transcript đã lưu. Màn hình này không gửi request API.")

with st.sidebar:
    st.header("Nguồn log")
    log_dir_text = st.text_input("Thư mục", str(DEFAULT_LOGS))
    all_attempts = st.checkbox("Hiện mọi lần thử lại", value=False,
                               help="Mặc định chỉ lấy log mới nhất cho mỗi task/cấu hình/lần lặp.")

records, load_errors = load_logs(Path(log_dir_text).expanduser())
if load_errors:
    with st.expander(f"Log không đọc được ({len(load_errors)})"):
        st.code("\n".join(load_errors))
if not records:
    st.info("Chưa có log JSON. Chạy experiment runner rồi mở lại dashboard.")
    st.stop()

visible = records if all_attempts else latest_per_cell(records)
tasks = sorted({str(r.get("task_name", "unknown")) for r in visible})
configs = [c for c in CONFIG_ORDER if any(r.get("experiment") == c for r in visible)]
with st.sidebar:
    selected_tasks = st.multiselect("Task", tasks, default=tasks)
    selected_configs = st.multiselect("Cấu hình", configs, default=configs,
                                      format_func=lambda c: LABELS[c])
filtered = [r for r in visible if str(r.get("task_name", "unknown")) in selected_tasks
            and r.get("experiment") in selected_configs]

st.subheader("Tổng hợp cấu hình")
summary = summary_frame(filtered)
st.dataframe(summary, use_container_width=True, hide_index=True,
             column_config={"Cache hit rate": st.column_config.ProgressColumn("Cache hit rate", min_value=0, max_value=1, format="%.1%%"),
                            "Chi phí (USD)": st.column_config.NumberColumn(format="$%.6f"),
                            "Độ trễ TB (ms)": st.column_config.NumberColumn(format="%.2f")})

left, right = st.columns(2)
with left:
    st.markdown("**Lượt chạy và hoàn tất**")
    chart = summary.set_index("Cấu hình")[["Số lượt", "Hoàn tất"]]
    st.bar_chart(chart, horizontal=True, stack=False, sort=False)
with right:
    st.markdown("**Cache hit rate**")
    cache_chart = summary.dropna(subset=["Cache hit rate"]).set_index("Cấu hình")[["Cache hit rate"]]
    if cache_chart.empty:
        st.caption("N/A · log chưa có response chứa usage token.")
    else:
        st.bar_chart(cache_chart, y=["Cache hit rate"], y_min=0, y_max=1)

api_errors = [r for r in filtered if r.get("error")]
failed_before_response = [r for r in filtered if r.get("stop_reason") == "api_error"]
if failed_before_response:
    st.warning(f"{len(failed_before_response)} lượt lỗi trước response. Token, cache, latency và test pass được hiển thị là N/A; giá trị 0 trong log không phải số đo hiệu năng.")
if api_errors:
    with st.expander("Lỗi ghi trong log"):
        st.dataframe(pd.DataFrame([{"Task": r.get("task_name"), "Config": LABELS.get(r.get("experiment"), r.get("experiment")),
                                    "Iteration": r.get("iteration"), "Type": r["error"].get("type"),
                                    "Message": r["error"].get("message")} for r in api_errors]),
                     use_container_width=True, hide_index=True)

st.subheader("Replay và diff prefix")
available_tasks = sorted({str(r.get("task_name", "unknown")) for r in filtered})
if not available_tasks:
    st.info("Không có lượt chạy trong bộ lọc hiện tại.")
    st.stop()
replay_task = st.selectbox("Task để replay/so sánh", available_tasks)
task_records = [r for r in filtered if str(r.get("task_name", "unknown")) == replay_task]
choices = sorted(task_records, key=lambda r: (CONFIG_ORDER.index(r.get("experiment")) if r.get("experiment") in CONFIG_ORDER else 99,
                                               int(r.get("iteration") or 0)))
chosen_label = st.selectbox("Lượt chạy", [run_label(r) for r in choices])
chosen = next(r for r in choices if run_label(r) == chosen_label)
baseline_candidates = [r for r in task_records if r.get("experiment") == "baseline"]
b_candidates = [r for r in task_records if r.get("experiment") == "B"]
if baseline_candidates and b_candidates:
    base = min(baseline_candidates, key=lambda r: abs(int(r.get("iteration") or 0) - int(chosen.get("iteration") or 0)))
    variant = min(b_candidates, key=lambda r: abs(int(r.get("iteration") or 0) - int(chosen.get("iteration") or 0)))
    base_prefix, variant_prefix = request_prefix(base), request_prefix(variant)
    st.markdown(f"**Baseline vs B · iteration gần nhất ({base.get('iteration')} / {variant.get('iteration')})**")
    if base_prefix is None or variant_prefix is None:
        st.caption("Diff prefix chưa có: các log này kết thúc trước response nên không chứa request transcript.")
    else:
        diff = "".join(difflib.unified_diff(base_prefix.splitlines(True), variant_prefix.splitlines(True),
                                             fromfile="baseline stable prefix", tofile="B stable prefix"))
        st.code(diff or "Prefix giống hệt nhau.", language="diff")

st.markdown("**Nội dung lượt chạy đã lưu**")
st.write({"task": chosen.get("task_name"), "configuration": LABELS.get(chosen.get("experiment"), chosen.get("experiment")),
          "iteration": chosen.get("iteration"), "turns": chosen.get("turns"),
          "stop_reason": chosen.get("stop_reason"), "test_result": chosen.get("test_result"),
          "log": chosen.get("_log_file")})
if chosen.get("transcript"):
    for turn in chosen["transcript"]:
        with st.expander(f"Turn {turn.get('turn', '?')} · {turn.get('stop_reason', '')}"):
            st.json(turn)
else:
    st.caption("Transcript rỗng: agent chưa nhận được response để replay.")
if chosen.get("final_response"):
    st.markdown("**Final response**")
    st.markdown(chosen["final_response"])
with st.expander("Diff workspace đã lưu"):
    st.code(chosen.get("diff") or "Không có diff được ghi trong log.", language="diff")
