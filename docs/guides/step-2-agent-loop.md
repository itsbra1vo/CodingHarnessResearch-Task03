# Bước 2: Agent loop và tools

## Mục tiêu

Gọi Claude Messages API, thực thi các tool mà model yêu cầu, gửi kết quả tool trở lại và dừng khi model kết thúc hoặc chạm giới hạn lượt. Harness chạy pytest để chấm task sau khi loop dừng.

## Thành phần

- `harness/agent.py`: bounded agent loop, CLI và bước chấm cuối.
- `harness/tools.py`: `read_file`, `edit_file`, `run_tests`; đường dẫn file được giới hạn trong task workspace.
- `configs/model.example.json`: model và tên biến môi trường API key.

`edit_file` thay toàn bộ nội dung file. `run_tests` chạy `python -m pytest -q` trong workspace; model có thể chỉ định một test path tương đối nếu cần.

## Chạy task mẫu

Đảm bảo `ANTHROPIC_API_KEY` có trong môi trường hoặc file `.env` cục bộ, rồi chạy từ thư mục gốc repo:

```powershell
python -m harness.agent --task "Fix cart_total so each unit price is multiplied by its quantity." --workspace tasks/cart_total_bug --max-turns 8
```

Có thể chọn model qua `--model` hoặc biến `ANTHROPIC_MODEL`. Kết quả JSON tóm tắt được in ra terminal; thêm `--output logs/cart_total.json` để lưu transcript, lượt gọi tool và kết quả chấm.

## Cách dừng và chấm

Mỗi phản hồi Claude là một lượt. Nếu phản hồi yêu cầu tool, harness thực thi từng tool call rồi nối các kết quả vào lịch sử hội thoại. Loop dừng khi API trả về stop reason khác `tool_use` hoặc hết `--max-turns`. Sau đó harness chạy pytest trên toàn workspace và đặt `test_result.passed` theo exit code.
