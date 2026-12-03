# 04 — BIVARIATE ANALYSIS REPORT (TASK 03.5)

## 1. Giao trễ vs Đánh giá thấp (`POP_DELIVERY_REVIEW`, `n = 95,801`)
- Bảng [delay_vs_review.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/delay_vs_review.csv) và biểu đồ [delay_vs_low_review.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/eda/customer_experience/delay_vs_low_review.png):
  - **Không trễ (`is_late = 0`, `n = 89,420`):** `9.26%` đánh giá `<= 2` sao (`early >7d`: `8.96%`, `early 1–7d`: `10.25%`, `exact day 0`: `12.42%`).
  - **Giao trễ (`is_late = 1`, `n = 6,381`):** `62.40%` đánh giá `<= 2` sao — cao hơn `+53.15 điểm %` (gấp `6.74x`).

## 2. Thời gian xử lý & vận chuyển theo trạng thái giao trễ
- Biểu đồ [processing_vs_transit_time.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/eda/delivery/processing_vs_transit_time.png):
  - `Median processing_time_hours`: `83.9h` (đơn trễ) vs `51.6h` (đơn không trễ) → chênh `+32.3h`.
  - `Median transit_time_hours`: `628.8h` (~`26.2` ngày, đơn trễ) vs `166.7h` (~`6.9` ngày, đơn không trễ) → chênh `+462.1h` (~`19.3` ngày, gấp `3.77x`).

## 3. Khoảng cách, Phí vận chuyển & Thuộc tính sản phẩm vs Giao trễ
- **Khoảng cách (`distance_analysis.csv`):** Tỷ lệ giao trễ tăng dần rõ rệt từ `4.42%` (`0–50 km`, `n=11,747`) và `4.63%` (`50–200 km`) lên `6.42%` (`200–500 km`), `7.12%` (`500–1,000 km`) và `10.41%` (`> 1,000 km`, `n=15,345`).
- **Trọng lượng sản phẩm (`product_characteristic_analysis.csv`):** Trên tập đủ 100% trọng lượng (`n = 96,431`), tỷ lệ giao trễ tăng nhẹ theo trọng lượng từ `6.53%` (`<= 500 g`) lên `7.06%` (`5–10 kg`) và `8.87%` (`> 10 kg`), kèm phí ship trung bình tăng từ `16.14 BRL` lên `64.50 BRL`.
- **Phí vận chuyển:** Đơn giao trễ có phí vận chuyển cao hơn đơn đúng hạn (`Cliff's delta = 0.1204`, `H06`), vì cước phí phản ánh quãng đường xa và hàng nặng hơn chứ không phải dịch vụ giao nhanh.
- **Đơn nhiều người bán (`multi_seller_analysis.csv`):** Một phát hiện thú vị từ dữ liệu thật là `1,256` đơn `multi-seller` có tỷ lệ trễ thấp hơn (`1.04%` vs `6.85%`), nhưng lại có tỷ lệ đánh giá thấp tổng thể rất cao (`47.31%` vs `13.76%` ở single-seller) — cho thấy trải nghiệm xấu ở đơn tách kiện không chỉ đến từ trễ hẹn.
