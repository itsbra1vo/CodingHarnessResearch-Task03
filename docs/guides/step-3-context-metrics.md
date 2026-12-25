# Bước 3: Context builder và metrics

`harness/context.py` dựng request độc lập khỏi agent loop, ghép project rules từ `AGENTS.md` vào system sau system prompt, rồi giữ lịch sử và lượt mới ở messages. Tool definitions được gửi trước system; cache breakpoints được đặt ở cuối tools và system để prefix ổn định có thể tái sử dụng.

`harness/metrics.py` chuẩn hóa từng response: input, cache read, cache write, output, độ trễ, hit rate và chi phí USD ước tính. Hit rate dùng `cache_read / (input + cache_read + cache_write)`. Chi phí chỉ có khi truyền rates theo USD trên một triệu token bằng `--pricing`; mẫu Sonnet 4.5 nằm trong `configs/model.example.json`.

## Cấu hình thử nghiệm

`configs/experiments.json` định nghĩa năm cấu hình. Baseline bật cache, đặt timestamp cuối system prompt, giữ thứ tự tool cố định và giữ nguyên tool output trong history. Mỗi biến thể A–D đổi đúng một trường:

| Cấu hình | Khác biệt so với baseline |
|---|---|
| Baseline | Cấu hình đầy đủ |
| A | Tắt prompt cache |
| B | Đưa timestamp hiện tại lên đầu system prompt |
| C | Đảo thứ tự khai báo tools |
| D | Thay tool output cũ trong history bằng placeholder, giữ nguyên hai tool result mới nhất |

Timestamp được chụp một lần khi bắt đầu run để nhất quán giữa các lượt và không làm prefix cache thay đổi trong cùng run.

Chọn cấu hình bằng `--experiment` (mặc định là `baseline`):

```powershell
python -m harness.agent --task "Fix cart_total so each unit price is multiplied by its quantity." --workspace tasks/cart_total_bug --experiment C --max-turns 8 --pricing configs/model.example.json
```

`--no-cache` vẫn có thể dùng để tắt cache thủ công; khi dùng cùng `--experiment`, cache sẽ bị tắt dù cấu hình đã chọn bật cache.

```powershell
python -m harness.agent --task "Fix cart_total so each unit price is multiplied by its quantity." --workspace tasks/cart_total_bug --max-turns 8 --pricing configs/model.example.json --output logs/cart_total.json
```

Mỗi response trong transcript có `request`, usage thô và `metrics`; kết quả cấp run có tổng tokens, hit rate, tổng độ trễ và chi phí. Request log không chứa API key. Dùng `--no-cache` để chạy đối chứng.

Prompt cache có ngưỡng token tối thiểu theo model. Nếu `cache_read_input_tokens` bằng 0, kiểm tra `cache_creation_input_tokens`, độ dài prefix ổn định, thứ tự tools/system/rules và xem request kế tiếp có giữ nguyên prefix trong TTL hay không. Lượt đầu thường tạo cache; lượt kế tiếp mới có cơ hội đọc cache.
