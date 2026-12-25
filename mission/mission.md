Tính đến hạn 30/12, bạn còn **6 ngày kể cả hôm nay**. Lịch dưới đây giả định bạn chưa bắt đầu viết code.

| Bước | Ngày | Việc cần làm | Xong khi |
|---|---|---|---|
| 1. Chuẩn bị | 25/12 | Lấy API key, tạo repo, tạo project mẫu có bug và test | Test fail đúng như ý |
| 2. Agent loop | 25/12 | Gọi API, viết 3 tool `read_file`, `edit_file`, `run_tests` | Agent tự sửa được bug |
| 3. Context builder và metrics | 26/12 | Tách hàm dựng request, đặt `cache_control`, ghi `usage` ra file log | Từ lượt 2 có `cache_read` lớn hơn 0 |
| 4. Công tắc | 27/12 | Làm cấu hình tắt cache, timestamp đầu prompt, xáo tool, cắt tool output | Mỗi công tắc bật/tắt độc lập |
| 5. Thí nghiệm | 28/12 | Viết runner, thêm task, chạy và kiểm tra số liệu | Có bảng so sánh 5 cấu hình |
| 6. Dashboard | 29/12 | Màn hình A/B, biểu đồ chi phí, diff prefix, chế độ replay | Demo chạy được từ log |
| 7. Hoàn thiện | 30/12 | README, slide, quay video, tập demo | Trình bày gọn trong thời gian cho phép |

**Cấu trúc thư mục gợi ý**

```
harness/
  agent.py      # vòng lặp
  tools.py      # read, edit, run_tests
  context.py    # dựng request theo cấu hình
  metrics.py    # usage, chi phí
  runner.py     # chạy thí nghiệm
  app.py        # dashboard Streamlit
configs/        # mỗi cấu hình một file
tasks/          # repo mẫu có bug
logs/           # kết quả JSONL
```

**Lưu ý khi làm**
- **Kiểm tra cache sớm:** nếu `cache_read` vẫn bằng 0, thường là do prompt dưới ngưỡng token tối thiểu hoặc prefix bị thay đổi.
- **Ghi log đầy đủ từ đầu:** lưu request (không kèm API key) và `usage`, để làm diff và replay mà không phải chạy lại.
- **Nếu trễ tiến độ:** giữ 3 cấu hình (baseline, tắt cache, timestamp đầu prompt) và 1 task. Như vậy vẫn đủ cho một demo rõ ràng.

Hôm nay chỉ cần xong bước 1 và 2. Tôi có thể viết sẵn `agent.py` và `tools.py` để bạn chạy thử.