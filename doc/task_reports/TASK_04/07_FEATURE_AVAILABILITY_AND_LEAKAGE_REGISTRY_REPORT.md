# 07 — FEATURE AVAILABILITY & LEAKAGE REGISTRY REPORT (TASK 04.6–04.7 / W20)

Xem đầy đủ kiểm toán `126/126` cột tại [feature_availability_registry_v2.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/feature_availability_registry_v2.csv), [feature_availability_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/feature_availability_summary.csv), [feature_whitelist.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/feature_whitelist.csv) và [feature_blacklist.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/feature_blacklist.csv).

## 1. Tổng hợp phân loại 126 cột
- `ALLOWED_AT_T1`: **`5`** cột (`approval_time_hours`, `estimated_delivery_window_days`, `purchase_month`, `purchase_day_of_week`, `purchase_hour` — cùng `3` cột timestamp nguồn `T0, T1, estimated` dùng suy dẫn và làm metadata).
- `ALLOWED_WITH_CONDITIONS`: **`44`** cột (thuộc tính giỏ hàng, giá, phí ship, sản phẩm, thanh toán, địa lý/khoảng cách — ghi rõ giả định **Olist snapshot** cố định tại `T1` vì dataset không có event log thay đổi từng thuộc tính).
- `EXCLUDED_POST_EVENT`: **`26`** cột (hậu nghiệm bàn giao/giao hàng `processing/transit/total_delivery_hours`, `is_late`, `delivery_delay_days`, `order_status`...).
- `EXCLUDED_TARGET_LEAKAGE`: **`11`** cột (`review_score`, `selected_review_*`, `has_review`, cờ xung đột...).
- `EXCLUDED_IDENTIFIER`: **`7`** cột (`order_id`, `customer_id`, `customer_unique_id`, `primary_seller_id`, `primary_product_id`, `primary_order_item_id`, `selected_review_id`).
- `REQUIRES_VERIFICATION`: **`7`** cột (`min/max_shipping_limit_date`, `shipping_limit_anomaly` do có `116` đơn `< T1`, `payment_vs_order_value_diff`, `order_items_total_amount`, `zero_payment_value_count`, `zero_installment_count`) — **loại khỏi Feature Set A & B**.
- `BUSINESS_ANALYSIS_ONLY` (`21`) & `EXCLUDED_REDUNDANT` (`5`): gồm `purchase_year`, cờ Dashboard `is_stable_analysis_period`, tọa độ thô `lat/lng`, tên thành phố thô/cardinality cao.
