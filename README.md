# Cache-aware Mini Harness

Mini harness nghiên cứu cách bố trí context của coding agent ảnh hưởng đến prompt caching, chi phí, độ trễ và kết quả test. Harness gọi Claude API, chạy một task sửa bug trong workspace riêng, lưu transcript/usage/diff và trình bày log bằng dashboard Streamlit.

> **Trạng thái kết quả hiện tại:** ma trận 5 cấu hình × 3 task × 3 lần lặp đã tạo 45 lượt thử. Cả 45 request đều bị API từ chối trước khi có response vì tài khoản Anthropic hết credit. Chưa có số liệu hiệu năng hay task hoàn tất; không suy ra cấu hình nào tốt hơn.

## Cài đặt

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirement.txt
Copy-Item .env.example .env
```

Điền `ANTHROPIC_API_KEY` vào `.env` trên máy chạy. Không commit hoặc chia sẻ file `.env`.

## Chạy agent và thí nghiệm

```powershell
# Chạy agent trực tiếp trên một task
python -m harness.agent --task "Fix cart total to multiply unit price by quantity." --workspace tasks/cart_total_bug --max-turns 8

# Chạy task/config mặc định để kiểm tra một lượt
python -m harness.runner

# Chạy ma trận đầy đủ: task × cấu hình × số lần lặp
python -m harness.runner --all --iterations 3
```

Mỗi lượt thí nghiệm dùng workspace riêng dưới `runs/<run_id>/workspace`; log JSON được lưu dưới `logs/experiments/`. Có thể chọn task và cấu hình với `--task` và `--experiment`. Xem danh sách task/cấu hình tại `configs/tasks.json` và `configs/experiments.json`.

## Xem dashboard

```powershell
python -m streamlit run app.py
```

Dashboard đọc log cục bộ, hỗ trợ tổng hợp cấu hình, xem lỗi, replay transcript đã lưu và so sánh diff. Dashboard không gọi API. Lượt bị lỗi trước response có thể không có transcript hoặc usage; các chỉ số tương ứng là N/A, không phải số đo bằng 0.

## Thiết kế thí nghiệm

Baseline và A–D thay đổi cách bật cache, vị trí timestamp, thứ tự tool hoặc cắt output tool cũ. Runner giữ task cố định trong từng so sánh để quan sát tác động lên cache, chi phí, thời gian và tỷ lệ test pass. Chi tiết kết quả và trạng thái hiện tại ở [docs/experiment-results.md](docs/experiment-results.md).

## Cấu trúc repo

```text
README.md
.env.example              Mẫu cấu hình biến môi trường
requirement.txt           Dependencies Python
harness/                 Agent loop, runner, tools, context và metrics
configs/                 Task registry, experiment variants và model pricing mẫu
tasks/                   Bug Python mẫu cùng tests
docs/
  product-overview.md    Giới thiệu sản phẩm
  problem.md             Bài toán, phạm vi và trạng thái hiện tại
  architecture.md        Sơ đồ luồng hệ thống bằng Mermaid
  experiment-results.md  Kết quả và cách diễn giải log
  presentation.md        Slide và lời dẫn
  guides/                Hướng dẫn theo từng bước
demo/                    Runbook demo
```

## Giới hạn cần trình bày

- Bộ task và số lần lặp hiện nhỏ; kết quả chỉ mang tính minh họa, chưa đủ để khái quát hóa.
- Mini harness có agent loop và bộ tool đơn giản, không đại diện đầy đủ cho coding agent thực tế, vốn có thể có planner, sandbox, điều phối tool và chính sách context phức tạp hơn.
- Số liệu usage/cache và chi phí hiện gắn với Claude API cùng cách tính giá được cấu hình; không mặc định đại diện cho nhà cung cấp hoặc model khác.
- Bộ log hiện tại không có request nào nhận response do lỗi credit. Vì vậy cache hit, chi phí, latency và tỷ lệ hoàn thành hiện chưa đo được.

## Tài liệu trình bày và demo

- [Giới thiệu sản phẩm](docs/product-overview.md)
- [Bài toán và phạm vi](docs/problem.md)
- [Slide và lời dẫn video](docs/presentation.md)
- [Runbook demo](demo/demo.md)
- [Hướng dẫn](docs/guides/step-1-preparation.md) · [agent loop](docs/guides/step-2-agent-loop.md) · [context & metrics](docs/guides/step-3-context-metrics.md) · [runner](docs/guides/step-5-experiment-runner.md) · [dashboard](docs/guides/step-7-dashboard-demo.md)
- [Sơ đồ kiến trúc và luồng xử lý](docs/architecture.md)
