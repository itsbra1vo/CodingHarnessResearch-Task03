# Mini harness "cache-aware"

## Vấn đề
Mỗi lượt, coding agent gửi lại gần như toàn bộ context: tool, system prompt, project rules và lịch sử. Phần này ngày càng dài. Cache giúp không phải trả đủ giá cho phần lặp lại, nhưng chỉ cần một thay đổi nhỏ ở đầu prompt là phần phía sau mất cache.

## Mục tiêu
Trả lời bằng số liệu: **mỗi quyết định lắp ráp context ảnh hưởng thế nào đến chi phí, độ trễ và khả năng hoàn thành task?**

## Kiến trúc

```
Task → Agent loop ⇄ Tools (read_file, edit_file, run_tests)
            ↓
     Context builder ← các công tắc
            ↓
        Claude API → usage → Metrics → Dashboard A/B
```

Context được xếp từ ổn định nhất đến hay thay đổi nhất:

**Tools → System prompt → Project rules → Lịch sử → Tin nhắn mới**

## Vì sao đáng làm
Với TTL 5 phút, ghi cache đắt hơn input thường 25%, còn đọc cache ở nhiều model chỉ bằng 10% giá input.

Ví dụ giả định: 10 lượt, mỗi lượt gửi đúng 20.000 token giống nhau.
- **Không cache:** tính như 200.000 token.
- **Có cache:** 25.000 cho lần ghi và 18.000 cho 9 lần đọc, tổng 43.000.
- **Tiết kiệm:** khoảng 78% chi phí input.

Agent thật có context tăng dần nên con số sẽ khác, và đó là thứ dự án cần đo.

## Thí nghiệm

| Cấu hình | Thay đổi | Câu hỏi |
|---|---|---|
| Baseline | Tối ưu đầy đủ | Mức tốt nhất đạt được là bao nhiêu? |
| A | Tắt cache | Cache tiết kiệm được bao nhiêu? |
| B | Giờ hiện tại ở đầu system prompt | Một dòng động gây thiệt hại thế nào? |
| C | Xáo thứ tự tool | Thứ tự có quan trọng không? |
| D | Cắt bớt tool output cũ | Giảm token có bù được việc mất cache không? |

Mỗi lần chỉ đổi một yếu tố so với baseline. Cấu hình D đáng chú ý nhất, vì kết quả không hiển nhiên.

**Đo:** hit rate, chi phí mỗi task, thời gian đến token đầu tiên, số lượt, tỷ lệ test pass.

## Kịch bản demo
1. Giao cùng một bug cho baseline và cấu hình B.
2. Hai cột chạy song song, chi phí cộng dồn theo từng lượt.
3. Chỉ ra dòng làm mất cache.
4. Chốt bằng bảng tổng hợp cả 5 cấu hình.

## Giới hạn cần nói rõ
- Số task và số lần chạy ít, nên kết quả chỉ mang tính minh họa.
- Mini harness đơn giản hơn nhiều so với Claude Code hay Codex.
- Số liệu dựa trên Claude API, chưa chắc đúng với nhà cung cấp khác.

Nếu bạn cần bản này dưới dạng slide để thuyết trình, tôi có thể dựng luôn.