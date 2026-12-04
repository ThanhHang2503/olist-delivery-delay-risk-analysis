# 05_TRANSFORMED_RAW_AND_GROUP_FEATURE_MAPPING — ÁNH XẠ 563 TRANSFORMED -> 66 RAW -> 8 FEATURE GROUPS

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

## Verification Mapping

| Check | Expected | Observed | Status |
| --- | --- | --- | --- |
| Transformed_Count_Exact_563 | 563 | 563 | PASS |
| Raw_Features_Exact_66 | 66 | 66 | PASS |
| Feature_Groups_Exact_8 | 8 | 8 | PASS |
| Unique_Transformed_Indices | 563 | 563 | PASS |
| Sum_Transformed_Counts_Equals_563 | 563 | 563 | PASS |

## Tổng quan 66 Raw Features (30 dòng đầu)

| Input_Feature_Order | Raw_Feature_Name | Feature_Group_ID | Feature_Group | Transformed_Column_Count | Semantic_Type | Availability_Status | Missing_Strategy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | purchase_month | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 1 | Count_Discrete | AVAILABLE_AT_T1 | Median (Train-only) |
| 1 | purchase_day_of_week | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 1 | Count_Discrete | AVAILABLE_AT_T1 | Median (Train-only) |
| 2 | purchase_hour | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 1 | Count_Discrete | AVAILABLE_AT_T1 | Median (Train-only) |
| 3 | is_purchase_weekend | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 1 | Binary_Flag | AVAILABLE_AT_T1 | Median (Train-only fallback) |
| 4 | approved_hour | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 1 | Count_Discrete | AVAILABLE_AT_T1 | Median (Train-only) |
| 5 | approved_day_of_week | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 1 | Count_Discrete | AVAILABLE_AT_T1 | Median (Train-only) |
| 6 | approval_time_hours | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 1 | Continuous | AVAILABLE_AT_T1 | Median (Train-only) |
| 7 | purchase_month_sin | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 1 | Cyclical_SinCos | AVAILABLE_AT_T1 | Median (Train-only) |
| 8 | purchase_month_cos | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 1 | Cyclical_SinCos | AVAILABLE_AT_T1 | Median (Train-only) |
| 9 | purchase_dow_sin | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 1 | Cyclical_SinCos | AVAILABLE_AT_T1 | Median (Train-only) |
| 10 | purchase_dow_cos | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 1 | Cyclical_SinCos | AVAILABLE_AT_T1 | Median (Train-only) |
| 11 | purchase_hour_sin | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 1 | Cyclical_SinCos | AVAILABLE_AT_T1 | Median (Train-only) |
| 12 | purchase_hour_cos | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 1 | Cyclical_SinCos | AVAILABLE_AT_T1 | Median (Train-only) |
| 13 | estimated_delivery_window_days | GRP_PROMISED_SLA | Promised Delivery Window | 1 | Continuous | AVAILABLE_AT_T1 | Median (Train-only) |
| 14 | remaining_promised_delivery_time_at_t1_days | GRP_PROMISED_SLA | Promised Delivery Window | 1 | Continuous | AVAILABLE_AT_T1 | Median (Train-only) |
| 15 | estimated_delivery_day_of_week | GRP_PROMISED_SLA | Promised Delivery Window | 1 | Count_Discrete | AVAILABLE_AT_T1 | Median (Train-only) |
| 16 | n_items | GRP_COMPLEXITY | Order Basket Complexity | 1 | Count_Discrete | SNAPSHOT_AT_T1 | Median (Train-only) |
| 17 | n_distinct_products | GRP_COMPLEXITY | Order Basket Complexity | 1 | Count_Discrete | SNAPSHOT_AT_T1 | Median (Train-only) |
| 18 | n_distinct_sellers | GRP_COMPLEXITY | Order Basket Complexity | 1 | Count_Discrete | SNAPSHOT_AT_T1 | Median (Train-only) |
| 19 | n_distinct_categories | GRP_COMPLEXITY | Order Basket Complexity | 1 | Count_Discrete | SNAPSHOT_AT_T1 | Median (Train-only) |
| 20 | is_multi_seller | GRP_COMPLEXITY | Order Basket Complexity | 1 | Binary_Flag | SNAPSHOT_AT_T1 | Median (Train-only fallback) |
| 21 | is_multi_category | GRP_COMPLEXITY | Order Basket Complexity | 1 | Binary_Flag | SNAPSHOT_AT_T1 | Median (Train-only fallback) |
| 22 | total_price | GRP_VALUE_FREIGHT | Price & Freight Features | 1 | Continuous | SNAPSHOT_AT_T1 | Median (Train-only) |
| 23 | total_freight | GRP_VALUE_FREIGHT | Price & Freight Features | 1 | Continuous | SNAPSHOT_AT_T1 | Median (Train-only) |
| 24 | mean_item_price | GRP_VALUE_FREIGHT | Price & Freight Features | 1 | Continuous | SNAPSHOT_AT_T1 | Median (Train-only) |
| 25 | min_item_price | GRP_VALUE_FREIGHT | Price & Freight Features | 1 | Continuous | SNAPSHOT_AT_T1 | Median (Train-only) |
| 26 | max_item_price | GRP_VALUE_FREIGHT | Price & Freight Features | 1 | Continuous | SNAPSHOT_AT_T1 | Median (Train-only) |
| 27 | primary_item_price | GRP_VALUE_FREIGHT | Price & Freight Features | 1 | Continuous | SNAPSHOT_AT_T1 | Median (Train-only) |
| 28 | freight_ratio | GRP_VALUE_FREIGHT | Price & Freight Features | 1 | Ratio_Or_Rate | SNAPSHOT_AT_T1 | Median_With_ColdStart_Or_Missing_Flag |
| 29 | freight_per_item | GRP_VALUE_FREIGHT | Price & Freight Features | 1 | Continuous | SNAPSHOT_AT_T1 | Median (Train-only) |
