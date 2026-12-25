Demo cho thấy **hai agent cùng sửa một lỗi, chỉ khác cách lắp context, và một bên tốn hơn hẳn**.

## Màn hình chính (số liệu minh họa)

```
Task: sửa test_cart_total

              BASELINE             TIMESTAMP ĐẦU PROMPT
Lượt          6/10                 6/10
Đang làm      edit_file cart.py    edit_file cart.py
Cache read    82.000 token         0 token
Cache write   19.000 token         101.000 token
Hit rate      80%                  0%
Chi phí       thấp                 cao hơn nhiều
```

## Những thứ sẽ show

1. **Agent làm việc trực tiếp:** từng bước đọc file, sửa code, chạy test.
2. **Số token theo từng lượt:** biểu đồ cột chồng gồm cache read, cache write và input thường.
3. **Chi phí cộng dồn:** hai đường tách xa dần qua mỗi lượt. Đây là hình ảnh dễ gây ấn tượng nhất.
4. **Chỗ làm mất cache:** đặt hai request liên tiếp cạnh nhau, tô đỏ dòng thay đổi.
5. **Kết quả task:** diff mã nguồn và trạng thái test, để chứng minh agent vẫn làm được việc.
6. **Bảng tổng kết:** 5 cấu hình với hit rate, chi phí, độ trễ, tỷ lệ pass.

## Trình tự demo (khoảng 5 phút)

| Bước | Nội dung |
|---|---|
| 1 | Giới thiệu bug và test đang fail |
| 2 | Chạy baseline và bản chèn timestamp song song |
| 3 | Mở diff để giải thích vì sao mất cache |
| 4 | Bật một công tắc khác, ví dụ cắt tool output, cho người xem đoán kết quả |
| 5 | Chốt bằng bảng tổng kết |

Gọi API trực tiếp có thể chậm hoặc lỗi mạng, nên hãy làm thêm **chế độ replay** phát lại log đã ghi. Bảng tổng kết cũng nên chạy sẵn từ trước, và khi dùng replay thì nói rõ với người xem.