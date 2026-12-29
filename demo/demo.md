# Kịch bản demo (khoảng 5 phút)

**Chuẩn bị:** chạy trước cả 3 cấu hình với `invoice_discount_bug` để có log dự phòng. Đóng `.env` trước khi chia sẻ màn hình.

1. Nêu câu hỏi: vị trí của một timestamp ảnh hưởng thế nào đến cache?
2. Tab **Chạy agent**: chọn `invoice_discount_bug`, baseline, bấm chạy. Chỉ vào test FAIL ban đầu, các lượt, rồi test PASS.
3. Chỉ vào file và dòng lỗi, bảng usage từng lượt.
4. Sửa system prompt, chọn cấu hình B, chạy lại. Để so sánh công bằng ở bước 5, dùng cặp chạy có cùng prompt.
5. Tab **So sánh**: baseline với B, xem `cache_read_input_tokens` theo lượt.
6. Nêu giới hạn: ít lần chạy, bug nhỏ.

**Nếu API lỗi:** mở tab **Replay**, chọn log đã chạy trước, bấm **Phát lại từng bước**, và nói rõ đây là log đã ghi.
