# 10 — HISTORICAL SELLER FEATURES REPORT (TASK 04.10)

Xem kết quả lưu tại [seller_historical_features.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/seller_historical_features.parquet), [seller_history_coverage.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/seller_history_coverage.csv) và [seller_cold_start_analysis.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/seller_cold_start_analysis.csv).

## 1. Danh sách `16` đặc trưng lịch sử Seller
- **Khối lượng hoạt động (`ORDER_APPROVED < T1`):** `seller_hist_approved_order_count`, `seller_hist_order_count_30d`, `seller_hist_order_count_90d`.
- **Hiệu suất giao hàng (`DELIVERY_OUTCOME < T1`):** `seller_hist_completed_delivery_count`, `seller_hist_late_order_count`, `seller_hist_late_rate`, `seller_hist_mean_delay_days`, `seller_hist_mean_delivery_hours`.
- **Độ tin cậy & Cold-start:** `seller_has_history`, `seller_cold_start_flag`, `seller_low_history_sample_flag` (`< 5` đơn hoàn thành).
- **Tổng hợp đa người bán qua `order_seller_bridge` (không đếm trùng item):** `sellers_hist_mean_late_rate`, `sellers_hist_max_late_rate`, `sellers_hist_min_late_rate`, `sellers_with_history_ratio`, `sellers_cold_start_count`.

## 2. Độ phủ & Xử lý Cold-Start
- Có lịch sử giao hàng hoàn thành trước `T1`: `89,464 / 94,472` (**`94.70%`**).
- **`Seller Cold-Start` (`0` đơn hoàn thành trước `T1`):** `5,008` đơn (**`5.30%`**). Mọi đơn cold-start đều **giữ nguyên trong Feature Set B** với `count = 0`, `seller_hist_late_rate = NaN` (tuyệt đối không gán `0%` hay trung bình toàn cục), và cờ `seller_cold_start_flag = 1`.
- Nhóm lịch sử mỏng (`< 5` đơn hoàn thành): `14,026` đơn (`14.85%`).
- **Lưu ý nguồn:** Không quy trách nhiệm trễ toàn đơn cho riêng 1 seller trong đơn đa seller; dữ liệu không ghi nhận thời điểm seller thực sự tham gia sàn trước tháng 09/2016.
