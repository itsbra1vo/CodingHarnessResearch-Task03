# Demo runbook

## Mục tiêu

Trình bày trong khoảng 5 phút: câu hỏi nghiên cứu, cấu hình, dashboard và giới hạn bằng chứng hiện có. Log hiện tại là log lỗi API; không mô tả chúng như kết quả cache hoặc agent thành công.

## Chuẩn bị trước buổi demo

1. Cài dependencies nếu môi trường chưa sẵn: `pip install -r requirement.txt`.
2. Xác nhận log nằm trong `logs/experiments/`. Không cần gọi API để trình bày log hiện có.
3. Khởi chạy dashboard:

   ```powershell
   python -m streamlit run app.py
   ```

4. Chọn thư mục log đúng trong sidebar. Để xem cả các lần retry, bật **Hiện mọi lần thử lại**.
5. Kiểm tra trước một task như `cart_total_bug`, bảng tổng hợp cấu hình và một record `api_error`.
6. Đóng `.env` và terminal có thể làm lộ bí mật trước khi quay/chia sẻ màn hình.

## Kịch bản 5 phút

| Thời gian | Hành động | Điểm cần nói |
|---|---|---|
| 0:00–0:40 | Giới thiệu câu hỏi và sơ đồ harness | So sánh lựa chọn lắp ráp context |
| 0:40–1:20 | Nêu baseline và A–D | Mỗi cấu hình thay đổi một lựa chọn |
| 1:20–2:30 | Mở task và bảng tổng hợp | 45 lượt thử, không phải 45 lượt agent hoàn tất |
| 2:30–3:30 | Mở log lỗi | API từ chối trước response; không có transcript/usage để đo |
| 3:30–4:20 | Nêu ba giới hạn | Mẫu nhỏ, harness đơn giản, Claude không đại diện provider khác |
| 4:20–5:00 | Nêu bước tiếp | Chạy lại khi API hoạt động, sau đó mở rộng mẫu |

## Nếu API đã hoạt động và muốn chạy demo live

Trước buổi trình bày, ước lượng chi phí bằng một lượt đơn. Chạy hai cấu hình trên cùng task để minh họa; không chạy toàn bộ ma trận live trừ khi đã xác nhận chi phí và thời gian phù hợp.

```powershell
python -m harness.runner --task cart_total_bug --experiment baseline
python -m harness.runner --task cart_total_bug --experiment B
```

Refresh dashboard sau khi runner hoàn tất. Chỉ trình bày usage hoặc test result nếu log thực sự có response và test đã chạy. Nếu API lỗi hoặc mạng chậm, quay lại log đã chuẩn bị và nói rõ đó là log đã ghi trước.

## Sau demo

Để có kết luận hiệu năng, cần chạy lại ma trận sau khi API hoạt động, xác nhận request có response, rồi tăng số task và lần lặp. Không suy ra cache hit từ giá trị 0 trong record lỗi; các metric chưa có response phải được gọi là N/A.
