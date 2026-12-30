# Một dòng timestamp làm mất cache: tối ưu chi phí cho coding agent

> **Đối tượng:** người nghe biết lập trình nhưng chưa biết prompt caching<br>
> **Thời lượng:** khoảng 8 phút · **Số slide:** 8<br>
> **Dữ liệu:** bug `invoice_discount_bug`, Claude, trung bình 3 lần chạy mỗi cấu hình. Số liệu dùng để trình bày được làm tròn theo bảng bên dưới.

## Slide 1 — Mở đầu · 0:30

### Trên slide

**Một dòng timestamp làm mất cache**<br>
*Tối ưu chi phí cho coding agent*

> Vị trí của một dòng chữ có thể làm chi phí tăng gấp đôi không?

### Ý cần nói

“Một coding agent thường gửi lại cả hướng dẫn, file đã đọc và kết quả tool ở mỗi lượt. API không tự nhớ nội dung request trước; agent phải gửi lại phần context cần thiết. Hôm nay ta xem một dòng timestamp đặt sai chỗ có thể làm phần context lặp lại đó đắt lên thế nào.” Dừng lại ở câu hỏi, chưa trả lời.

## Slide 2 — Vấn đề · 1:00

### Trên slide

Biểu đồ input gửi theo từng lượt: **1.765 → 3.312 → 3.897 → 4.078 token**.

### Ý cần nói

“Trong mỗi lượt, model nhận thêm trạng thái mới: file, kết quả đọc code, lệnh test và phản hồi. API không tự nhớ nội dung request trước; agent phải gửi lại phần context cần thiết. Vì thế token input tăng dần, dù nhiều nội dung đã xuất hiện ở lượt trước.”

## Slide 3 — Prompt caching · 1:00

### Trên slide

`tools → system → messages`

- Cache so khớp **từ đầu prefix**.
- Cache write: **1,25×** giá input thường.
- Cache read: **0,1×** giá input thường.
- Prefix khớp đến đâu, phần sau đó mới được đọc từ cache.

### Ý cần nói

“Hãy coi request như một chuỗi bắt đầu từ tools, rồi system, rồi messages. Cache so khớp từ đầu. Nếu một dòng đầu tiên thay đổi, các phần theo sau không còn nằm trong cùng prefix ổn định để đọc lại. Việc ghi cache có phụ phí; lợi ích đến ở các lượt tiếp theo khi đọc lại prefix đó rẻ hơn.”

## Slide 4 — Harness và thí nghiệm · 1:00

### Trên slide

`model → tool → kết quả → model`

| Cấu hình | Thay đổi |
|---|---|
| A | Tắt cache |
| B | Cache bật, timestamp ở cuối |
| C | Cache bật, timestamp ở đầu system prompt |

Cùng bug, model, tool và yêu cầu.

### Ý cần nói

“Harness chạy một agent loop có giới hạn: model yêu cầu tool, tool trả kết quả, rồi model tiếp tục. Ta giữ task và công cụ như nhau, chỉ thay chiến lược cache và vị trí timestamp để quan sát usage, chi phí và kết quả test.”

## Slide 5 — Demo dashboard · 2:30

### Trên slide

**Replay A → So sánh A/B → Replay C → xóa timestamp → chạy lại → tổng hợp**

### Kịch bản thao tác và lời dẫn

