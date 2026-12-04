# 11_IMPORTANCE_METHOD_COMPARISON_REPORT — ĐỐI CHIẾU 3 PHƯƠNG PHÁP IMPORTANCE

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

## Rank Agreement (Spearman ρ, Kendall τ, Top-K Overlap & Jaccard)

| Population | Method_Pair | Spearman_Rank_Rho | Kendall_Tau | Tie_Handling | Top5_Overlap | Top5_Jaccard | Top10_Overlap | Top10_Jaccard | Top20_Overlap | Top20_Jaccard |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Effective_Validation | SHAP_vs_Permutation_AP | 0.316440 | 0.205634 | average_rank (scipy default) | 4 | 0.666667 | 5 | 0.333333 | 10 | 0.333333 |
| Effective_Validation | SHAP_vs_RF_Native_MDI | 0.926050 | 0.813146 | average_rank (scipy default) | 4 | 0.666667 | 6 | 0.428571 | 16 | 0.666667 |
| Effective_Validation | Permutation_AP_vs_RF_Native_MDI | 0.338751 | 0.229108 | average_rank (scipy default) | 5 | 1.000000 | 8 | 0.666667 | 13 | 0.481481 |
| Nominal_Test | SHAP_vs_Permutation_AP | 0.350282 | 0.307042 | average_rank (scipy default) | 1 | 0.111111 | 2 | 0.111111 | 12 | 0.428571 |
| Nominal_Test | SHAP_vs_RF_Native_MDI | 0.927345 | 0.811268 | average_rank (scipy default) | 3 | 0.428571 | 6 | 0.428571 | 16 | 0.666667 |
| Nominal_Test | Permutation_AP_vs_RF_Native_MDI | 0.392396 | 0.336150 | average_rank (scipy default) | 1 | 0.111111 | 6 | 0.428571 | 11 | 0.379310 |

## Top 20 Bảng đối chiếu chung (Validation)

| Raw_Feature_Name | Vietnamese_Label | Feature_Group_ID | Feature_Group | Net_Raw_Mean_Abs_SHAP | Gross_Component_Mean_Abs_SHAP | Mean_Signed_SHAP | Rank_SHAP | Permutation_Mean_Delta_AP | Permutation_Std_Delta_AP | Rank_Permutation | RF_Native_MDI_Importance | Rank_Native | Population | Epistemic_Status | Mean_Rank_3Methods |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| purchase_month_cos | Chu kỳ tháng (cos) | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 0.008378 | 0.008378 | -0.008378 | 1 | 0.000064 | 0.000164 | 24 | 0.024419 | 9 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 11.333333 |
| n_items | Tổng số mặt hàng | GRP_COMPLEXITY | Order Basket Complexity | 0.007165 | 0.007165 | 0.000510 | 2 | 0.011001 | 0.001479 | 1 | 0.053643 | 1 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 1.333333 |
| total_freight | Tổng phí vận chuyển | GRP_VALUE_FREIGHT | Price & Freight Features | 0.005920 | 0.005920 | 0.000661 | 3 | 0.002781 | 0.003000 | 2 | 0.046865 | 2 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 2.333333 |
| customer_state_clean | Bang khách hàng | GRP_GEO_ROUTE | Geography & Haversine Distance | 0.004685 | 0.006705 | -0.000203 | 4 | 0.002774 | 0.000939 | 3 | 0.034520 | 4 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 3.666667 |
| route_pair | Tuyến vận chuyển theo bang | GRP_GEO_ROUTE | Geography & Haversine Distance | 0.003984 | 0.005694 | -0.000500 | 5 | 0.002333 | 0.000787 | 4 | 0.036991 | 3 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 4.000000 |
| distance_x_freight | Tương tác Khoảng cách × Phí ship | GRP_GEO_ROUTE | Geography & Haversine Distance | 0.003980 | 0.003980 | -0.000318 | 6 | 0.001790 | 0.001895 | 5 | 0.029678 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 5.333333 |
| purchase_month | Tháng đặt hàng | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 0.003197 | 0.003197 | -0.003197 | 7 | 0.000018 | 0.000234 | 30 | 0.022756 | 17 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 18.000000 |
| total_payment_value | Tổng giá trị thanh toán | GRP_PAYMENT_T1 | Payment Features (T1) | 0.003047 | 0.003047 | -0.000097 | 8 | 0.000259 | 0.001409 | 18 | 0.023923 | 12 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 12.666667 |
| max_seller_customer_distance_km | Khoảng cách tối đa | GRP_GEO_ROUTE | Geography & Haversine Distance | 0.003026 | 0.003026 | -0.000833 | 9 | 0.000026 | 0.001338 | 27 | 0.023264 | 15 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 17.000000 |
| purchase_month_sin | Chu kỳ tháng (sin) | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 0.002924 | 0.002924 | 0.001447 | 10 | -0.000283 | 0.000758 | 56 | 0.022669 | 18 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 28.000000 |
| primary_seller_state | Bang người bán chính | GRP_GEO_ROUTE | Geography & Haversine Distance | 0.002630 | 0.002941 | 0.000403 | 11 | 0.001551 | 0.000649 | 6 | 0.012295 | 38 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 18.333333 |
| total_price | Tổng tiền hàng | GRP_VALUE_FREIGHT | Price & Freight Features | 0.002341 | 0.002341 | -0.000713 | 12 | -0.000961 | 0.000856 | 66 | 0.019716 | 26 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 34.666667 |
| n_distinct_products | Số sản phẩm khác nhau | GRP_COMPLEXITY | Order Basket Complexity | 0.001927 | 0.001927 | -0.000295 | 13 | 0.000874 | 0.000244 | 10 | 0.024374 | 10 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 11.000000 |
| is_multi_seller | Cờ đơn đa người bán | GRP_COMPLEXITY | Order Basket Complexity | 0.001767 | 0.001767 | 0.000225 | 14 | 0.001154 | 0.002472 | 7 | 0.027450 | 6 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 9.000000 |
| primary_category_english | Danh mục sản phẩm chính | GRP_PRODUCT_PHYS | Product Physical & Category | 0.001709 | 0.003165 | -0.000198 | 15 | -0.000141 | 0.000431 | 50 | 0.020953 | 21 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 28.666667 |
| n_distinct_sellers | Số người bán khác nhau | GRP_COMPLEXITY | Order Basket Complexity | 0.001651 | 0.001651 | 0.000216 | 16 | 0.000031 | 0.000516 | 25 | 0.025437 | 8 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 16.333333 |
| total_product_volume_cm3 | Tổng thể tích sản phẩm | GRP_PRODUCT_PHYS | Product Physical & Category | 0.001591 | 0.001591 | -0.000181 | 17 | -0.000329 | 0.000309 | 58 | 0.023858 | 13 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 29.333333 |
| is_interstate_route | Cờ tuyến liên bang | GRP_GEO_ROUTE | Geography & Haversine Distance | 0.001591 | 0.001591 | -0.000393 | 18 | 0.000168 | 0.000389 | 21 | 0.004133 | 51 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 30.000000 |
| remaining_promised_delivery_time_at_t1_days | Thời hạn cam kết còn lại tại T1 | GRP_PROMISED_SLA | Promised Delivery Window | 0.001531 | 0.001531 | 0.001033 | 19 | 0.000990 | 0.000463 | 9 | 0.025588 | 7 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 11.666667 |
| mean_seller_customer_distance_km | Khoảng cách trung bình | GRP_GEO_ROUTE | Geography & Haversine Distance | 0.001407 | 0.001407 | -0.000563 | 20 | -0.000295 | 0.000732 | 57 | 0.023587 | 14 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 30.333333 |

