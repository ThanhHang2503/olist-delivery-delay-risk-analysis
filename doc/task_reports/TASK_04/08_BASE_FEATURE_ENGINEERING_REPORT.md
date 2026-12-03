# 08 — BASE FEATURE ENGINEERING REPORT (FEATURE SET A, TASK 04.8)

`Feature Set A` ([feature_set_a.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/feature_set_a.parquet)) gồm **`66` đặc trưng** (cộng `order_id` truy vết = `67` cột) cho **`94,472` đơn hợp lệ** qua `compute_base_features()` trong [base_features.py](file:///D:/olist-delivery-delay-risk-analysis/src/feature_engineering/base_features.py). Không có bất kỳ phép fit `Imputer`, `Scaler` hay `Encoder` nào trên dữ liệu.

## Tổng hợp 8 nhóm đặc trưng trong Feature Set A
1. **`GRP_TIME_T0_T1` (`13`):** `purchase_month`, `purchase_day_of_week`, `purchase_hour`, `is_purchase_weekend`, `approved_hour`, `approved_day_of_week`, `approval_time_hours = T1 - T0`, cùng 6 biến lượng giác `sin/cos` thuần toán học.
2. **`GRP_PROMISED_SLA` (`3`):** `estimated_delivery_window_days`, `remaining_promised_delivery_time_at_t1_days = (estimated - T1) / 86400s`, `estimated_delivery_day_of_week`.
3. **`GRP_COMPLEXITY` (`6`):** `n_items`, `n_distinct_products`, `n_distinct_sellers`, `n_distinct_categories`, `is_multi_seller`, `is_multi_category`.
4. **`GRP_VALUE_FREIGHT` (`9`):** `total_price`, `total_freight`, `mean/min/max/primary_item_price`, `freight_ratio` (safe-div `total_price > 0`), `freight_per_item`, `value_per_item`.
5. **`GRP_PAYMENT_T1` (`7`):** `total_payment_value`, `payment_count`, `n_distinct_payment_types`, `max_payment_installments`, `has_voucher`, `is_multi_payment_type`, `primary_payment_type`.
6. **`GRP_PRODUCT_PHYS` (`14`):** `total/max weight_g`, `total/max volume_cm3`, `primary_category_english`, `weight/volume_coverage_rate`, `has_complete_weight/volume`, `missing_weight/volume_flag`, cộng các tương tác vật lý `freight_per_kg`, `weight_per_item`, `volume_per_item`.
7. **`GRP_GEO_ROUTE` (`12`):** `customer_state_clean`, `primary_seller_state`, `route_pair`, `is_interstate_route`, `primary/min/max/mean_seller_customer_distance_km` (Haversine ZIP centroid), `missing_distance_flag`, `customer_has_valid_geo`, `customer_geo_high_dispersion`, `distance_x_weight_kg`.
8. **`GRP_INTERACTIONS` (`2` trực tiếp + tương tác phụ thuộc đã phân nhóm):** `distance_x_freight`, `promised_days_per_100km` (mẫu số khóa tối thiểu `0.1` tránh chia 0 / `Inf`).
