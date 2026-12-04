# 15_EXPLAINABILITY_STABILITY_REPORT — ĐỘ ỔN ĐỊNH EXPLAINABILITY (VAL/TEST, THÁNG, PHÂN KHÚC & SEED)

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

## Validation vs Test Top 15

| Raw_Feature_Name | Feature_Group | Val_Mean_Abs_SHAP | Val_Signed_SHAP | Val_Rank | Test_Mean_Abs_SHAP | Test_Signed_SHAP | Test_Rank | Delta_Mean_Abs_SHAP_Test_Minus_Val | Rank_Shift_Val_Minus_Test | Spearman_Rank_Agreement_Val_vs_Test | Top10_Overlap_Count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| purchase_month_cos | Time Features (T0 & T1) | 0.008378 | -0.008378 | 1 | 0.007802 | -0.007802 | 1 | -0.000576 | 0 | 0.994569 | 10 |
| n_items | Order Basket Complexity | 0.007165 | 0.000510 | 2 | 0.006616 | -0.000096 | 2 | -0.000549 | 0 | 0.994569 | 10 |
| total_freight | Price & Freight Features | 0.005920 | 0.000661 | 3 | 0.006508 | 0.001632 | 3 | 0.000587 | 0 | 0.994569 | 10 |
| customer_state_clean | Geography & Haversine Distance | 0.004685 | -0.000203 | 4 | 0.004232 | -0.000525 | 5 | -0.000453 | -1 | 0.994569 | 10 |
| route_pair | Geography & Haversine Distance | 0.003984 | -0.000500 | 5 | 0.003608 | -0.000974 | 8 | -0.000375 | -3 | 0.994569 | 10 |
| distance_x_freight | Geography & Haversine Distance | 0.003980 | -0.000318 | 6 | 0.004125 | 0.000010 | 6 | 0.000144 | 0 | 0.994569 | 10 |
| purchase_month | Time Features (T0 & T1) | 0.003197 | -0.003197 | 7 | 0.004576 | -0.004576 | 4 | 0.001380 | 3 | 0.994569 | 10 |
| total_payment_value | Payment Features (T1) | 0.003047 | -0.000097 | 8 | 0.003038 | -0.000399 | 9 | -0.000009 | -1 | 0.994569 | 10 |
| max_seller_customer_distance_km | Geography & Haversine Distance | 0.003026 | -0.000833 | 9 | 0.002985 | -0.000830 | 10 | -0.000041 | -1 | 0.994569 | 10 |
| purchase_month_sin | Time Features (T0 & T1) | 0.002924 | 0.001447 | 10 | 0.003659 | -0.003652 | 7 | 0.000734 | 3 | 0.994569 | 10 |
| primary_seller_state | Geography & Haversine Distance | 0.002630 | 0.000403 | 11 | 0.002923 | -0.000088 | 11 | 0.000293 | 0 | 0.994569 | 10 |
| total_price | Price & Freight Features | 0.002341 | -0.000713 | 12 | 0.002346 | -0.000952 | 12 | 0.000006 | 0 | 0.994569 | 10 |
| n_distinct_products | Order Basket Complexity | 0.001927 | -0.000295 | 13 | 0.002338 | 0.000136 | 13 | 0.000411 | 0 | 0.994569 | 10 |
| is_multi_seller | Order Basket Complexity | 0.001767 | 0.000225 | 14 | 0.001761 | 0.000217 | 16 | -0.000006 | -2 | 0.994569 | 10 |
| primary_category_english | Product Physical & Category | 0.001709 | -0.000198 | 15 | 0.001772 | -0.000234 | 15 | 0.000064 | 0 | 0.994569 | 10 |

## Sampling Sensitivity (`seed=42` vs `seed=123`)

| Comparison | Spearman_Rank_Rho | Top10_Overlap | Top20_Overlap | Max_Abs_Importance_Diff | Epistemic_Status |
| --- | --- | --- | --- | --- | --- |
| Nominal_Test_Seed42_1000 vs Nominal_Test_Seed123_500 | 0.997995 | 9 | 20 | 0.000885 | POST_HOC_EXPLORATORY |

## Biến động tháng Test (Top 5/tháng, gồm 2018-07)

