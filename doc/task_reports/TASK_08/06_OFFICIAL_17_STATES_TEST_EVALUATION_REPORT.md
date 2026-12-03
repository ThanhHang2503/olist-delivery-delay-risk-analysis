# 06_OFFICIAL_17_STATES_TEST_EVALUATION_REPORT — KẾT QUẢ TEST CHÍNH THỨC 17 TRẠNG THÁI (DESCRIPTIVE ONLY)

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Bảng 17 trạng thái tại `opt_f1_positive` (`Locked Pre-Test Thresholds`)

| Descriptive_Test_AP_Rank | Model_ID | Feature_Set | Training_Stage | Is_Locked_Main_Model | Threshold | Test_AP | Test_ROC_AUC | Test_Brier_Score | Test_Precision_Pos | Test_Recall_Pos | Test_F1_Pos | Alert_Rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | random_forest_a_after_tuning | A | AFTER_TUNING | True | 0.154767 | 0.171554 | 0.585716 | 0.085264 | 0.178265 | 0.275405 | 0.216435 | 0.148049 |
| 2 | lightgbm_a_after_tuning | A | AFTER_TUNING | False | 0.137449 | 0.167094 | 0.590328 | 0.084750 | 0.171083 | 0.270987 | 0.209746 | 0.151789 |
| 3 | lightgbm_b_after_tuning | B | AFTER_TUNING | False | 0.503159 | 0.164005 | 0.582268 | 0.170748 | 0.165608 | 0.307069 | 0.215170 | 0.177687 |
| 4 | logistic_regression_a_after_tuning | A | AFTER_TUNING | False | 0.151248 | 0.162265 | 0.586889 | 0.084891 | 0.219439 | 0.161267 | 0.185908 | 0.070426 |
| 5 | logistic_regression_a_before_tuning | A | BEFORE_TUNING | False | 0.149263 | 0.161861 | 0.583086 | 0.085071 | 0.203292 | 0.181885 | 0.191994 | 0.085738 |
| 6 | random_forest_b_after_tuning | B | AFTER_TUNING | False | 0.200417 | 0.159390 | 0.574508 | 0.089438 | 0.150413 | 0.295287 | 0.199304 | 0.188131 |
| 7 | random_forest_a_before_tuning | A | BEFORE_TUNING | False | 0.180000 | 0.156169 | 0.581255 | 0.089670 | 0.130722 | 0.378498 | 0.194329 | 0.277468 |
| 8 | lightgbm_a_before_tuning | A | BEFORE_TUNING | False | 0.138776 | 0.156036 | 0.587881 | 0.086188 | 0.148960 | 0.290133 | 0.196852 | 0.186649 |
| 9 | random_forest_b_before_tuning | B | BEFORE_TUNING | False | 0.255000 | 0.153685 | 0.583134 | 0.101439 | 0.131831 | 0.374816 | 0.195057 | 0.272458 |
| 10 | logistic_regression_b_after_tuning | B | AFTER_TUNING | False | 0.189154 | 0.149027 | 0.587776 | 0.089507 | 0.155742 | 0.218704 | 0.181930 | 0.134571 |
| 11 | logistic_regression_b_before_tuning | B | BEFORE_TUNING | False | 0.179028 | 0.145234 | 0.581488 | 0.089863 | 0.162955 | 0.220913 | 0.187559 | 0.129913 |
| 12 | lightgbm_b_before_tuning | B | BEFORE_TUNING | False | 0.127561 | 0.144443 | 0.570385 | 0.088166 | 0.137187 | 0.323270 | 0.192628 | 0.225813 |
| 13 | decision_tree_a_after_tuning | A | AFTER_TUNING | False | 0.494821 | 0.139574 | 0.562786 | 0.193958 | 0.158258 | 0.270250 | 0.199619 | 0.163644 |
| 14 | decision_tree_b_after_tuning | B | AFTER_TUNING | False | 0.556326 | 0.130767 | 0.561337 | 0.244216 | 0.161560 | 0.256259 | 0.198178 | 0.152001 |
| 15 | decision_tree_a_before_tuning | A | BEFORE_TUNING | False | 0.000000 | 0.098564 | 0.513667 | 0.220521 | 0.095830 | 1.000000 | 0.174899 | 1.000000 |
| 16 | decision_tree_b_before_tuning | B | BEFORE_TUNING | False | 0.000000 | 0.096049 | 0.501257 | 0.330464 | 0.095830 | 1.000000 | 0.174899 | 1.000000 |
| 17 | dummy_prior | A_B_INVARIANT | BASELINE | False | 0.135746 | 0.095830 | 0.500000 | 0.088240 | 0.095830 | 1.000000 | 0.174899 | 1.000000 |