1. **A · Replay (0:25):** chọn `8ed93048`. Chỉ biểu đồ input qua bốn lượt: 1.765, 3.312, 3.897, 4.078. Nói: “Các lượt sau gửi thêm trạng thái agent, trong đó có nhiều context lặp lại.”
2. **A/B · So sánh (0:35):** chọn A `8ed93048` và B `4ad96246`. Chỉ hai đường chi phí cộng dồn. Nói: “B ghi cache ở lượt đầu; từ lượt sau có cache read. Hai lần chạy đều pass.”
3. **C · Replay (0:30):** chọn C `205e5a3c`. Chỉ dòng `Current timestamp (UTC): …` màu đỏ ở đầu system prompt và cache read bằng 0. Nói: “Một dòng thay đổi ở đầu khiến phần sau không còn khớp prefix.”
4. **Sửa và chạy lại (0:40):** vào **Chạy agent**, chọn cấu hình C, xóa dòng `Current timestamp (UTC): {timestamp}`, nhấn Ctrl+Enter rồi chạy. Trong khi chờ, chỉ các bước đọc file, sửa file và test. Nói: “Chỉ đổi vị trí nội dung hay thay đổi: bỏ nó khỏi đầu prefix.”
5. **Kiểm chứng (0:20):** so C cũ `205e5a3c` với lần C đã sửa, rồi mở **Tổng hợp**. Chỉ test PASS, cache read khoảng 8.700 và hit rate khoảng 69%. Nói: “Sau khi bỏ dòng đó, cache read quay lại.”

Nếu API chậm hoặc lỗi, dùng log C đã sửa `7da93ec8` và nói rõ đây là lần chạy đã lưu trước: tổng chi phí 0,020488 USD, so với 0,040481 USD của C.

## Slide 6 — Kết quả · 1:00

### Trên slide

Trung bình 3 lần chạy mỗi cấu hình:

| | A: tắt cache | B: cache đúng cách | C: timestamp ở đầu |
|---|---:|---:|---:|
| Hit rate | 0% | 69% | 0% |
| Tổng chi phí (USD) | 0,0354 | 0,0201 | 0,0408 |
| So với A | – | −43% | +16% |
| Test pass | 3/3 | 3/3 | 3/3 |

**C tốn khoảng 2× B** (0,0408 / 0,0201 ≈ 2,03).

### Ý cần nói

“B giảm khoảng 43% so với A. C lại đắt hơn cả tắt cache vì gần như mỗi lượt đều phải ghi lại phần lớn prefix mà không đọc cache lần nào. Dù chi phí khác nhau, cả ba cấu hình đều pass test trong các lần chạy này.”

## Slide 7 — Giới hạn · 0:30

### Trên slide

- 1 bug nhỏ · 1 model · 3 lần chạy mỗi cấu hình
- Độ trễ các cấu hình chồng lấn; chưa thấy khác biệt rõ
- Kết quả minh họa, chưa khái quát cho task hoặc model khác

### Ý cần nói

“Mẫu này đủ để minh họa tác động của prefix, chưa đủ để khái quát. Khoảng độ trễ chồng lấn, nên chưa có căn cứ nói cấu hình nào nhanh hơn.”

## Slide 8 — Kết luận · 0:30

### Trên slide

> **Nội dung ổn định để trước, nội dung hay đổi để cuối.**

Có: trong thí nghiệm này, C tốn khoảng gấp đôi B.<br>
**Cảm ơn — mời đặt câu hỏi.**

### Ý cần nói

“Vậy câu trả lời là có: dòng timestamp ở đầu làm C tốn khoảng gấp đôi B. Khi thiết kế prompt, hãy giữ prefix ổn định và đẩy nội dung biến động về cuối.”

## Điều chỉnh thời lượng

- **Còn 5 phút:** gộp slide 2 với 3, gộp slide 7 với 8; demo bằng replay trong 1:30 và bỏ chạy live.
- **Đủ 10 phút:** chạy đủ 5 cảnh trong [DEMO.md](../DEMO.md) (khoảng 3 phút), dành thêm 1 phút giải thích vì sao C đắt hơn A, và để 30 giây dự phòng.

## Câu hỏi dễ gặp

- **Cache có làm agent sửa bug kém đi không?** Trong các lần chạy này, mọi cấu hình đều pass. Cache tránh xử lý lại prefix, không đổi nội dung request mà model nhận.
- **Vì sao không bỏ hẳn timestamp?** Nếu agent không cần thì có thể bỏ. Nếu cần, đặt nó ở cuối tin nhắn mới nhất như B.
- **Khi nào cache không có lợi?** Khi prompt ngắn hơn ngưỡng tối thiểu (1.024 token với model trong thí nghiệm), hoặc phần đầu không được dùng lại trước khi cache hết hạn (mặc định 5 phút).
