# 09_FEATURE_SET_AB_AND_ABLATION_ON_TEST_REPORT — SO SÁNH FEATURE SET A/B VÀ ABLATION A/B1/B2/B3 TRÊN TEST

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Point Estimate Set B vs Set A trên Test (`EXP-PROP-02` tiền đề cho Bootstrap TASK 09)

| Training_Stage | Model_Family | SetA_Test_AP | SetB_Test_AP | Delta_Test_AP_B_Minus_A | Meets_Practical_Threshold_0005 | SetA_Test_ROC_AUC | SetB_Test_ROC_AUC | SetA_Test_Brier | SetB_Test_Brier | SetA_Test_F1_Opt | SetB_Test_F1_Opt | EXP02_Bootstrap_Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BEFORE_TUNING | logistic_regression | 0.161861 | 0.145234 | -0.016627 | False | 0.583086 | 0.581488 | 0.085071 | 0.089863 | 0.191994 | 0.187559 | Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09 |
| BEFORE_TUNING | decision_tree | 0.098564 | 0.096049 | -0.002514 | False | 0.513667 | 0.501257 | 0.220521 | 0.330464 | 0.174899 | 0.174899 | Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09 |
| BEFORE_TUNING | random_forest | 0.156169 | 0.153685 | -0.002484 | False | 0.581255 | 0.583134 | 0.089670 | 0.101439 | 0.194329 | 0.195057 | Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09 |
| BEFORE_TUNING | lightgbm | 0.156036 | 0.144443 | -0.011593 | False | 0.587881 | 0.570385 | 0.086188 | 0.088166 | 0.196852 | 0.192628 | Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09 |
| AFTER_TUNING | logistic_regression | 0.162265 | 0.149027 | -0.013239 | False | 0.586889 | 0.587776 | 0.084891 | 0.089507 | 0.185908 | 0.181930 | Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09 |
| AFTER_TUNING | decision_tree | 0.139574 | 0.130767 | -0.008806 | False | 0.562786 | 0.561337 | 0.193958 | 0.244216 | 0.199619 | 0.198178 | Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09 |
| AFTER_TUNING | random_forest | 0.171554 | 0.159390 | -0.012163 | False | 0.585716 | 0.574508 | 0.085264 | 0.089438 | 0.216435 | 0.199304 | Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09 |
| AFTER_TUNING | lightgbm | 0.167094 | 0.164005 | -0.003088 | False | 0.590328 | 0.582268 | 0.084750 | 0.170748 | 0.209746 | 0.215170 | Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09 |

## Controlled Ablation A / B1 / B2 / B3 trên Test

| Ablation_Variant | Model_ID | Feature_Count | Locked_Threshold | Test_AP | Delta_Test_AP_vs_A | Test_ROC_AUC | Test_Brier_Score | Test_Precision_Pos | Test_Recall_Pos | Test_F1_Pos | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | random_forest_a_after_tuning | 66 | 0.154767 | 0.171554 | 0.000000 | 0.585716 | 0.085264 | 0.178265 | 0.275405 | 0.216435 | PRE_TEST_LOCKED_POINT_ESTIMATE_FOR_TASK09_BOOTSTRAP |
| B1 | exp02_ablation_rf_b1 | 82 | 0.183138 | 0.165841 | -0.005712 | 0.590772 | 0.086713 | 0.165071 | 0.266568 | 0.203886 | PRE_TEST_LOCKED_POINT_ESTIMATE_FOR_TASK09_BOOTSTRAP |
| B2 | exp02_ablation_rf_b2 | 77 | 0.194036 | 0.159567 | -0.011987 | 0.570592 | 0.088008 | 0.161149 | 0.243741 | 0.194021 | PRE_TEST_LOCKED_POINT_ESTIMATE_FOR_TASK09_BOOTSTRAP |
| B3 | random_forest_b_after_tuning | 93 | 0.200417 | 0.159390 | -0.012163 | 0.574508 | 0.089438 | 0.150413 | 0.295287 | 0.199304 | PRE_TEST_LOCKED_POINT_ESTIMATE_FOR_TASK09_BOOTSTRAP |
