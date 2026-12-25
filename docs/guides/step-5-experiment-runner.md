# Bước 5: Experiment runner

`harness.runner` chạy task × cấu hình × lần lặp. Mỗi lượt được cấp `run_id` ngẫu nhiên và bắt đầu từ một bản sao mới của thư mục task trong `runs/<run_id>/workspace`; sửa đổi của lượt trước không được mang sang lượt sau.

## Ước lượng trước

Chạy mặc định để dùng task đầu tiên, baseline và một lần lặp:

```powershell
python -m harness.runner
```

Log JSON ở `logs/experiments/<run_id>.json` chứa prompt task, request từng lượt API (khi có response), usage, metrics, diff task và kết quả test. API key không nằm trong request log. Rates từ `configs/model.example.json` chỉ là ước tính; tổng chi phí hiển thị ở terminal.

## Chạy ma trận

Sau khi xem chi phí lượt mẫu, chạy toàn bộ task và cấu hình:

```powershell
python -m harness.runner --all --iterations 3
```

`configs/tasks.json` khai báo task, prompt và workspace. Có thể giới hạn ma trận bằng cách truyền một hoặc nhiều `--task <key>` và `--experiment <key>`. `--all` là chế độ chạy ma trận; nếu bỏ cờ này runner chỉ cho phép đúng một task, cấu hình và lần lặp để giữ bước ước lượng làm mặc định.

Mỗi workspace được giữ dưới `runs/` để có thể xem lại kết quả. Log và workspace experiment đã được thêm vào `.gitignore`.
