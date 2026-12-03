# 11_CONTROLLED_ABLATION_POINT_ESTIMATE_REPORT — KẾT QUẢ ĐIỂM CONTROLLED ABLATION A/B1/B2/B3

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## Point Estimates `A / B1 / B2 / B3` (Fixed Hyperparameters `RAND_A_19`)

| Ablation_Variant | Model_ID | Base_Features | Seller_History_Features | Route_History_Features | Total_Input_Features | Hyperparameters_Fixed_RAND_A_19 | Pipeline_SHA256 | Locked_Opt_Threshold | Test_N | Test_Positives | Test_AP | Test_ROC_AUC | Test_Brier_Score | Test_Precision_Pos | Test_Recall_Pos | Test_F1_Pos | Alert_Rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | random_forest_a_after_tuning | 66 | 0 | 0 | 66 | True | 8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c | 0.154767 | 14171 | 1358 | 0.171554 | 0.585716 | 0.085264 | 0.178265 | 0.275405 | 0.216435 | 0.148049 |
| B1 | exp02_ablation_rf_b1 | 66 | 16 | 0 | 82 | True | 8ec679f1a602a774f3af64bc4608afd1a202d006b310db367f87a93bbd50defd | 0.183138 | 14171 | 1358 | 0.165841 | 0.590772 | 0.086713 | 0.165071 | 0.266568 | 0.203886 | 0.154753 |
| B2 | exp02_ablation_rf_b2 | 66 | 0 | 11 | 77 | True | b5195885e69385e6ac04cbb0a504873a4ae94f359267135fbfb08fa656ee6923 | 0.194036 | 14171 | 1358 | 0.159567 | 0.570592 | 0.088008 | 0.161149 | 0.243741 | 0.194021 | 0.144944 |
| B3 | random_forest_b_after_tuning | 66 | 16 | 11 | 93 | True | 1699d3245c4ba7281fe07de811d6b60534b9f40d4b6041b12e5e8d150c888d3e | 0.200417 | 14171 | 1358 | 0.159390 | 0.574508 | 0.089438 | 0.150413 | 0.295287 | 0.199304 | 0.188131 |

## Primary & Secondary Contrasts

| Contrast_Role | Contrast_ID | Delta_AP_Point_Estimate | Meets_Practical_Threshold_0005 | Interpretation_Note |
| --- | --- | --- | --- | --- |
| PRIMARY_CONTRAST | B3_minus_A | -0.012163 | False | Total Effect of All 27 Historical Features (Seller + Route) |
| SECONDARY_CONTRAST | B1_minus_A | -0.005712 | False | Incremental Effect of 16 Seller History Features |
| SECONDARY_CONTRAST | B2_minus_A | -0.011987 | False | Incremental Effect of 11 Route History Features |
| SECONDARY_CONTRAST | B3_minus_B1 | -0.006451 | False | Marginal Effect of Adding Route History on top of Seller History |
| SECONDARY_CONTRAST | B3_minus_B2 | -0.000177 | False | Marginal Effect of Adding Seller History on top of Route History |
| DESCRIPTIVE_INTERACTION | B3_minus_B1_minus_B2_plus_A | 0.005535 | True | Descriptive non-linear AP interaction term (NOT causal) |

## Tách bạch Optimized A/B Comparison (Hyperparameters tinh chỉnh riêng)

| Training_Stage | Model_Family | SetA_Test_AP | SetB_Test_AP | Delta_Test_AP_B_Minus_A | Meets_Practical_Threshold_0005 | SetA_Test_ROC_AUC | SetB_Test_ROC_AUC | SetA_Test_Brier | SetB_Test_Brier | SetA_Test_F1_Opt | SetB_Test_F1_Opt | EXP02_Bootstrap_Note | Comparison_Protocol |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BEFORE_TUNING | logistic_regression | 0.161861 | 0.145234 | -0.016627 | False | 0.583086 | 0.581488 | 0.085071 | 0.089863 | 0.191994 | 0.187559 | Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09 | OPTIMIZED_PER_FEATURE_SET_TUNED_SEPARATELY_NOT_FIXED_HP_ABLATION |
| BEFORE_TUNING | decision_tree | 0.098564 | 0.096049 | -0.002514 | False | 0.513667 | 0.501257 | 0.220521 | 0.330464 | 0.174899 | 0.174899 | Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09 | OPTIMIZED_PER_FEATURE_SET_TUNED_SEPARATELY_NOT_FIXED_HP_ABLATION |
| BEFORE_TUNING | random_forest | 0.156169 | 0.153685 | -0.002484 | False | 0.581255 | 0.583134 | 0.089670 | 0.101439 | 0.194329 | 0.195057 | Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09 | OPTIMIZED_PER_FEATURE_SET_TUNED_SEPARATELY_NOT_FIXED_HP_ABLATION |
| BEFORE_TUNING | lightgbm | 0.156036 | 0.144443 | -0.011593 | False | 0.587881 | 0.570385 | 0.086188 | 0.088166 | 0.196852 | 0.192628 | Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09 | OPTIMIZED_PER_FEATURE_SET_TUNED_SEPARATELY_NOT_FIXED_HP_ABLATION |
| AFTER_TUNING | logistic_regression | 0.162265 | 0.149027 | -0.013239 | False | 0.586889 | 0.587776 | 0.084891 | 0.089507 | 0.185908 | 0.181930 | Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09 | OPTIMIZED_PER_FEATURE_SET_TUNED_SEPARATELY_NOT_FIXED_HP_ABLATION |
| AFTER_TUNING | decision_tree | 0.139574 | 0.130767 | -0.008806 | False | 0.562786 | 0.561337 | 0.193958 | 0.244216 | 0.199619 | 0.198178 | Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09 | OPTIMIZED_PER_FEATURE_SET_TUNED_SEPARATELY_NOT_FIXED_HP_ABLATION |
| AFTER_TUNING | random_forest | 0.171554 | 0.159390 | -0.012163 | False | 0.585716 | 0.574508 | 0.085264 | 0.089438 | 0.216435 | 0.199304 | Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09 | OPTIMIZED_PER_FEATURE_SET_TUNED_SEPARATELY_NOT_FIXED_HP_ABLATION |
| AFTER_TUNING | lightgbm | 0.167094 | 0.164005 | -0.003088 | False | 0.590328 | 0.582268 | 0.084750 | 0.170748 | 0.209746 | 0.215170 | Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09 | OPTIMIZED_PER_FEATURE_SET_TUNED_SEPARATELY_NOT_FIXED_HP_ABLATION |
