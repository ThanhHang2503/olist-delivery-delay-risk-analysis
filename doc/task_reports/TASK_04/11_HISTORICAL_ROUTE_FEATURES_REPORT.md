# 11 — HISTORICAL ROUTE FEATURES REPORT (TASK 04.11)

Xem kết quả lưu tại [route_historical_features.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/route_historical_features.parquet), [route_history_coverage.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/route_history_coverage.csv) và [route_cold_start_analysis.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/route_cold_start_analysis.csv).

## 1. Định nghĩa tuyến & `11` đặc trưng lịch sử Route
- Tuyến được định nghĩa tại `primary_seller_state -> customer_state_clean` (`408` tuyến quan sát được trong quần thể mô hình; giữ nguyên phân biệt nội bang/liên bang qua `is_interstate_route`).
- **Các đặc trưng Point-in-Time:**
  - Khối lượng (`ORDER_APPROVED < T1`): `route_hist_approved_order_count`, `route_hist_order_count_30d`, `route_hist_order_count_90d`.
  - Hiệu suất giao hàng (`DELIVERY_OUTCOME < T1`): `route_hist_completed_delivery_count`, `route_hist_late_count`, `route_hist_late_rate`, `route_hist_mean_delay_days`, `route_hist_mean_delivery_hours`.
  - Độ tin cậy & Cold-start: `route_has_history`, `route_cold_start_flag`, `route_low_history_sample_flag` (`< 5` đơn hoàn thành).

## 2. Độ phủ & Xử lý tuyến mới (Cold-start)
- Có lịch sử hoàn thành giao trước `T1`: `93,746 / 94,472` (**`99.23%`**).
- **`Route Cold-Start`:** `726` đơn (**`0.77%`**) — giữ nguyên trong Feature Set B với `route_hist_late_rate = NaN` và `route_cold_start_flag = 1`. Nhóm ít mẫu (`< 5` đơn): `2,025` đơn (`2.14%`).
- Nếu TASK 05 cần fallback theo bang/mức ưu tiên prior, chỉ được fit từ tập Train sau khi đã chia dữ liệu.
