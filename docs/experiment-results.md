# Kết quả chạy thí nghiệm

Ngày chạy: 25/12/2026. Ma trận dự kiến gồm 5 cấu hình × 3 task × 3 lần lặp = 45 lượt.

## Kết quả thực tế

Runner đã tạo đủ 45 log, phân bố 9 lượt cho mỗi cấu hình và 15 lượt cho mỗi task. Tuy nhiên, cả 45 request đều bị Anthropic API từ chối trước khi tạo response: `Your credit balance is too low to access the Anthropic API`. Vì vậy đây là 45 lượt thử gọi API, không phải 45 lượt agent hoàn tất.

| Cấu hình | Lượt thử | Lượt có response | Cache hit rate | Chi phí | Thời gian API | Số lượt agent | Test pass |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 9 | 0 | N/A | N/A | N/A | 0 | N/A |
| A: tắt cache | 9 | 0 | N/A | N/A | N/A | 0 | N/A |
| B: timestamp đầu prompt | 9 | 0 | N/A | N/A | N/A | 0 | N/A |
| C: đảo thứ tự tool | 9 | 0 | N/A | N/A | N/A | 0 | N/A |
| D: cắt tool output cũ | 9 | 0 | N/A | N/A | N/A | 0 | N/A |
| **Tổng** | **45** | **0** | **N/A** | **N/A** | **N/A** | **0** | **N/A** |

`N/A` nghĩa là không đo được. Log có 0 token và 0 ms vì lỗi xảy ra trước response; các số 0 này không đại diện cho chi phí hay hiệu năng thực nghiệm. Test của task cũng không được chạy (`not_run: true`).

## So sánh với baseline

Chưa thể kết luận cấu hình A–D rẻ hơn, nhanh hơn hoặc làm giảm tỷ lệ pass so với baseline. Mỗi cấu hình có cùng kết quả vận hành: 9/9 request bị từ chối do tài khoản Anthropic hết credit. Đây là lỗi điều kiện chạy chung, không phải khác biệt do cách dựng context. Không có dữ liệu để giải thích chênh lệch giữa các cấu hình.

## Cách hoàn tất

Sau khi tài khoản Anthropic có credit, chạy lại ma trận:

```powershell
python -m harness.runner --all --iterations 3
```

Các log chi tiết được lưu trong `logs/experiments/` (thư mục này bị Git ignore). Runner dùng bản sao workspace riêng cho từng lượt. Lần chạy hiện tại giữ nguyên đủ log lỗi để truy vết; cần chạy lại ma trận sau khi nạp credit để thu thập usage, latency và kết quả test có ý nghĩa.
