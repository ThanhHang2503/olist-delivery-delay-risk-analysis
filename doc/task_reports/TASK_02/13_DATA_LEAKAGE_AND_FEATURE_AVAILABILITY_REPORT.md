# 13 — BÁO CÁO KIỂM SOÁT DATA LEAKAGE VÀ TÍNH KHẢ DỤNG ĐẶC TRƯNG (TASK 02.16 & W07)

Minh chứng tại [feature_availability_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/feature_availability_registry.csv) và [leakage_risk_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/leakage_risk_registry.csv).

## 1. Phân loại toàn bộ `126` cột của `clean_orders`
- Toàn bộ `126` cột được đăng ký thời điểm khả dụng sớm nhất (`Earliest_Availability`) và mức độ rủi ro rò rỉ (`Leakage_Risk`) cho bài toán dự báo sớm trước giao hàng.
- **Nhóm cấm tuyệt đối ở dự báo sớm (`Early_Prediction_Allowed = False`, `Leakage_Risk = CRITICAL / HIGH`):**
  - Toàn bộ nhóm Review & Target (`AVAILABLE_AFTER_REVIEW`): `review_score`, `selected_review_*`, `has_review`, `review_count`, `has_multi_review`, `has_review_score_conflict`, `has_review_binary_conflict`, `review_time_tie_or_missing_flag`, `has_review_comment`.
  - Toàn bộ nhóm kết quả giao hàng (`AVAILABLE_AFTER_DELIVERY`): `order_status`, `is_delivered`, `is_canceled`, `order_delivered_customer_date`, `delivery_delay_days`, `is_late`, `late_days`, `early_days`, `has_actual_delivery_date`, `has_delivery_date_pair`, `transit_time_hours`, `total_delivery_time_hours`, `eligible_for_delivery_kpi`, `eligible_for_transit_kpi`, `eligible_for_post_delivery_review_analysis`.
  - Nhóm bàn giao vận chuyển (`AVAILABLE_AFTER_HANDOFF`): `order_delivered_carrier_date`, `processing_time_hours`, `eligible_for_processing_kpi`.
- **Nhóm có điều kiện / cần kiểm chứng tại `TASK 04` (`UNKNOWN` / `CONDITIONAL_ON_CUTOFF`):**
  - `order_approved_at`, `approval_time_hours`, các trường `payment_*`, `min/max_shipping_limit_date`, và các biến tổng hợp item/giá trị — chỉ được phép dùng nếu điểm cắt dự báo (cutoff) chốt tại `TASK 04` xảy ra sau khi các thông tin này thực sự phát sinh.
- Không tính các biến thống kê lịch sử seller/customer toàn cục; không fit imputer/scaler/encoder và chưa chia tập Train/Val/Test trong TASK 02.