## Cụm đặc trưng tương quan & chia sẻ tín hiệu

| Redundancy_Cluster | Features | N_Features | Sum_SHAP_Net_Val | Top_Feature_By_SHAP | Sum_Permutation_AP_Val | Top_Feature_By_PermAP | Sum_RF_Native_MDI | Interpretation_Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Value_vs_Payment | total_price, mean_item_price, primary_item_price, value_per_item, total_payment_value | 5 | 0.007792 | total_payment_value | -0.000748 | total_payment_value | 0.098550 | Correlated features can share attribution in SHAP/MDI while single-feature permutation shows smaller drop due to remaining collinear proxies. |
| Freight_Derived | total_freight, freight_ratio, freight_per_item, freight_per_kg, distance_x_freight | 5 | 0.012744 | total_freight | 0.005867 | total_freight | 0.136304 | Correlated features can share attribution in SHAP/MDI while single-feature permutation shows smaller drop due to remaining collinear proxies. |
| Distance_Aggregates | primary_seller_distance_km, mean_seller_customer_distance_km, min_seller_customer_distance_km, max_seller_customer_distance_km | 4 | 0.006814 | max_seller_customer_distance_km | 0.001247 | min_seller_customer_distance_km | 0.092337 | Correlated features can share attribution in SHAP/MDI while single-feature permutation shows smaller drop due to remaining collinear proxies. |
| Cyclical_Time_Month | purchase_month, purchase_month_sin, purchase_month_cos | 3 | 0.014499 | purchase_month_cos | -0.000201 | purchase_month_cos | 0.069843 | Correlated features can share attribution in SHAP/MDI while single-feature permutation shows smaller drop due to remaining collinear proxies. |
| Order_Complexity | n_items, n_distinct_products, n_distinct_sellers, n_distinct_categories, is_multi_seller, is_multi_category | 6 | 0.013361 | n_items | 0.013789 | n_items | 0.143773 | Correlated features can share attribution in SHAP/MDI while single-feature permutation shows smaller drop due to remaining collinear proxies. |
| Product_Weight_Volume | total_product_weight_g, max_product_weight_g, weight_per_item, total_product_volume_cm3, max_product_volume_cm3, volume_per_item | 6 | 0.006186 | total_product_volume_cm3 | -0.000936 | max_product_weight_g | 0.121200 | Correlated features can share attribution in SHAP/MDI while single-feature permutation shows smaller drop due to remaining collinear proxies. |
