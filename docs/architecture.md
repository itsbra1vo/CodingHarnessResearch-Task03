# Architecture diagrams

Tài liệu này mô tả luồng thực tế của Cache-aware Mini Harness. Các sơ đồ dùng Mermaid và có thể xem trực tiếp trên GitHub.

## 1. Luồng tổng thể

```mermaid
flowchart LR
    U[Người chạy] -->|task/config/iterations| R[harness.runner]
    C1[configs/tasks.json] --> R
    C2[configs/experiments.json] --> R
    R -->|copy task thành workspace riêng| W[runs / run_id / workspace]
    R -->|gọi run_agent| A[harness.agent]
    W --> A
    A --> CTX[harness.context<br/>dựng system + tools + messages]
    CTX --> API[Anthropic Messages API]
    API -->|response / tool_use| A
    A --> T[harness.tools<br/>read_file / edit_file / run_tests]
    T --> W
    A --> M[harness.metrics<br/>usage, cache, latency, cost]
    A -->|kết thúc loop| G[pytest grading]
    G --> W
    R -->|ghi JSON: trạng thái, transcript, metrics, diff, test| L[logs/experiments/*.json]
    W -->|so sánh với task gốc| R
    L --> D[app.py · Streamlit dashboard]
    D -->|lọc / tổng hợp / replay / diff| V[Trình duyệt]
```

Dashboard chỉ đọc JSON đã lưu, không gọi Anthropic API. Chạy agent trực tiếp qua `python -m harness.agent` dùng agent loop và task workspace được chỉ định; việc tạo workspace riêng và ghi experiment log là trách nhiệm của runner.

## 2. Vòng đời một lượt agent

```mermaid
sequenceDiagram
    actor Runner as Experiment runner
    participant Agent as Agent loop
    participant Context as Context builder
    participant API as Anthropic API
    participant Tools as Local tools
    participant WS as Task workspace
    participant Tests as pytest

    Runner->>WS: Copy task vào workspace riêng
    Runner->>Agent: task + config thí nghiệm + workspace
    Agent->>WS: Đọc AGENTS.md nếu có
    loop Tối đa max_turns
        Agent->>Context: system, rules, tool definitions, message history, config
        Context-->>Agent: Request (cache/timestamp/tool order áp dụng)
        Agent->>API: Messages API request
        alt API trả tool_use
            API-->>Agent: Tool calls và usage
            Agent->>Tools: Thực thi từng tool trong workspace
            Tools->>WS: Đọc/sửa file hoặc chạy pytest theo yêu cầu
            Tools-->>Agent: Tool results
            Agent->>Agent: Thêm kết quả vào message history
        else API trả response kết thúc
            API-->>Agent: Final response / stop reason
        end
    end
    Agent->>Tests: Chạy pytest để chấm workspace sau loop
    Tests->>WS: Kiểm tra task tests
    Tests-->>Agent: passed, exit code, output
    Agent-->>Runner: transcript, usage metrics, test result
    Runner->>WS: Tạo diff so với task gốc
    Runner->>Runner: Ghi một JSON log cho lượt chạy
```

Nếu API ném exception trong runner, runner bắt lỗi và lưu trạng thái `api_error` cùng log và diff; transcript rỗng, test được đánh dấu chưa chạy. Vì vậy token/latency ghi mặc định bằng 0 trong nhánh lỗi không phải phép đo thành công. Agent loop có thể gọi tool `run_tests` trong một turn; lệnh grading sau loop vẫn chạy riêng khi API loop kết thúc bình thường.

## 3. Ma trận thí nghiệm và dữ liệu dashboard

```mermaid
flowchart TB
    subgraph Inputs[Đầu vào cấu hình]
        Tasks[configs/tasks.json<br/>3 task mẫu]
        Experiments[configs/experiments.json<br/>baseline, A, B, C, D]
        Repeat[--iterations]
    end
    Tasks --> Matrix
    Experiments --> Matrix
    Repeat --> Matrix
    Matrix[runner: task × config × iteration] --> Isolated[Workspace riêng cho mỗi lượt]
    Isolated --> Run[Agent loop + API + tools + grading]
    Run --> Record[JSON log mỗi lượt]
    Record --> Read[Dashboard đọc log cục bộ]
    Read --> Summary[Tổng hợp lượt, response, test, cache, cost, latency]
    Read --> Replay[Chi tiết lỗi / transcript / diff]
```

Các cấu hình chỉ thay đổi cách dựng context: baseline bật cache, timestamp ở cuối và thứ tự tool cố định; A tắt cache; B đưa timestamp lên đầu; C đảo thứ tự tool; D cắt bớt tool output cũ khỏi history gửi trong request. Dashboard lấy dữ liệu từ log và để metric thiếu ở trạng thái N/A khi không có response/usage.

## Thành phần trong repo

| Thành phần | Vai trò |
|---|---|
| `harness/runner.py` | Đọc cấu hình, tạo workspace cô lập, chạy tổ hợp thí nghiệm, ghi log và diff |
| `harness/agent.py` | Vòng gọi API, xử lý tool calls và chấm test sau loop |
| `harness/context.py` | Đọc project rules và dựng request theo biến thể context |
| `harness/tools.py` | Giới hạn thao tác đọc/sửa file trong workspace và chạy pytest |
| `harness/metrics.py` | Chuẩn hóa usage, tính cache rate, latency và chi phí ước tính |
| `app.py` | Đọc log JSON cục bộ, tổng hợp và replay kết quả |
| `tasks/`, `configs/` | Bug mẫu, test, task registry và experiment variants |
