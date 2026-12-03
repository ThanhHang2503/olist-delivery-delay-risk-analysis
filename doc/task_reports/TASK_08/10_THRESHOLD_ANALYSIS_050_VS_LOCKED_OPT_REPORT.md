# 10_THRESHOLD_ANALYSIS_050_VS_LOCKED_OPT_REPORT — PHÂN TÍCH NGƯỠNG 0.50 VS LOCKED OPT F1+ TRÊN TEST

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Đối chiếu Threshold `0.50` vs `Locked Opt Threshold` trên 19 mô hình

| Model_ID | Model_Family | Feature_Set | Training_Stage | Is_Locked_Main_Model | Locked_Opt_Threshold | Ref050_Precision_Pos | Ref050_Recall_Pos | Ref050_F1_Pos | Ref050_Alert_Rate | OptF1_Precision_Pos | OptF1_Recall_Pos | OptF1_F1_Pos | OptF1_Alert_Rate | Delta_F1_Opt_Minus_Ref050 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dummy_prior | DUMMY_BASELINE | A_B_INVARIANT | BASELINE | False | 0.135746 | NaN | 0.000000 | 0.000000 | 0.000000 | 0.095830 | 1.000000 | 0.174899 | 1.000000 | 0.174899 |
| logistic_regression_a_before_tuning | logistic_regression | A | BEFORE_TUNING | False | 0.149263 | 0.474576 | 0.020619 | 0.039520 | 0.004163 | 0.203292 | 0.181885 | 0.191994 | 0.085738 | 0.152474 |
| decision_tree_a_before_tuning | decision_tree | A | BEFORE_TUNING | False | 0.000000 | 0.110621 | 0.184831 | 0.138406 | 0.160116 | 0.095830 | 1.000000 | 0.174899 | 1.000000 | 0.036492 |
| random_forest_a_before_tuning | random_forest | A | BEFORE_TUNING | False | 0.180000 | 0.458333 | 0.008100 | 0.015919 | 0.001694 | 0.130722 | 0.378498 | 0.194329 | 0.277468 | 0.178410 |
| lightgbm_a_before_tuning | lightgbm | A | BEFORE_TUNING | False | 0.138776 | 0.425532 | 0.014728 | 0.028470 | 0.003317 | 0.148960 | 0.290133 | 0.196852 | 0.186649 | 0.168383 |
| logistic_regression_b_before_tuning | logistic_regression | B | BEFORE_TUNING | False | 0.179028 | 0.324841 | 0.037555 | 0.067327 | 0.011079 | 0.162955 | 0.220913 | 0.187559 | 0.129913 | 0.120232 |
| decision_tree_b_before_tuning | decision_tree | B | BEFORE_TUNING | False | 0.000000 | 0.096579 | 0.293078 | 0.145282 | 0.290805 | 0.095830 | 1.000000 | 0.174899 | 1.000000 | 0.029617 |
| random_forest_b_before_tuning | random_forest | B | BEFORE_TUNING | False | 0.255000 | 0.387755 | 0.013991 | 0.027008 | 0.003458 | 0.131831 | 0.374816 | 0.195057 | 0.272458 | 0.168049 |
| lightgbm_b_before_tuning | lightgbm | B | BEFORE_TUNING | False | 0.127561 | 0.397260 | 0.021355 | 0.040531 | 0.005151 | 0.137187 | 0.323270 | 0.192628 | 0.225813 | 0.152097 |
| logistic_regression_a_after_tuning | logistic_regression | A | AFTER_TUNING | False | 0.151248 | 0.477273 | 0.015464 | 0.029957 | 0.003105 | 0.219439 | 0.161267 | 0.185908 | 0.070426 | 0.155951 |
| logistic_regression_b_after_tuning | logistic_regression | B | AFTER_TUNING | False | 0.189154 | 0.326531 | 0.035346 | 0.063787 | 0.010373 | 0.155742 | 0.218704 | 0.181930 | 0.134571 | 0.118142 |
| decision_tree_a_after_tuning | decision_tree | A | AFTER_TUNING | False | 0.494821 | 0.158407 | 0.263623 | 0.197899 | 0.159481 | 0.158258 | 0.270250 | 0.199619 | 0.163644 | 0.001720 |
| decision_tree_b_after_tuning | decision_tree | B | AFTER_TUNING | False | 0.556326 | 0.106964 | 0.567747 | 0.180014 | 0.508644 | 0.161560 | 0.256259 | 0.198178 | 0.152001 | 0.018164 |
| random_forest_a_after_tuning | random_forest | A | AFTER_TUNING | True | 0.154767 | NaN | 0.000000 | 0.000000 | 0.000000 | 0.178265 | 0.275405 | 0.216435 | 0.148049 | 0.216435 |
| random_forest_b_after_tuning | random_forest | B | AFTER_TUNING | False | 0.200417 | NaN | 0.000000 | 0.000000 | 0.000000 | 0.150413 | 0.295287 | 0.199304 | 0.188131 | 0.199304 |
| lightgbm_a_after_tuning | lightgbm | A | AFTER_TUNING | False | 0.137449 | 0.484848 | 0.011782 | 0.023005 | 0.002329 | 0.171083 | 0.270987 | 0.209746 | 0.151789 | 0.186741 |
| lightgbm_b_after_tuning | lightgbm | B | AFTER_TUNING | False | 0.503159 | 0.165440 | 0.314433 | 0.216806 | 0.182133 | 0.165608 | 0.307069 | 0.215170 | 0.177687 | -0.001636 |
| exp02_ablation_rf_b1 | random_forest | B1 | CONTROLLED_ABLATION | False | 0.183138 | NaN | 0.000000 | 0.000000 | 0.000000 | 0.165071 | 0.266568 | 0.203886 | 0.154753 | 0.203886 |
| exp02_ablation_rf_b2 | random_forest | B2 | CONTROLLED_ABLATION | False | 0.194036 | NaN | 0.000000 | 0.000000 | 0.000000 | 0.161149 | 0.243741 | 0.194021 | 0.144944 | 0.194021 |
