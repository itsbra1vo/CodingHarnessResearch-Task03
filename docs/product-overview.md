# Giới thiệu sản phẩm: Cache-aware Mini Harness

## Tổng quan

**Cache-aware Mini Harness** là bộ công cụ thí nghiệm nhỏ dùng để khảo sát ảnh hưởng của cách tổ chức context đến prompt caching trong quy trình coding agent sửa lỗi. Sản phẩm kết hợp agent loop gọi Claude API, các task Python có kiểm thử, bộ chạy thí nghiệm và dashboard xem lại log.

## Vấn đề và mục tiêu

Coding agent gửi context cùng yêu cầu đến model qua API. Cách bố trí system prompt, tool và nội dung thay đổi theo từng lượt có thể tác động đến phần context được cache, lượng token, chi phí và độ trễ. Repo cung cấp một môi trường có kiểm soát để thử một số cách bố trí context, ghi lại dữ liệu và xem lại từng lượt chạy.

## Quy trình sử dụng

1. Chọn một task sửa bug Python có sẵn hoặc khai báo task trong cấu hình.
2. Agent gửi yêu cầu đến Claude API và thực hiện các tool đọc file, sửa file, chạy test theo phản hồi của model.
3. Runner cấp workspace riêng cho mỗi lượt chạy để các lượt không dùng chung thay đổi code.
4. Harness lưu log JSON gồm trạng thái chạy, transcript khi có response, metrics, diff và kết quả test.
5. Dashboard Streamlit đọc log cục bộ để lọc, tổng hợp, xem lỗi, replay transcript và so sánh diff.

## Thiết kế thí nghiệm

Sản phẩm định nghĩa baseline và bốn biến thể. Mỗi biến thể thay đổi một yếu tố trong cách dựng context:

| Cấu hình | Thay đổi |
|---|---|
| Baseline | Bật cache, timestamp ở cuối, thứ tự tool cố định |
| A | Tắt cache |
| B | Đưa timestamp lên đầu |
| C | Đảo thứ tự tool |
| D | Cắt output tool cũ |

Các chỉ số dự kiến theo dõi gồm token/cache usage, chi phí ước tính, thời gian API và tỷ lệ test pass. Việc giữ task cố định trong từng so sánh giúp quan sát từng thay đổi cấu hình.

## Thành phần chính

- **Agent loop và tools:** gọi Claude Messages API, thực thi tool trong workspace task và chạy pytest sau lượt làm việc.
- **Experiment runner:** chạy theo task, cấu hình và số lần lặp; tạo workspace và log riêng cho từng lượt.
- **Metrics:** tổng hợp usage/cache, thời gian và chi phí ước tính khi API trả response có dữ liệu phù hợp.
- **Dashboard:** trình bày log đã lưu, bảng tổng hợp, lỗi, transcript và diff. Dashboard chỉ đọc dữ liệu cục bộ, không gửi request API.

## Trạng thái kết quả hiện tại

Ma trận hiện có **45 lượt thử** (5 cấu hình × 3 task × 3 lần lặp). Cả 45 request gần nhất bị Anthropic API từ chối trước khi model trả response vì tài khoản hết credit. Do đó, chưa có dữ liệu hiệu năng để kết luận cấu hình nào có cache tốt hơn, rẻ hơn, nhanh hơn hoặc cho kết quả test tốt hơn. Các giá trị token hay thời gian bằng 0 trong log lỗi không phải phép đo thành công; các metric này cần được hiểu là chưa đo được (N/A).

Dashboard vẫn có thể dùng để kiểm tra pipeline log, xem trạng thái lỗi và tổng hợp các lượt thử. Đây là trạng thái vận hành hiện tại, không phải bằng chứng so sánh hiệu năng giữa các cấu hình.

## Cài đặt và chạy

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirement.txt
Copy-Item .env.example .env
```

Điền `ANTHROPIC_API_KEY` trong `.env` trên máy chạy. Không commit hoặc chia sẻ file này.

Chạy một task, ma trận thí nghiệm hoặc dashboard:

```powershell
python -m harness.agent --task "Fix cart total to multiply unit price by quantity." --workspace tasks/cart_total_bug --max-turns 8
python -m harness.runner --all --iterations 3
python -m streamlit run app.py
```

Danh sách task và cấu hình nằm trong `configs/tasks.json` và `configs/experiments.json`.

## Phạm vi và giới hạn

- Bộ task và số lần lặp hiện nhỏ, nên kết quả chỉ phù hợp cho minh họa và khảo sát ban đầu.
- Agent loop và bộ tool gọn nhẹ, không đại diện đầy đủ cho các coding agent thực tế.
- Số liệu được lấy từ Claude API và cách tính giá cấu hình trong repo; không mặc định đại diện cho model hoặc nhà cung cấp khác.
- Cần API trả response và cần chạy lại ma trận để thu thập usage, latency và kết quả test có thể so sánh.

## Tài liệu liên quan

- [README và hướng dẫn chạy](../README.md)
- [Bài toán và phạm vi](problem.md)
- [Sơ đồ kiến trúc](architecture.md)
- [Kết quả thí nghiệm](experiment-results.md)
- [Hướng dẫn dashboard](guides/step-7-dashboard-demo.md)
- [Slide và lời dẫn trình bày](presentation.md)
