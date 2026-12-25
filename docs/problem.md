# Bài toán và phạm vi

## Bài toán

Coding agent gửi context đến model qua API ở mỗi lượt. Context gồm system prompt, định nghĩa tool, project rules và lịch sử hội thoại. Cách sắp xếp các phần này có thể ảnh hưởng đến prompt caching, số token, chi phí và độ trễ.

Repo cung cấp môi trường nhỏ, có kiểm soát để thử nghiệm cách tổ chức context khi agent xử lý các bug Python có test. Mục tiêu là ghi lại dữ liệu từng lượt để quan sát tác động của các cấu hình, không phải xây dựng coding agent đa năng.

## Công việc mini harness hỗ trợ

- Nhận task sửa bug Python; agent có thể đọc, sửa file và chạy test trong workspace.
- Tạo workspace riêng cho mỗi lượt thí nghiệm để thay đổi code không bị dùng chung.
- So sánh cache bật/tắt, vị trí timestamp, thứ tự tool và cách rút gọn output tool cũ.
- Lưu JSON log để dashboard lọc, tổng hợp, xem lỗi, replay transcript và so sánh diff.

## Câu hỏi nghiên cứu

Các lựa chọn khi dựng context ảnh hưởng thế nào đến cache usage, token, chi phí ước tính, latency và kết quả test? Để trả lời bằng dữ liệu, cần có response API và chạy đủ ma trận thí nghiệm.

## Trạng thái và giới hạn hiện tại

Ma trận đã tạo 45 lượt thử (5 cấu hình × 3 task × 3 lần lặp), nhưng cả 45 request bị API từ chối trước response do tài khoản Anthropic hết credit. Chưa có dữ liệu hiệu năng để kết luận cấu hình nào tốt hơn; token/cache, chi phí, latency và tỷ lệ hoàn thành chưa đo được. Log lỗi vẫn hữu ích để kiểm tra pipeline lưu và đọc trạng thái chạy.

Task mẫu và cấu hình nằm trong [`../tasks/`](../tasks/) và [`../configs/`](../configs/). Kiến trúc chi tiết ở [architecture.md](architecture.md), còn kết quả log hiện có ở [experiment-results.md](experiment-results.md).
