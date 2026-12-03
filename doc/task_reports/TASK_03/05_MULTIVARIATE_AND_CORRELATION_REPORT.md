# 05 — MULTIVARIATE, CORRELATION & STRATIFICATION REPORT (TASK 03.6)

## 1. Ma trận tương quan (`correlation_matrix.csv` & FIG-17)
Toàn bộ cột ID, ZIP code, cờ nhị phân và biến lịch đều bị loại trừ trước khi tính tương quan (`select_continuous_eda_columns()`). Kết quả nổi bật trên [correlation_matrix.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/correlation_matrix.csv) và [numeric_correlation_heatmap.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/eda/correlation/numeric_correlation_heatmap.png):
- `total_price` ↔ `total_payment_value`: `Spearman rho = 0.990` (`Pearson r = 0.996`, `n = 98,665`) — xác nhận tính nhất quán kế toán nội bộ (trừ chiết khấu voucher/lệch nhỏ).
- `transit_time_hours` ↔ `total_delivery_time_hours`: `Spearman rho = 0.890` (`r = 0.926`, `n = 96,452`) — thời gian vận chuyển chi phối tổng thời gian giao hàng.
- `total_product_weight_g` ↔ `total_product_volume_cm3`: `Spearman rho = 0.780` (`r = 0.824`).
- `primary_seller_distance_km` ↔ `estimated_delivery_window_days` (`rho = 0.617`), `transit_time_hours` (`rho = 0.615`), `total_freight` (`rho = 0.584`) — Olist có nới rộng ngày hẹn cho tuyến xa, nhưng vẫn xảy ra trễ khi chặng vận chuyển vượt quá quỹ dự phòng.
- `delivery_delay_days` ↔ `estimated_delivery_window_days`: `rho = -0.566` (`n = 96,476`) — đơn được hẹn thời gian rộng ít bị vượt quá hạn hơn.

## 2. Phân tích phân tầng & Kiểm tra Nghịch lý Simpson (`stratified_analysis.csv`)
Để kiểm tra xem mối liên hệ `is_late -> low_review_rate` có bị nhiễu bởi khu vực, khoảng cách, quy mô đơn, giá trị đơn, giai đoạn hay ngành hàng hay không, hệ thống đã phân tầng trên `6` chiều (`27` strata) tại [stratified_analysis.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/stratified_analysis.csv):
- **Không xuất hiện Simpson's Paradox (`27/27` strata giữ nguyên dấu dương):**
  - Theo vùng: `SP` (`+45.66 pp`: `54.31%` vs `8.65%`), `RJ/MG` (`+59.25 pp`: `69.45%` vs `10.20%`), `Other States` (`+53.28 pp`: `62.64%` vs `9.36%`).
  - Theo khoảng cách: từ `< 50 km` (`+41.28 pp`) đến `> 1,000 km` (`+55.17 pp`).
  - Theo quy mô đơn: `1 sản phẩm` (`+54.54 pp`: `62.08%` vs `7.55%`), `2–3 sản phẩm` (`+41.98 pp`: `65.70%` vs `23.71%`), `>= 4 sản phẩm` (`+39.55 pp`: `71.74%` vs `32.19%`). Đáng chú ý là ở đơn nhiều sản phẩm, ngay cả khi giao **không trễ**, tỷ lệ review thấp nền đã tăng vọt từ `7.55%` lên `23.71%` và `32.19%`!
  - Theo giai đoạn: ngay cả trong đợt biến động mạnh `2018-Q1` (`+59.27 pp`) hay giai đoạn ổn định `2018-Apr..Aug` (`+41.57 pp`), hướng tác động vẫn hoàn toàn đồng nhất.
