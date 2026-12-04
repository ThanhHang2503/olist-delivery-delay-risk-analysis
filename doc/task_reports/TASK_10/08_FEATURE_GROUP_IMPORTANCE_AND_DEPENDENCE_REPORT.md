# 08_FEATURE_GROUP_IMPORTANCE_AND_DEPENDENCE_REPORT — ĐÓNG GÓP 8 NHÓM ĐẶC TRƯNG & PHÂN TÍCH CHIỀU TÁC ĐỘNG

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

## Net Group vs Gross Transformed Group SHAP Importance

| Population | Epistemic_Status | Sample_Size | Feature_Group_ID | Feature_Group | N_Raw_Features | N_Transformed_Features | Net_Group_Mean_Abs_SHAP | Sum_Raw_Net_SHAP | Gross_Transformed_Mean_Abs_SHAP | Relative_Share_Of_Net_Group_Sum | Mean_Signed_Group_SHAP | Positive_Contrib_Rate | Negative_Contrib_Rate | Rank_Net_Group_SHAP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 1000 | GRP_GEO_ROUTE | Geography & Haversine Distance | 12 | 433 | 0.015671 | 0.023690 | 0.027731 | 0.264181 | -0.002211 | 0.362000 | 0.638000 | 1 |
| Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 1000 | GRP_COMPLEXITY | Order Basket Complexity | 6 | 6 | 0.012638 | 0.013361 | 0.013361 | 0.213059 | 0.000683 | 0.107000 | 0.893000 | 2 |
| Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 1000 | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 13 | 13 | 0.010027 | 0.017857 | 0.017857 | 0.169040 | -0.009892 | 0.042000 | 0.958000 | 3 |
| Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 1000 | GRP_VALUE_FREIGHT | Price & Freight Features | 9 | 9 | 0.007823 | 0.014241 | 0.014241 | 0.131879 | 0.002411 | 0.408000 | 0.592000 | 4 |
| Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 1000 | GRP_PRODUCT_PHYS | Product Physical & Category | 14 | 86 | 0.005790 | 0.009128 | 0.010584 | 0.097608 | 0.000012 | 0.349000 | 0.651000 | 5 |
| Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 1000 | GRP_PAYMENT_T1 | Payment Features (T1) | 7 | 11 | 0.003403 | 0.004228 | 0.004296 | 0.057368 | -0.000283 | 0.466000 | 0.534000 | 6 |
| Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 1000 | GRP_PROMISED_SLA | Promised Delivery Window | 3 | 3 | 0.002129 | 0.002599 | 0.002599 | 0.035897 | 0.001415 | 0.653000 | 0.347000 | 7 |
| Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 1000 | GRP_INTERACTIONS | Domain Interactions | 2 | 2 | 0.001837 | 0.002134 | 0.002134 | 0.030968 | 0.000979 | 0.581000 | 0.419000 | 8 |
| Nominal_Test | POST_HOC_EXPLORATORY | 1000 | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 13 | 13 | 0.016045 | 0.019490 | 0.019490 | 0.240819 | -0.016036 | 0.002000 | 0.998000 | 1 |
| Nominal_Test | POST_HOC_EXPLORATORY | 1000 | GRP_GEO_ROUTE | Geography & Haversine Distance | 12 | 433 | 0.015133 | 0.023276 | 0.027311 | 0.227144 | -0.002862 | 0.346000 | 0.654000 | 2 |
| Nominal_Test | POST_HOC_EXPLORATORY | 1000 | GRP_COMPLEXITY | Order Basket Complexity | 6 | 6 | 0.012690 | 0.013347 | 0.013347 | 0.190470 | 0.000627 | 0.096000 | 0.904000 | 3 |
| Nominal_Test | POST_HOC_EXPLORATORY | 1000 | GRP_VALUE_FREIGHT | Price & Freight Features | 9 | 9 | 0.008111 | 0.014867 | 0.014867 | 0.121737 | 0.003485 | 0.462000 | 0.538000 | 4 |
| Nominal_Test | POST_HOC_EXPLORATORY | 1000 | GRP_PRODUCT_PHYS | Product Physical & Category | 14 | 86 | 0.006020 | 0.009437 | 0.010874 | 0.090355 | 0.000006 | 0.355000 | 0.645000 | 5 |
| Nominal_Test | POST_HOC_EXPLORATORY | 1000 | GRP_PAYMENT_T1 | Payment Features (T1) | 7 | 11 | 0.003460 | 0.004291 | 0.004369 | 0.051935 | -0.000552 | 0.445000 | 0.555000 | 6 |
| Nominal_Test | POST_HOC_EXPLORATORY | 1000 | GRP_PROMISED_SLA | Promised Delivery Window | 3 | 3 | 0.002797 | 0.003283 | 0.003283 | 0.041982 | 0.002437 | 0.796000 | 0.204000 | 7 |
| Nominal_Test | POST_HOC_EXPLORATORY | 1000 | GRP_INTERACTIONS | Domain Interactions | 2 | 2 | 0.002369 | 0.002707 | 0.002707 | 0.035558 | 0.001733 | 0.654000 | 0.346000 | 8 |
| Effective_Train_Diag | POST_HOC_EXPLORATORY | 300 | GRP_GEO_ROUTE | Geography & Haversine Distance | 12 | 433 | 0.017101 | 0.026090 | 0.031224 | 0.281934 | -0.002605 | 0.350000 | 0.650000 | 1 |
| Effective_Train_Diag | POST_HOC_EXPLORATORY | 300 | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 13 | 13 | 0.010705 | 0.016042 | 0.016042 | 0.176485 | 0.000124 | 0.536667 | 0.463333 | 2 |
| Effective_Train_Diag | POST_HOC_EXPLORATORY | 300 | GRP_COMPLEXITY | Order Basket Complexity | 6 | 6 | 0.010540 | 0.011384 | 0.011384 | 0.173765 | -0.002042 | 0.096667 | 0.903333 | 3 |
| Effective_Train_Diag | POST_HOC_EXPLORATORY | 300 | GRP_VALUE_FREIGHT | Price & Freight Features | 9 | 9 | 0.008166 | 0.014430 | 0.014430 | 0.134620 | 0.000933 | 0.330000 | 0.670000 | 4 |
| Effective_Train_Diag | POST_HOC_EXPLORATORY | 300 | GRP_PRODUCT_PHYS | Product Physical & Category | 14 | 86 | 0.006450 | 0.009985 | 0.011411 | 0.106343 | -0.000300 | 0.363333 | 0.636667 | 5 |
| Effective_Train_Diag | POST_HOC_EXPLORATORY | 300 | GRP_PAYMENT_T1 | Payment Features (T1) | 7 | 11 | 0.003795 | 0.004702 | 0.004767 | 0.062570 | -0.000857 | 0.420000 | 0.580000 | 6 |
| Effective_Train_Diag | POST_HOC_EXPLORATORY | 300 | GRP_PROMISED_SLA | Promised Delivery Window | 3 | 3 | 0.002134 | 0.002496 | 0.002496 | 0.035187 | 0.001041 | 0.560000 | 0.440000 | 7 |
| Effective_Train_Diag | POST_HOC_EXPLORATORY | 300 | GRP_INTERACTIONS | Domain Interactions | 2 | 2 | 0.001765 | 0.002102 | 0.002102 | 0.029096 | 0.000640 | 0.533333 | 0.466667 | 8 |
| Nominal_Test_AltSeed123 | POST_HOC_EXPLORATORY | 500 | GRP_TIME_T0_T1 | Time Features (T0 & T1) | 13 | 13 | 0.016746 | 0.019990 | 0.019990 | 0.258733 | -0.016723 | 0.004000 | 0.996000 | 1 |
| Nominal_Test_AltSeed123 | POST_HOC_EXPLORATORY | 500 | GRP_GEO_ROUTE | Geography & Haversine Distance | 12 | 433 | 0.015062 | 0.023272 | 0.027276 | 0.232723 | -0.001358 | 0.338000 | 0.662000 | 2 |
| Nominal_Test_AltSeed123 | POST_HOC_EXPLORATORY | 500 | GRP_COMPLEXITY | Order Basket Complexity | 6 | 6 | 0.011555 | 0.011940 | 0.011940 | 0.178531 | -0.001011 | 0.066000 | 0.934000 | 3 |
| Nominal_Test_AltSeed123 | POST_HOC_EXPLORATORY | 500 | GRP_VALUE_FREIGHT | Price & Freight Features | 9 | 9 | 0.006979 | 0.013673 | 0.013673 | 0.107829 | 0.002185 | 0.438000 | 0.562000 | 4 |
| Nominal_Test_AltSeed123 | POST_HOC_EXPLORATORY | 500 | GRP_PRODUCT_PHYS | Product Physical & Category | 14 | 86 | 0.006077 | 0.009308 | 0.010774 | 0.093893 | 0.000046 | 0.364000 | 0.636000 | 5 |
| Nominal_Test_AltSeed123 | POST_HOC_EXPLORATORY | 500 | GRP_PAYMENT_T1 | Payment Features (T1) | 7 | 11 | 0.003100 | 0.003986 | 0.004058 | 0.047891 | -0.000686 | 0.450000 | 0.550000 | 6 |

