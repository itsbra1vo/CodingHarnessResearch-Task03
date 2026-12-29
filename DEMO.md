# Demo: prompt caching khi agent sửa bug (khoảng 3 phút)

> Số liệu lấy từ log chạy thật ngày 29/12/2026, model `claude-sonnet-5`, bug `invoice_discount_bug`. **Mỗi cấu hình chỉ chạy 3 lần trên 1 bug nhỏ, nên kết quả chỉ mang tính minh họa.**

## Chuẩn bị

1. Đóng `.env`, phóng to trình duyệt để chữ dễ đọc.
2. Chạy `python -m streamlit run app.py`.
3. Các lần chạy dùng trong demo (nhận ra bằng 8 ký tự cuối):

| Cấu hình | Mã | Khác gì |
|---|---|---|
| A | `8ed93048` | Tắt cache |
| B | `4ad96246` | Bật cache, timestamp ở cuối tin nhắn mới nhất |
| C | `205e5a3c` | Bật cache, timestamp đổi mỗi lượt ở đầu system prompt |
| C đã sửa (dự phòng cảnh 4) | `7da93ec8` | C sau khi xóa dòng timestamp |

Trong ô chọn lần chạy, gõ mã rồi nhấn Enter.

## Kịch bản

### Cảnh 1 · Vấn đề (30 giây)

- **Thao tác:** tab **Replay**, chọn A `8ed93048`.
- **Màn hình:** biểu đồ "Token input gửi lại ở mỗi lượt", 4 cột màu cam cao dần: 1.765 → 3.312 → 3.897 → 4.078 token.
- **Nói:** "Đây là một agent đang sửa bug tính giảm giá. API không nhớ gì, nên mỗi lượt agent phải gửi lại toàn bộ: hướng dẫn, file đã đọc, kết quả test. Bốn lượt, hơn 13 nghìn token, và phần lớn là nội dung lặp lại."

### Cảnh 2 · A so với B (40 giây)

- **Thao tác:** tab **So sánh 2 lần chạy**, lần 1 chọn A `8ed93048`, lần 2 chọn B `4ad96246`.
- **Màn hình:** hai đường cộng dồn tách nhau dần, bảng số liệu ở dưới.

| Tổng chi phí cộng dồn (USD) | Lượt 1 | Lượt 2 | Lượt 3 | Lượt 4 |
|---|---:|---:|---:|---:|
| A | 0,00516 | 0,01701 | 0,02508 | 0,03553 |
| B | 0,00588 | 0,01532 | 0,01772 | 0,02076 |

- **Nói:** "Cùng bug, cùng model, chỉ bật cache. Lượt đầu B đắt hơn một chút vì phải ghi cache. Từ lượt hai, B đọc lại phần cũ với giá bằng một phần mười. Cuối cùng B rẻ hơn khoảng 42%, và cả hai đều sửa đúng bug."

### Cảnh 3 · Một dòng làm mất cache (35 giây)

- **Thao tác:** tab **Replay**, chọn C `205e5a3c`. Chỉ vào dòng đỏ, rồi biểu đồ bên trái.
- **Màn hình:** dòng `Current timestamp (UTC): …` tô đỏ ở đầu system prompt. Biểu đồ gần như toàn cache write, cache read bằng 0 ở cả 4 lượt.
- **Nói:** "Cấu hình C vẫn bật cache, nhưng dòng đầu tiên là giờ hiện tại, và nó đổi ở mỗi lượt. Cache so khớp từ đầu, nên sai một dòng đầu là mất hết phía sau. Tệ hơn, C ghi lại cache mỗi lượt nên còn đắt hơn cả khi tắt cache, khoảng 14%."

### Cảnh 4 · Sửa prompt và chạy lại (50 giây)

- **Thao tác:**
  1. Tab **Chạy agent**, cấu hình **C**.
  2. Trong ô System prompt, xóa dòng `Current timestamp (UTC): {timestamp}`, nhấn Ctrl+Enter.
  3. Bấm **Chạy agent** (khoảng 10–20 giây). Trong lúc chờ, chỉ vào từng bước.
  4. Tab **So sánh 2 lần chạy**: lần 1 chọn C `205e5a3c`, lần 2 chọn "C đã sửa" mới nhất.
