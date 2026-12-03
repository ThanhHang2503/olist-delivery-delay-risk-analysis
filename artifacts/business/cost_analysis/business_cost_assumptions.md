# GIẢ ĐỊNH VÀ GIỚI HẠN PHÂN TÍCH CHI PHÍ NGHIỆP VỤ (`DEC-045`)

1. **Bản chất chi phí giả định:** Toàn bộ giá trị `Cost_FP` và `Cost_FN` chỉ là **đơn vị chi phí tương đối giả định**, KHÔNG phải dữ liệu chi phí tài chính thật (BRL/USD/VND) của sàn Olist.
2. **Không dùng để chọn lại ngưỡng:** Ngưỡng triển khai chính thức của `Main Model` vẫn khóa cố định ở `0.1547673640213468`.
3. **Khoảng hòa vốn định lượng trên Nominal Test (`14,171` đơn; `FP=1724`, `FN=984`):**
   - Thấp hơn `No-Alert` (`FN=1358`) khi `Cost_FN / Cost_FP > 4.6096` (tức bỏ sót 1 đơn đánh giá thấp đắt gấp > ~4.61 lần cảnh báo nhầm).
   - Thấp hơn `All-Alert` (`FP=12813`) khi `Cost_FN / Cost_FP < 11.2693`.
   - Trong khoảng `4.6096 < r < 11.2693`, `Main Model @ 0.1548` có chi phí tương đối thấp hơn cả hai cực trị.
4. **Giới hạn mô hình tuyến tính:** Công thức `FP*Cost_FP + FN*Cost_FN` chưa tính chi phí can thiệp cho `TP`, chi phí vận hành CSKH, xác suất can thiệp giúp đổi review, hay giới hạn nhân sự theo ngày.