## Bảng 17 trạng thái tại `reference_0.50`

| Descriptive_Test_AP_Rank | Model_ID | Feature_Set | Training_Stage | Test_AP | Test_Accuracy | Test_Precision_Pos | Test_Recall_Pos | Test_F1_Pos | Alert_Rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | random_forest_a_after_tuning | A | AFTER_TUNING | 0.171554 | 0.904170 | NaN | 0.000000 | 0.000000 | 0.000000 |
| 2 | lightgbm_a_after_tuning | A | AFTER_TUNING | 0.167094 | 0.904100 | 0.484848 | 0.011782 | 0.023005 | 0.002329 |
| 3 | lightgbm_b_after_tuning | B | AFTER_TUNING | 0.164005 | 0.782302 | 0.165440 | 0.314433 | 0.216806 | 0.182133 |
| 4 | logistic_regression_a_after_tuning | A | AFTER_TUNING | 0.162265 | 0.904029 | 0.477273 | 0.015464 | 0.029957 | 0.003105 |
| 5 | logistic_regression_a_before_tuning | A | BEFORE_TUNING | 0.161861 | 0.903959 | 0.474576 | 0.020619 | 0.039520 | 0.004163 |
| 6 | random_forest_b_after_tuning | B | AFTER_TUNING | 0.159390 | 0.904170 | NaN | 0.000000 | 0.000000 | 0.000000 |
| 7 | random_forest_a_before_tuning | A | BEFORE_TUNING | 0.156169 | 0.904029 | 0.458333 | 0.008100 | 0.015919 | 0.001694 |
| 8 | lightgbm_a_before_tuning | A | BEFORE_TUNING | 0.156036 | 0.903677 | 0.425532 | 0.014728 | 0.028470 | 0.003317 |
| 9 | random_forest_b_before_tuning | B | BEFORE_TUNING | 0.153685 | 0.903394 | 0.387755 | 0.013991 | 0.027008 | 0.003458 |
| 10 | logistic_regression_b_after_tuning | B | AFTER_TUNING | 0.149027 | 0.900572 | 0.326531 | 0.035346 | 0.063787 | 0.010373 |
| 11 | logistic_regression_b_before_tuning | B | BEFORE_TUNING | 0.145234 | 0.900289 | 0.324841 | 0.037555 | 0.067327 | 0.011079 |
| 12 | lightgbm_b_before_tuning | B | BEFORE_TUNING | 0.144443 | 0.903112 | 0.397260 | 0.021355 | 0.040531 | 0.005151 |
| 13 | decision_tree_a_after_tuning | A | AFTER_TUNING | 0.139574 | 0.795216 | 0.158407 | 0.263623 | 0.197899 | 0.159481 |
| 14 | decision_tree_b_after_tuning | B | AFTER_TUNING | 0.130767 | 0.504340 | 0.106964 | 0.567747 | 0.180014 | 0.508644 |
| 15 | decision_tree_a_before_tuning | A | BEFORE_TUNING | 0.098564 | 0.779479 | 0.110621 | 0.184831 | 0.138406 | 0.160116 |
| 16 | decision_tree_b_before_tuning | B | BEFORE_TUNING | 0.096049 | 0.669536 | 0.096579 | 0.293078 | 0.145282 | 0.290805 |
| 17 | dummy_prior | A_B_INVARIANT | BASELINE | 0.095830 | 0.904170 | NaN | 0.000000 | 0.000000 | 0.000000 |