- **Màn hình:** test PASS, `invoice.py` dòng 28–29. Ở bảng so sánh, cache read từ 0 lên khoảng 8.700, hit rate từ 0% lên khoảng 69%.
- **Nói:** "Tôi chỉ xóa đúng dòng đó rồi chạy lại. Agent đọc file, sửa, chạy test, và pass. Cache quay lại, chi phí giảm khoảng một nửa."
- **Nếu API lỗi hoặc chậm:** chọn log `7da93ec8` và nói rõ đây là lần chạy đã ghi trước. Lần đó tổng chi phí là 0,020488 so với 0,040481 USD của C (giảm 49%).

### Cảnh 5 · Kết luận (25 giây)

- **Thao tác:** tab **Tổng hợp**.
- **Màn hình:** bảng lần chạy mới nhất của mỗi cấu hình.
- **Nói:** "Cả bốn đều sửa đúng bug, chỉ khác chi phí. Quy tắc rút ra: **nội dung ổn định để trước, nội dung hay đổi để cuối.** Đây là ít lần chạy trên một bug nhỏ, nên con số chỉ để minh họa."

## Bảng tổng hợp

Lần chạy dùng trong demo:

| | A | B | C | C đã sửa |
|---|---:|---:|---:|---:|
| Input thường | 13.052 | 8 | 8 | 8 |
| Cache write | 0 | 4.062 | 12.806 | 3.933 |
| Cache read | 0 | 8.938 | 0 | 8.749 |
| Output | 943 | 880 | 845 | 889 |
| Hit rate | 0% | 68,7% | 0% | 68,9% |
| Độ trễ API (giây) | 8,3 | 7,7 | 7,5 | 9,1 |
| Số lượt | 4 | 4 | 4 | 4 |
| Test | PASS | PASS | PASS | PASS |
| Chi phí input (USD) | 0,026104 | 0,011959 | 0,032031 | 0,011598 |
| Tổng chi phí (USD) | 0,035534 | 0,020759 | 0,040481 | 0,020488 |

Trung bình 3 vòng chạy của A, B, C:

| | A | B | C |
|---|---:|---:|---:|
| Chi phí input (USD) | 0,02618 | 0,01150 | 0,03204 |
| So với A | – | −56% | +22% |
| Tổng chi phí (USD) | 0,03535 | 0,02008 | 0,04083 |
| So với A | – | −43% | +16% |
| Độ trễ API, thấp nhất – cao nhất (giây) | 8,0 – 10,7 | 7,3 – 8,2 | 7,5 – 8,6 |
| Test pass | 3/3 | 3/3 | 3/3 |

Đơn giá `claude-sonnet-5` (USD/1 triệu token): input 2, cache write 2,5, cache read 0,2, output 10. Nguồn: [trang giá chính thức](https://platform.claude.com/docs/en/about-claude/pricing), xem ngày 29/12/2026, lưu ở `configs/model.example.json`.

## Lưu ý khi được hỏi

- **Độ trễ:** các khoảng chồng lên nhau, nên không kết luận cache làm agent nhanh hơn ở prompt ngắn cỡ này.
- **Vì sao C đắt hơn A:** ghi cache có giá 1,25 lần input thường. C ghi lại gần như toàn bộ ở mỗi lượt mà không đọc lại được lần nào.
- **Vì sao "input thường" của B chỉ là 8:** trường này chỉ đếm token nằm ngoài cache; phần còn lại nằm ở cache write và cache read.
- **Lượt so sánh có công bằng không:** cùng bug, model, tool, yêu cầu; thinking tắt ở mọi cấu hình. A và B chỉ khác cache. B và C chỉ khác vị trí timestamp. Output của model vẫn dao động giữa các lần.
- **`run_id`:** nằm trong system prompt và cố định suốt một lần chạy, nên các lần chạy không dùng chung cache.
- **Điều kiện cache:** `claude-sonnet-5` cần tiền tố từ 1.024 token. Lượt 1 đã có khoảng 1.760 token, nên đủ.
- **Lần chạy không đưa vào bảng:** một lần thử B ban đầu (`b89fb958`), vì khi đó `run_id` còn nằm ở vị trí khác trong prompt. Lần đó cũng pass và có cache read từ lượt 2.
