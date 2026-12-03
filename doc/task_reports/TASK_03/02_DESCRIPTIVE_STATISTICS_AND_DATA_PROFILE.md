# 02 — DESCRIPTIVE STATISTICS & DATA PROFILE (TASK 03.4)

## 1. Tổng quan cấu trúc & phạm vi
- **Bảng tổng hợp:** [dataset_overview.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/dataset_overview.csv), [descriptive_statistics.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/descriptive_statistics.csv), [categorical_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/categorical_summary.csv), [missing_analysis.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/missing_analysis.csv), [distribution_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/distribution_summary.csv).
- **Tổng số cột được kiểm tra missing:** Đầy đủ `126/126` cột của `clean_orders.parquet`.
- **Tổng số biến định lượng hợp lệ được thống kê:** `48` biến (đã loại bỏ hoàn toàn IDs, ZIP codes, cờ nhị phân và tọa độ thô).
- **Thời gian đặt hàng:** từ `2016-09-04` đến `2018-10-17` (`99,092` đơn nằm trong giai đoạn ổn định `2017-01..2018-08`).

## 2. Phân tích biến số chính (Robust Summary)
Do hầu hết các biến thương mại điện tử lệch phải mạnh (`Skewness > 1`), báo cáo trình bày đồng thời Mean/Std và Median/IQR/P95:
- `total_price` (`n = 98,666`): Mean `137.75 BRL` (Std `210.65`), Median `86.90 BRL` (IQR `45.90–149.90`, P95 `399.90`, Max `13,440.00`).
- `total_freight` (`n = 98,666`): Mean `22.82 BRL`, Median `17.17 BRL` (Q1 `13.85`, Q3 `24.04`, P95 `54.96`, Max `1,794.96`).
- `total_payment_value` (`n = 99,440`): Mean `160.99 BRL`, Median `105.29 BRL` (P95 `452.99`, Max `13,664.08`).
- `total_product_weight_g` (`n = 98,650`): Mean `2,390.4 g`, Median `750.0 g` (Q1 `300`, Q3 `2,068.75`, P95 `10,600 g`).
- `primary_seller_distance_km` (`n = 98,176`): Mean `601.32 km`, Median `433.78 km` (P95 `2,098.36 km`, Max `3,579.27 km`).
- `processing_time_hours` (`n = 97,492`): Median `53.01h` (Q1 `27.17h`, Q3 `97.79h`, P95 `213.35h`).
- `transit_time_hours` (`n = 96,452`): Median `170.41h` (~`7.1` ngày; Q1 `98.44h`, Q3 `288.73h`, P95 `581.06h`).
- `total_delivery_time_hours` (`n = 96,476`): Median `245.23h` (~`10.2` ngày; P95 `702.62h`).
- `estimated_delivery_window_days` (`n = 99,441`): Median `24.0` ngày (Q1 `19.0`, Q3 `29.0`, P95 `39.0`).

## 3. Phân tích biến phân loại & dữ liệu thiếu
- Trạng thái đơn: `delivered` chiếm `97.02%` (`96,478`), `shipped` `1.11%` (`1,107`), `canceled` `0.63%` (`625`), `unavailable` `0.61%` (`609`).
- Địa lý: khách hàng tập trung mạnh tại `SP` (`41,746` đơn, `41.98%`), tiếp theo là `RJ` (`12,852`), `MG` (`11,635`), `RS` (`5,466`).
- Thanh toán chính: `credit_card` (`74,975` đơn), `boleto` (`19,784`), `voucher` (`3,151`), `debit_card` (`1,527`).
- Dữ liệu thiếu tự nhiên đúng nghiệp vụ: `missing_review = 768` (`0.77%`), `missing_distance = 1,265` (`1.27%`), `missing_items = 775` (`0.78%`), `missing_delivered_date = 2,965` (chủ yếu ở đơn chưa giao/hủy).
- Xem biểu đồ minh họa: [numeric_distributions.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/eda/distributions/numeric_distributions.png) và [categorical_overview.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/eda/distributions/categorical_overview.png).
