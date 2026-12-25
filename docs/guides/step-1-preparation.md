# Tài liệu thực hiện phần 1: Chuẩn bị

## Mục tiêu

Chuẩn bị repo, API key và project Python mẫu có bug. Tiêu chí hoàn tất của phần này là test baseline thất bại đúng theo bug đã cài.

## Các bước đã thực hiện

1. Xác nhận thư mục hiện tại là một Git repository bằng `git rev-parse --is-inside-work-tree` và kiểm tra remote đã cấu hình.
2. Kiểm tra trạng thái API key bằng `python-dotenv`, chỉ in kết quả có/không; không đọc hoặc ghi giá trị key vào tài liệu.
3. Đọc `tasks/cart_total_bug/cart.py`, `test_cart.py` và README của task để xác định hành vi mong đợi.
4. Chạy baseline bằng `python -m pytest tasks/cart_total_bug/test_cart.py -q`.
5. Ghi lại kết quả và các lệnh tái kiểm tra trong tài liệu này.

## Kết quả

| Hạng mục | Kết quả | Giải thích |
|---|---|---|
| Git repository | Đã có | Thư mục đang nằm trong repo Git và đã có remote `origin`. |
| API key | Đã cấu hình trong môi trường cục bộ | Chỉ xác nhận biến `ANTHROPIC_API_KEY` có giá trị. Giá trị bí mật không được hiển thị hoặc lưu trong tài liệu. |
| Project mẫu | Đã có | Task `cart_total_bug` chứa hàm tính tổng giỏ hàng và test tương ứng. |
| Bug chủ đích | Đã xác nhận | Hàm cộng đơn giá nhưng bỏ qua số lượng. Với dữ liệu test, hàm trả `3.75` thay vì `8.75`. |
| Baseline test | Thất bại như mong đợi | `1 failed`; assertion báo `3.75 != 8.75`. Đây là trạng thái đầu vào để agent ở phần sau sửa bug. |

## Lệnh kiểm tra lại

Chạy từ thư mục gốc repo:

```powershell
python -m pytest tasks/cart_total_bug/test_cart.py -q
```

Baseline dự kiến: một test thất bại vì số lượng chưa được nhân với đơn giá.

## Ghi chú

Repo đã tồn tại nên phần này không tạo repo mới. Trong lúc kiểm tra, Git hiển thị thay đổi có sẵn ở các file khác và nhiều mục `.venv`; chúng không thuộc phần 1 và không được chỉnh sửa trong công việc này.
