# Cache-aware Mini Harness

Một coding agent nhỏ sửa bug Python qua Anthropic API, dùng để quan sát cách bố trí prompt ảnh hưởng đến prompt caching: token, chi phí ước tính và độ trễ của từng lượt.

## Trạng thái

Đã chạy thật với `claude-sonnet-5` ngày 29/12/2026, mỗi cấu hình 3 lần trên `invoice_discount_bug`. Kết quả và kịch bản demo: [DEMO.md](DEMO.md). Số lần chạy ít, chỉ mang tính minh họa.

## Cài đặt (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirement.txt
Copy-Item .env.example .env   # chỉ khi chưa có .env
```

Điền vào `.env`:

```text
ANTHROPIC_API_KEY=<key của bạn>
ANTHROPIC_MODEL=claude-sonnet-5
```

Model phải cho phép tắt thinking (`thinking: disabled`), ví dụ `claude-sonnet-5`. Các model bắt buộc thinking như `claude-sonnet-5-6` sẽ trả lỗi 400, vì cấu hình C đổi system prompt giữa chừng nên thinking phải tắt ở mọi cấu hình. Muốn có chi phí ước tính cho model khác, thêm giá vào `configs/model.example.json`; nếu không, chi phí là N/A.

## Chạy

```powershell
python -m streamlit run app.py                                          # dashboard
python -m harness.runner --experiment A --experiment B --experiment C   # dòng lệnh
python -m pytest -q tests                                                # test offline, không tốn tiền
```

Dashboard có 4 tab: **Chạy agent** (sửa prompt, xem từng lượt, file và dòng lỗi), **Replay** (đọc log, không gọi API), **So sánh 2 lần chạy**, **Tổng hợp**.

## Ba cấu hình

| Cấu hình | Cache | Timestamp (đổi mỗi lượt) |
|---|---|---|
| A | tắt | cuối tin nhắn mới nhất |
| B | bật | cuối tin nhắn mới nhất |
| C | bật | đầu system prompt |

Cache khớp theo tiền tố (tools → system → messages). B đọc lại được cache từ lượt 2. C thì không, vì đầu system prompt luôn đổi.

Mỗi lần chạy có `run_id` riêng ở system prompt, nên không dùng lại cache của lần chạy trước.

## Log

Mỗi lần chạy tạo `logs/runs/<run_id>.json` gồm prompt, từng lượt (nội dung, kết quả tool, request), usage, kết quả test trước và sau, diff và vị trí lỗi. Mỗi lượt ghi `input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, `output_tokens`, `latency_ms`. `input_tokens` chỉ tính phần không qua cache. Lượt bị lỗi API không có usage và hiển thị N/A.

## Cấu trúc

```text
app.py              Dashboard
harness/agent.py    Vòng lặp agent
harness/context.py  Dựng request, đặt điểm cache và timestamp
harness/tools.py    read_file, edit_file, run_tests
harness/metrics.py  Usage và chi phí
harness/runner.py   Workspace riêng, log, vị trí lỗi, dòng lệnh
configs/  tasks/  tests/
```

## Giới hạn

- Bug mẫu nhỏ và mỗi cấu hình chạy ít lần, nên kết quả chỉ để minh họa.
- "Dòng lỗi" là các dòng gốc agent đã sửa, không phải phân tích độc lập.
- Prompt ngắn hơn ngưỡng tối thiểu của model sẽ không được cache. Hãy dùng `invoice_discount_bug`, task có project rules dài hơn.
- Agent bị chặn sửa file test và đọc/ghi ngoài workspace, nhưng code nó viết vẫn chạy trên máy bạn, không có sandbox.
- Các tài liệu cũ trong `docs/` (trừ `docs/tasks/`) mô tả phiên bản trước, với cách đặt tên cấu hình khác.