## Chiều tác động (Spearman Value vs SHAP & Quartiles — Top 20 trên Validation)

| Population | Raw_Feature_Name | Spearman_Value_vs_SHAP | Mean_SHAP_Bottom_Quartile | Mean_SHAP_Top_Quartile | Mean_Signed_SHAP | Mean_Abs_SHAP | NonCausal_Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Effective_Validation | purchase_month_cos | -0.081727 | -0.008418 | -0.008301 | -0.008378 | 0.008378 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | n_items | 0.535390 | -0.003726 | 0.000510 | 0.000510 | 0.007165 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | total_freight | 0.910734 | -0.004750 | 0.012920 | 0.000661 | 0.005920 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | customer_state_clean | NaN | NaN | NaN | -0.000203 | 0.004685 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | route_pair | NaN | NaN | NaN | -0.000500 | 0.003984 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | distance_x_freight | 0.904182 | -0.004392 | 0.006313 | -0.000318 | 0.003980 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | purchase_month | -0.201629 | -0.002649 | -0.003478 | -0.003197 | 0.003197 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | total_payment_value | 0.964613 | -0.004660 | 0.004664 | -0.000097 | 0.003047 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | max_seller_customer_distance_km | 0.769311 | -0.006260 | 0.002251 | -0.000833 | 0.003026 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | purchase_month_sin | 0.733764 | -0.001089 | 0.006392 | 0.001447 | 0.002924 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | primary_seller_state | NaN | NaN | NaN | 0.000403 | 0.002630 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | total_price | 0.943299 | -0.003886 | 0.002798 | -0.000713 | 0.002341 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | n_distinct_products | 0.275623 | -0.001141 | -0.000295 | -0.000295 | 0.001927 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | is_multi_seller | 0.230278 | -0.000785 | 0.000225 | 0.000225 | 0.001767 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | primary_category_english | NaN | NaN | NaN | -0.000198 | 0.001709 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | n_distinct_sellers | 0.230278 | -0.000731 | 0.000216 | 0.000216 | 0.001651 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | total_product_volume_cm3 | 0.361173 | -0.000200 | 0.002118 | -0.000181 | 0.001591 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | is_interstate_route | 0.850584 | -0.002443 | 0.001008 | -0.000393 | 0.001591 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | remaining_promised_delivery_time_at_t1_days | -0.431474 | 0.002095 | 0.000611 | 0.001033 | 0.001531 | Reflects model attribution direction only; NOT causal effect. |
| Effective_Validation | mean_seller_customer_distance_km | 0.455360 | -0.002772 | -0.000041 | -0.000563 | 0.001407 | Reflects model attribution direction only; NOT causal effect. |
