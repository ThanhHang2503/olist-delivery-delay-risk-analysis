# 09_RANDOM_FOREST_NATIVE_IMPORTANCE_REPORT — RANDOM FOREST NATIVE IMPURITY IMPORTANCE (MDI)

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

- Lưu ý giới hạn: MDI thiên lệch biến liên tục/nhiều giá trị, không phản ánh chiều tăng/giảm score và không được dùng đơn lẻ.

## Top 20 Raw Native Importance

| Raw_Feature_Name | Feature_Group_ID | Feature_Group | RF_Native_MDI_Importance | Transformed_Column_Count | Vietnamese_Label | Rank_Native_Raw | Epistemic_Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| n_items | GRP_COMPLEXITY | Order Basket Complexity | 0.053643 | 1 | Tổng số mặt hàng | 1 | POST_HOC_EXPLORATORY |
| total_freight | GRP_VALUE_FREIGHT | Price & Freight Features | 0.046865 | 1 | Tổng phí vận chuyển | 2 | POST_HOC_EXPLORATORY |
| route_pair | GRP_GEO_ROUTE | Geography & Haversine Distance | 0.036991 | 375 | Tuyến vận chuyển theo bang | 3 | POST_HOC_EXPLORATORY |
| customer_state_clean | GRP_GEO_ROUTE | Geography & Haversine Distance | 0.034520 | 27 | Bang khách hàng | 4 | POST_HOC_EXPLORATORY |
| distance_x_freight | GRP_GEO_ROUTE | Geography & Haversine Distance | 0.029678 | 1 | Tương tác Khoảng cách × Phí ship | 5 | POST_HOC_EXPLORATORY |
| is_multi_seller | GRP_COMPLEXITY | Order Basket Complexity | 0.027450 | 1 | Cờ đơn đa người bán | 6 | POST_HOC_EXPLORATORY |
| remaining_promised_delivery_time_at_t1_days | GRP_PROMISED_SLA | Promised Delivery Window | 0.025588 | 1 | Thời hạn cam kết còn lại tại T1 | 7 | POST_HOC_EXPLORATORY |
| n_distinct_sellers | GRP_COMPLEXITY | Order Basket Complexity | 0.025437 | 1 | Số người bán khác nhau | 8 | POST_HOC_EXPLORATORY |
| purchase_month_cos | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 0.024419 | 1 | Chu kỳ tháng (cos) | 9 | POST_HOC_EXPLORATORY |
| n_distinct_products | GRP_COMPLEXITY | Order Basket Complexity | 0.024374 | 1 | Số sản phẩm khác nhau | 10 | POST_HOC_EXPLORATORY |
| promised_days_per_100km | GRP_INTERACTIONS | Domain Interactions | 0.024017 | 1 | Số ngày hứa giao trên 100 km | 11 | POST_HOC_EXPLORATORY |
| total_payment_value | GRP_PAYMENT_T1 | Payment Features (T1) | 0.023923 | 1 | Tổng giá trị thanh toán | 12 | POST_HOC_EXPLORATORY |
| total_product_volume_cm3 | GRP_PRODUCT_PHYS | Product Physical & Category | 0.023858 | 1 | Tổng thể tích sản phẩm | 13 | POST_HOC_EXPLORATORY |
| mean_seller_customer_distance_km | GRP_GEO_ROUTE | Geography & Haversine Distance | 0.023587 | 1 | Khoảng cách trung bình | 14 | POST_HOC_EXPLORATORY |
| max_seller_customer_distance_km | GRP_GEO_ROUTE | Geography & Haversine Distance | 0.023264 | 1 | Khoảng cách tối đa | 15 | POST_HOC_EXPLORATORY |
| primary_seller_distance_km | GRP_GEO_ROUTE | Geography & Haversine Distance | 0.022868 | 1 | Khoảng cách người bán chính | 16 | POST_HOC_EXPLORATORY |
| purchase_month | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 0.022756 | 1 | Tháng đặt hàng | 17 | POST_HOC_EXPLORATORY |
| purchase_month_sin | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 0.022669 | 1 | Chu kỳ tháng (sin) | 18 | POST_HOC_EXPLORATORY |
| min_seller_customer_distance_km | GRP_GEO_ROUTE | Geography & Haversine Distance | 0.022618 | 1 | Khoảng cách tối thiểu | 19 | POST_HOC_EXPLORATORY |
| freight_per_item | GRP_VALUE_FREIGHT | Price & Freight Features | 0.021674 | 1 | Phí ship trên mỗi item | 20 | POST_HOC_EXPLORATORY |

## Group Native Importance

| Feature_Group_ID | Feature_Group | N_Raw_Features | N_Transformed_Features | RF_Native_MDI_Importance | Rank_Native_Group | Epistemic_Status |
| --- | --- | --- | --- | --- | --- | --- |
| GRP_GEO_ROUTE | Geography & Haversine Distance | 12 | 433 | 0.210025 | 1 | POST_HOC_EXPLORATORY |
| GRP_VALUE_FREIGHT | Price & Freight Features | 9 | 9 | 0.200273 | 2 | POST_HOC_EXPLORATORY |
| GRP_PRODUCT_PHYS | Product Physical & Category | 14 | 86 | 0.162951 | 3 | POST_HOC_EXPLORATORY |
| GRP_TIME_T0_T1 | Time Features (T0 & T1) | 13 | 13 | 0.153954 | 4 | POST_HOC_EXPLORATORY |
| GRP_COMPLEXITY | Order Basket Complexity | 6 | 6 | 0.143773 | 5 | POST_HOC_EXPLORATORY |
| GRP_PROMISED_SLA | Promised Delivery Window | 3 | 3 | 0.048356 | 6 | POST_HOC_EXPLORATORY |
| GRP_INTERACTIONS | Domain Interactions | 2 | 2 | 0.043009 | 7 | POST_HOC_EXPLORATORY |
| GRP_PAYMENT_T1 | Payment Features (T1) | 7 | 11 | 0.037659 | 8 | POST_HOC_EXPLORATORY |
