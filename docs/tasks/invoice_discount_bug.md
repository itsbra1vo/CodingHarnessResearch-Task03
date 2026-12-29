# Task: Sửa lỗi tính giảm giá hóa đơn

## Yêu cầu dành cho agent

Sửa `invoice_total` để `discount_percent` được áp dụng theo phần trăm trên tổng phụ của hóa đơn trước khi tính thuế. Giữ nguyên API dùng `Decimal`, quy tắc kiểm tra dữ liệu và cách làm tròn half-up đến hai chữ số thập phân.

## Kết quả mong đợi

Với các khoản tiền `120.00` và `80.00`, giảm giá 10% và thuế 8%, tổng phụ là `200.00`, tổng sau giảm giá là `180.00`, và tổng phải trả là `194.40`. Giảm giá 100% phải cho tổng bằng 0; thuế được tính sau khi giảm giá.

## Vị trí lỗi

Trong `tasks/invoice_discount_bug/invoice.py`, bên trong `invoice_total`, tại phép tính biến `discounted`.

## Nguyên nhân

Code lấy con số phần trăm trừ trực tiếp khỏi tổng phụ. Giá trị phần trăm không có đơn vị tiền tệ, nhưng đang bị xử lý như một khoản tiền (`10.00`) thay vì tính 10% của tổng phụ.

## Loại lỗi

Lỗi nghiệp vụ/tính toán do nhầm đơn vị giữa phần trăm và tiền.

## Cách sửa đúng

Tính số tiền giảm giá bằng `subtotal * discount / Decimal("100")`, trừ khoản đó khỏi tổng phụ, rồi tính thuế trên tổng sau giảm giá. Giữ toàn bộ phép tính ở kiểu `Decimal` và dùng helper `round_money` hiện có để làm tròn tổng phải trả.

## File liên quan và context ổn định

- `invoice.py`: logic tính hóa đơn và lỗi có chủ đích.
- `money.py`: helper chuyển đổi `Decimal` và làm tròn.
- `test_invoice.py`: hành vi mong đợi và các ca kiểm tra biên.
- `AGENTS.md`: quy ước dự án được gửi làm system context ổn định ở mỗi lượt agent.
