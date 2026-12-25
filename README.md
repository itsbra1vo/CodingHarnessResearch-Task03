# CodingHarnessResearch-Task03

**Cache-aware Mini Harness** là một coding agent thu nhỏ, dùng để đo xem cách lắp ráp context ảnh hưởng thế nào đến hiệu quả prompt caching.

Agent có thể đọc file, sửa file và chạy test, trong đó từng chiến lược như thứ tự tool, vị trí nội dung động hay cách cắt lịch sử đều bật/tắt được. Chạy cùng một task với các cấu hình khác nhau, dashboard sẽ so sánh cache hit rate, chi phí, độ trễ và tỷ lệ hoàn thành.

**Giá trị chính:** cho thấy bằng số liệu quyết định thiết kế nào giúp tiết kiệm chi phí mà vẫn giữ được chất lượng của agent.

## Phát biểu bài toán
Cho một coding task và một cấu hình lắp ráp context, hãy chạy agent và đo xem cấu hình đó ảnh hưởng thế nào đến cache, chi phí và chất lượng.

## Input

| Input | Nội dung | Ví dụ |
|---|---|---|
| Task | Yêu cầu bằng ngôn ngữ tự nhiên | "Sửa lỗi để test `test_cart_total` pass" |
| Repo mẫu | Mã nguồn kèm test | Project Python nhỏ có lỗi cài sẵn |
| Project rules | File quy tắc của dự án | `AGENTS.md` |
| Cấu hình | Trạng thái các công tắc | `cache=on, timestamp=end, tool_order=fixed, history=append` |
| Tham số chạy | Model, TTL, số lần lặp, số lượt tối đa | TTL 5 phút, lặp 3 lần |

## Output

| Output | Nội dung |
|---|---|
| Kết quả task | Diff mã nguồn, test pass hay fail |
| Log từng lượt | Input token, cache read, cache write, output token, độ trễ |
| Chỉ số tổng hợp | Hit rate, tổng chi phí, thời gian, số lượt |
| Báo cáo so sánh | Bảng và biểu đồ giữa các cấu hình |

## Giải pháp

**1. Agent loop.** Gọi Claude API, thực thi tool mà model yêu cầu, gửi kết quả lại, dừng khi model báo xong hoặc hết số lượt. Sau đó harness tự chạy test để chấm.

**2. Context builder.** Một hàm nhận `(cấu hình, lịch sử)` và trả về request, xếp phần ổn định trước:

`tools → system → project rules → lịch sử → tin nhắn mới`

Mỗi công tắc chỉ thay đổi hàm này, agent loop giữ nguyên. Nhờ vậy khác biệt đo được là do cách lắp context.

**3. Metrics collector.** Đọc `usage` của mỗi response, tính:
- `hit rate = cache_read / (cache_read + cache_write + input)`
- `chi phí = tổng (số token mỗi loại × đơn giá tương ứng)`

**4. Experiment runner.** Chạy mọi tổ hợp task × cấu hình × số lần lặp. Mỗi lần chạy dùng repo sạch và `run_id` riêng để không hưởng cache của lần trước.

**5. Dashboard.** Dùng Streamlit đọc log, so từng cấu hình với baseline.

## Tiêu chí thành công
- Agent giải được ít nhất các task mẫu ở cấu hình baseline.
- Chạy được 5 cấu hình và 3 task chỉ bằng một lệnh.
- Giải thích được vì sao mỗi cấu hình tốn hơn hoặc rẻ hơn baseline.

Với 5 cấu hình × 3 task × 3 lần lặp là 45 lượt chạy, nên hãy chạy thử một task trước để ước lượng tiền API.