| Month_T1 | Sample_Size | Mean_Prob_Class1 | Raw_Feature_Name | Mean_Abs_SHAP | Mean_Signed_SHAP | Month_Rank | Epistemic_Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2018-06 | 165 | 0.125320 | purchase_month_cos | 0.007985 | -0.007985 | 1 | POST_HOC_EXPLORATORY (SHAP difference != proven concept drift) |
| 2018-06 | 165 | 0.125320 | total_freight | 0.007188 | 0.002494 | 2 | POST_HOC_EXPLORATORY (SHAP difference != proven concept drift) |
| 2018-06 | 165 | 0.125320 | n_items | 0.006653 | -0.000284 | 3 | POST_HOC_EXPLORATORY (SHAP difference != proven concept drift) |
| 2018-06 | 165 | 0.125320 | distance_x_freight | 0.004272 | 0.000417 | 4 | POST_HOC_EXPLORATORY (SHAP difference != proven concept drift) |
| 2018-06 | 165 | 0.125320 | customer_state_clean | 0.004204 | -0.000682 | 5 | POST_HOC_EXPLORATORY (SHAP difference != proven concept drift) |
| 2018-07 | 384 | 0.126502 | purchase_month_cos | 0.008489 | -0.008489 | 1 | POST_HOC_EXPLORATORY (SHAP difference != proven concept drift) |
| 2018-07 | 384 | 0.126502 | total_freight | 0.006698 | 0.001900 | 2 | POST_HOC_EXPLORATORY (SHAP difference != proven concept drift) |
| 2018-07 | 384 | 0.126502 | n_items | 0.006605 | -0.000350 | 3 | POST_HOC_EXPLORATORY (SHAP difference != proven concept drift) |
| 2018-07 | 384 | 0.126502 | purchase_month | 0.004604 | -0.004604 | 4 | POST_HOC_EXPLORATORY (SHAP difference != proven concept drift) |
| 2018-07 | 384 | 0.126502 | customer_state_clean | 0.004561 | -0.000210 | 5 | POST_HOC_EXPLORATORY (SHAP difference != proven concept drift) |
| 2018-08 | 451 | 0.122794 | purchase_month_cos | 0.007151 | -0.007151 | 1 | POST_HOC_EXPLORATORY (SHAP difference != proven concept drift) |
| 2018-08 | 451 | 0.122794 | n_items | 0.006611 | 0.000190 | 2 | POST_HOC_EXPLORATORY (SHAP difference != proven concept drift) |
| 2018-08 | 451 | 0.122794 | total_freight | 0.006097 | 0.001089 | 3 | POST_HOC_EXPLORATORY (SHAP difference != proven concept drift) |
| 2018-08 | 451 | 0.122794 | purchase_month_sin | 0.006078 | -0.006078 | 4 | POST_HOC_EXPLORATORY (SHAP difference != proven concept drift) |
| 2018-08 | 451 | 0.122794 | purchase_month | 0.004940 | -0.004940 | 5 | POST_HOC_EXPLORATORY (SHAP difference != proven concept drift) |

## Segment Stability (mẫu 15 dòng)

| Segment_Dimension | Segment_Label | Sample_Size | Mean_Score | Raw_Feature_Name | Mean_Abs_SHAP | Mean_Signed_SHAP | Segment_Rank | Epistemic_Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Segment_Seller | Multi-Seller | 17 | 0.360432 | is_multi_seller | 0.058198 | 0.058198 | 1 | POST_HOC_EXPLORATORY |
| Segment_Seller | Multi-Seller | 17 | 0.360432 | n_distinct_sellers | 0.052379 | 0.052379 | 2 | POST_HOC_EXPLORATORY |
| Segment_Seller | Multi-Seller | 17 | 0.360432 | n_items | 0.034601 | 0.034601 | 3 | POST_HOC_EXPLORATORY |
| Segment_Seller | Multi-Seller | 17 | 0.360432 | n_distinct_products | 0.032243 | 0.032243 | 4 | POST_HOC_EXPLORATORY |
| Segment_Seller | Multi-Seller | 17 | 0.360432 | total_freight | 0.017297 | 0.017162 | 5 | POST_HOC_EXPLORATORY |
| Segment_Seller | Multi-Seller | 17 | 0.360432 | purchase_month_cos | 0.014172 | -0.014172 | 6 | POST_HOC_EXPLORATORY |
| Segment_Seller | Multi-Seller | 17 | 0.360432 | is_multi_category | 0.012465 | 0.012443 | 7 | POST_HOC_EXPLORATORY |
| Segment_Seller | Multi-Seller | 17 | 0.360432 | n_distinct_categories | 0.012000 | 0.011878 | 8 | POST_HOC_EXPLORATORY |
| Segment_Seller | Multi-Seller | 17 | 0.360432 | total_payment_value | 0.006622 | 0.005232 | 9 | POST_HOC_EXPLORATORY |
| Segment_Seller | Multi-Seller | 17 | 0.360432 | distance_x_freight | 0.006480 | 0.003275 | 10 | POST_HOC_EXPLORATORY |
| Segment_Seller | Multi-Seller | 17 | 0.360432 | purchase_month | 0.004452 | -0.004452 | 11 | POST_HOC_EXPLORATORY |
| Segment_Seller | Multi-Seller | 17 | 0.360432 | total_price | 0.004301 | 0.003449 | 12 | POST_HOC_EXPLORATORY |
| Segment_Seller | Multi-Seller | 17 | 0.360432 | max_seller_customer_distance_km | 0.003473 | 0.001025 | 13 | POST_HOC_EXPLORATORY |
| Segment_Seller | Multi-Seller | 17 | 0.360432 | purchase_month_sin | 0.003360 | -0.003360 | 14 | POST_HOC_EXPLORATORY |
| Segment_Seller | Multi-Seller | 17 | 0.360432 | customer_state_clean | 0.003030 | -0.001604 | 15 | POST_HOC_EXPLORATORY |
