# Bước 7: Dashboard và demo

## Chạy dashboard

```powershell
python -m streamlit run app.py
```

Dashboard mặc định đọc `logs/experiments/*.json`. Có thể đổi thư mục log ở sidebar. Chọn **Hiện mọi lần thử lại** để kiểm tra tất cả file; mặc định chỉ lấy log mới nhất theo từng ô task × cấu hình × iteration. Bảng tổng hợp 5 cấu hình, biểu đồ lượt chạy/cache hit, lỗi, replay transcript, diff workspace và diff stable prefix giữa baseline với B đều lấy trực tiếp từ log. Màn hình không gọi API.

Các log trước khi agent nhận response có transcript rỗng. Khi đó prefix diff được báo chưa có, còn cache, latency, cost và test pass là N/A. Không diễn giải token/latency bằng 0 trong log lỗi thành phép đo thành công.

## Demo task: `cart_total_bug`, baseline và B

Chọn task `cart_total_bug`, sau đó đối chiếu baseline và B ở iteration 1. B đưa timestamp lên đầu system prompt; baseline đặt timestamp ở cuối. Với log có response, dashboard dựng unified diff từ `tools` và `system` của request đầu tiên, đồng thời cho phép mở từng turn, tool result, final response và diff workspace đã lưu.

Log hiện có cho task này đều dừng ở `api_error`, trước turn đầu tiên. Các lần gọi đầu báo `APIConnectionError`; lần chạy lại báo tài khoản Anthropic hết credit. Do đó demo hiện tại xác nhận được đường đọc log/replay lỗi, nhưng không có transcript hoặc request để chứng minh diff prefix, cũng không thể kết luận B ảnh hưởng đến pass rate hay hiệu năng. Sau khi API hoạt động, chạy lại đúng task/config:

```powershell
python -m harness.runner --task cart_total_bug --experiment baseline
python -m harness.runner --task cart_total_bug --experiment B
```

Rồi refresh dashboard để xem hai lượt mới nhất.

## Tổng hợp cả 5 cấu hình

Log thư mục hiện tại có hai lượt thử ma trận cho mỗi trong 45 ô (5 cấu hình × 3 task × 3 iteration): một lượt lỗi kết nối và một lượt bị từ chối do hết credit. Dashboard mặc định gộp theo ô và giữ log mới nhất, nên bảng trình bày 45 lượt cấu hình; bật **Hiện mọi lần thử lại** để xem đủ 90 bản ghi. Với log mới nhất, cả baseline, A, B, C và D đều có 9/9 request lỗi trước response, 0 response và 0 test đã chạy. Cache hit rate, chi phí và độ trễ là N/A cho cả năm cấu hình. Đây là kết quả trạng thái API, không phải kết luận xếp hạng cấu hình.

| Cấu hình | Thay đổi | Request bị từ chối trong log mới nhất | Có dữ liệu hiệu năng? |
|---|---|---:|---|
| Baseline | Cache bật, timestamp cuối, tool cố định | 9/9 | Không |
| A | Tắt cache | 9/9 | Không |
| B | Timestamp đầu | 9/9 | Không |
| C | Đảo thứ tự tool | 9/9 | Không |
| D | Cắt tool output cũ | 9/9 | Không |

Sau khi API có credit, dùng `python -m harness.runner --all --iterations 3` để thu thập lại dữ liệu. Dashboard sẽ đọc log mới mà không cần sửa app.
