# Slide và lời dẫn video

Tài liệu này là bản nội dung trình chiếu và kịch bản quay video khoảng 4–5 phút. Có thể đưa từng slide vào PowerPoint/Google Slides. Dùng dashboard với log cục bộ; không đưa API key hoặc `.env` lên màn hình.

## Slide 1 — Câu hỏi nghiên cứu (20 giây)

**Cache-aware Mini Harness**  
Cách bố trí context có ảnh hưởng thế nào đến prompt caching của coding agent?

- Giữ task và agent loop, thay đổi một chiến lược context mỗi cấu hình.
- Quan sát usage/cache, chi phí, thời gian và test pass.

**Lời dẫn:** “Đây là mini harness để quan sát cách một số lựa chọn lắp ráp context có thể ảnh hưởng đến prompt caching khi agent sửa bug.”

## Slide 2 — Harness chạy ra sao (35 giây)

`Task + repo mẫu → context builder → Claude API → read/edit/test tools → log JSON → dashboard`

- Task mẫu là các bug Python nhỏ có test.
- Mỗi lượt làm việc trên workspace riêng.
- Dashboard đọc log đã lưu và có thể replay transcript.

**Lời dẫn:** “Agent nhận task, dùng tool đọc và sửa code rồi chạy test. Runner lưu từng lượt để có thể kiểm tra lại trong dashboard.”

## Slide 3 — Các biến thể context (35 giây)

| Cấu hình | Thay đổi chính |
|---|---|
| Baseline | Cache bật, timestamp cuối, thứ tự tool cố định |
| A | Tắt cache |
| B | Đưa timestamp lên đầu |
| C | Đảo thứ tự tool |
| D | Cắt output tool cũ |

**Lời dẫn:** “Mỗi biến thể thay đổi một lựa chọn. Thiết kế này giúp đặt câu hỏi cụ thể về prefix ổn định và cache.”

## Slide 4 — Kết quả chạy hiện tại (50 giây)

- Ma trận dự kiến: 5 cấu hình × 3 task × 3 lần lặp = **45 lượt thử**.
- **45/45 request bị từ chối trước response** vì Anthropic API báo tài khoản hết credit.
- Response: **0**; test được chạy sau agent: **0**.
- Cache hit, chi phí, latency và tỷ lệ hoàn thành: **chưa đo được (N/A)**.

**Lời dẫn:** “Đây là số lượt thử gọi API, không phải 45 lượt agent hoàn tất. Vì lỗi xảy ra trước response, ta chưa có dữ liệu để xếp hạng các cấu hình.”

## Slide 5 — Demo dashboard (45 giây)

1. Mở dashboard và chọn task `cart_total_bug`.
2. Chỉ bảng log lỗi và trạng thái `api_error`.
3. Mở một lượt để cho thấy lỗi xảy ra trước turn đầu; transcript và usage không có.
4. Chuyển sang tổng hợp cấu hình để thấy số request bị từ chối và các metric N/A.

**Lời dẫn:** “Dashboard chứng minh pipeline lưu và đọc trạng thái lỗi. Nó không chứng minh một cấu hình tiết kiệm token hơn cấu hình khác.”

## Slide 6 — Giới hạn và bước tiếp (45 giây)

- Ít task và ít lần lặp: kết quả chỉ mang tính minh họa.
- Mini harness đơn giản hơn coding agent thực tế.
- Số liệu Claude API không mặc định đại diện cho nhà cung cấp khác.
- Muốn so sánh hiệu năng, cần API hoạt động, chạy lại ma trận và tăng task/lần lặp.

**Lời dẫn:** “Kết luận phù hợp hiện tại là về trạng thái hệ thống và giới hạn dữ liệu. Sau khi API có thể trả response, cần chạy lại và mở rộng mẫu trước khi đưa ra kết luận hiệu năng.”

## Lời dẫn video liền mạch (4–5 phút)

“Xin chào, đây là Cache-aware Mini Harness. Mục tiêu là quan sát xem cách lắp ráp context có liên quan thế nào đến prompt caching khi một coding agent xử lý bug nhỏ.

Harness nhận một task và repo mẫu, dựng request cho Claude API, rồi cho agent dùng các tool đọc file, sửa file và chạy test. Mỗi lượt có workspace riêng và được ghi thành log để dashboard đọc lại.

Ma trận có baseline cùng bốn biến thể. Các biến thể lần lượt tắt cache, đổi vị trí timestamp, đảo thứ tự tool và cắt output tool cũ. Ý tưởng là giữ phần còn lại càng ổn định càng tốt để phân tích từng lựa chọn.

Kết quả cần diễn giải cẩn thận. Ma trận 5 cấu hình, 3 task, 3 lần lặp tạo 45 lượt thử. Trong log hiện tại, cả 45 request đều bị Anthropic API từ chối vì tài khoản hết credit, trước khi model trả response. Do đó không có lượt agent hoàn thành và test cũng chưa chạy. Cache hit, chi phí, độ trễ và tỷ lệ pass đều chưa đo được. Không thể dùng các log này để nói cấu hình nào tốt hơn.

Dashboard vẫn hữu ích để trình bày pipeline ghi log, lọc task, xem lỗi và tổng hợp các lượt thử. Khi mở một record, ta thấy lỗi API xảy ra trước turn đầu. Đây là demo khả năng quan sát và replay log lỗi, không phải replay một phiên agent thành công.

Có ba giới hạn chính. Thứ nhất, số task và số lần lặp nhỏ nên kết quả chỉ mang tính minh họa. Thứ hai, mini harness có agent loop và tool set đơn giản hơn coding agent thực tế. Thứ ba, usage và hành vi cache của Claude API không đại diện mặc định cho nhà cung cấp khác.

Bước tiếp theo là chạy lại ma trận khi API hoạt động, kiểm tra từng log có response và test result, rồi tăng quy mô task và số lần lặp. Khi đó mới có thể đánh giá khác biệt về cache, chi phí, độ trễ và chất lượng.”

## Gợi ý quay

- Quay màn hình dashboard và terminal, dùng font đủ lớn.
- Chuẩn bị dashboard chạy sẵn và chọn thư mục log trước khi ghi hình.
- Không quay `.env`, API key hoặc thông tin tài khoản.
- Nếu dùng ảnh chụp, ghi chú rõ đây là log lỗi API hiện tại; không thêm số liệu minh họa giả như thể là kết quả đo.
