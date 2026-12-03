# 11_CONFUSION_MATRICES_SET_A_AND_B_REPORT — CONFUSION MATRICES ĐẦY ĐỦ SET A & SET B (W48)

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Bảng Confusion Matrices trên Nominal Test (`19` pipelines × `2` ngưỡng)

| Model_ID | Model_Family | Feature_Set | Training_Stage | Is_Locked_Main_Model | Threshold_Protocol | Threshold | TN | FP | FN | TP | Alert_Rate | Precision_Pos | Recall_Pos | F1_Pos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dummy_prior | DUMMY_BASELINE | A_B_INVARIANT | BASELINE | False | reference_0.50 | 0.500000 | 12813 | 0 | 1358 | 0 | 0.000000 | NaN | 0.000000 | 0.000000 |
| dummy_prior | DUMMY_BASELINE | A_B_INVARIANT | BASELINE | False | opt_f1_positive | 0.135746 | 0 | 12813 | 0 | 1358 | 1.000000 | 0.095830 | 1.000000 | 0.174899 |
| logistic_regression_a_before_tuning | logistic_regression | A | BEFORE_TUNING | False | reference_0.50 | 0.500000 | 12782 | 31 | 1330 | 28 | 0.004163 | 0.474576 | 0.020619 | 0.039520 |
| logistic_regression_a_before_tuning | logistic_regression | A | BEFORE_TUNING | False | opt_f1_positive | 0.149263 | 11845 | 968 | 1111 | 247 | 0.085738 | 0.203292 | 0.181885 | 0.191994 |
| decision_tree_a_before_tuning | decision_tree | A | BEFORE_TUNING | False | reference_0.50 | 0.500000 | 10795 | 2018 | 1107 | 251 | 0.160116 | 0.110621 | 0.184831 | 0.138406 |
| decision_tree_a_before_tuning | decision_tree | A | BEFORE_TUNING | False | opt_f1_positive | 0.000000 | 0 | 12813 | 0 | 1358 | 1.000000 | 0.095830 | 1.000000 | 0.174899 |
| random_forest_a_before_tuning | random_forest | A | BEFORE_TUNING | False | reference_0.50 | 0.500000 | 12800 | 13 | 1347 | 11 | 0.001694 | 0.458333 | 0.008100 | 0.015919 |
| random_forest_a_before_tuning | random_forest | A | BEFORE_TUNING | False | opt_f1_positive | 0.180000 | 9395 | 3418 | 844 | 514 | 0.277468 | 0.130722 | 0.378498 | 0.194329 |
| lightgbm_a_before_tuning | lightgbm | A | BEFORE_TUNING | False | reference_0.50 | 0.500000 | 12786 | 27 | 1338 | 20 | 0.003317 | 0.425532 | 0.014728 | 0.028470 |
| lightgbm_a_before_tuning | lightgbm | A | BEFORE_TUNING | False | opt_f1_positive | 0.138776 | 10562 | 2251 | 964 | 394 | 0.186649 | 0.148960 | 0.290133 | 0.196852 |
| logistic_regression_b_before_tuning | logistic_regression | B | BEFORE_TUNING | False | reference_0.50 | 0.500000 | 12707 | 106 | 1307 | 51 | 0.011079 | 0.324841 | 0.037555 | 0.067327 |
| logistic_regression_b_before_tuning | logistic_regression | B | BEFORE_TUNING | False | opt_f1_positive | 0.179028 | 11272 | 1541 | 1058 | 300 | 0.129913 | 0.162955 | 0.220913 | 0.187559 |
| decision_tree_b_before_tuning | decision_tree | B | BEFORE_TUNING | False | reference_0.50 | 0.500000 | 9090 | 3723 | 960 | 398 | 0.290805 | 0.096579 | 0.293078 | 0.145282 |
| decision_tree_b_before_tuning | decision_tree | B | BEFORE_TUNING | False | opt_f1_positive | 0.000000 | 0 | 12813 | 0 | 1358 | 1.000000 | 0.095830 | 1.000000 | 0.174899 |
| random_forest_b_before_tuning | random_forest | B | BEFORE_TUNING | False | reference_0.50 | 0.500000 | 12783 | 30 | 1339 | 19 | 0.003458 | 0.387755 | 0.013991 | 0.027008 |
| random_forest_b_before_tuning | random_forest | B | BEFORE_TUNING | False | opt_f1_positive | 0.255000 | 9461 | 3352 | 849 | 509 | 0.272458 | 0.131831 | 0.374816 | 0.195057 |
| lightgbm_b_before_tuning | lightgbm | B | BEFORE_TUNING | False | reference_0.50 | 0.500000 | 12769 | 44 | 1329 | 29 | 0.005151 | 0.397260 | 0.021355 | 0.040531 |
| lightgbm_b_before_tuning | lightgbm | B | BEFORE_TUNING | False | opt_f1_positive | 0.127561 | 10052 | 2761 | 919 | 439 | 0.225813 | 0.137187 | 0.323270 | 0.192628 |
| logistic_regression_a_after_tuning | logistic_regression | A | AFTER_TUNING | False | reference_0.50 | 0.500000 | 12790 | 23 | 1337 | 21 | 0.003105 | 0.477273 | 0.015464 | 0.029957 |
| logistic_regression_a_after_tuning | logistic_regression | A | AFTER_TUNING | False | opt_f1_positive | 0.151248 | 12034 | 779 | 1139 | 219 | 0.070426 | 0.219439 | 0.161267 | 0.185908 |
| logistic_regression_b_after_tuning | logistic_regression | B | AFTER_TUNING | False | reference_0.50 | 0.500000 | 12714 | 99 | 1310 | 48 | 0.010373 | 0.326531 | 0.035346 | 0.063787 |
| logistic_regression_b_after_tuning | logistic_regression | B | AFTER_TUNING | False | opt_f1_positive | 0.189154 | 11203 | 1610 | 1061 | 297 | 0.134571 | 0.155742 | 0.218704 | 0.181930 |
| decision_tree_a_after_tuning | decision_tree | A | AFTER_TUNING | False | reference_0.50 | 0.500000 | 10911 | 1902 | 1000 | 358 | 0.159481 | 0.158407 | 0.263623 | 0.197899 |
| decision_tree_a_after_tuning | decision_tree | A | AFTER_TUNING | False | opt_f1_positive | 0.494821 | 10861 | 1952 | 991 | 367 | 0.163644 | 0.158258 | 0.270250 | 0.199619 |
| decision_tree_b_after_tuning | decision_tree | B | AFTER_TUNING | False | reference_0.50 | 0.500000 | 6376 | 6437 | 587 | 771 | 0.508644 | 0.106964 | 0.567747 | 0.180014 |
| decision_tree_b_after_tuning | decision_tree | B | AFTER_TUNING | False | opt_f1_positive | 0.556326 | 11007 | 1806 | 1010 | 348 | 0.152001 | 0.161560 | 0.256259 | 0.198178 |
| random_forest_a_after_tuning | random_forest | A | AFTER_TUNING | True | reference_0.50 | 0.500000 | 12813 | 0 | 1358 | 0 | 0.000000 | NaN | 0.000000 | 0.000000 |
| random_forest_a_after_tuning | random_forest | A | AFTER_TUNING | True | opt_f1_positive | 0.154767 | 11089 | 1724 | 984 | 374 | 0.148049 | 0.178265 | 0.275405 | 0.216435 |
| random_forest_b_after_tuning | random_forest | B | AFTER_TUNING | False | reference_0.50 | 0.500000 | 12813 | 0 | 1358 | 0 | 0.000000 | NaN | 0.000000 | 0.000000 |
| random_forest_b_after_tuning | random_forest | B | AFTER_TUNING | False | opt_f1_positive | 0.200417 | 10548 | 2265 | 957 | 401 | 0.188131 | 0.150413 | 0.295287 | 0.199304 |
| lightgbm_a_after_tuning | lightgbm | A | AFTER_TUNING | False | reference_0.50 | 0.500000 | 12796 | 17 | 1342 | 16 | 0.002329 | 0.484848 | 0.011782 | 0.023005 |
| lightgbm_a_after_tuning | lightgbm | A | AFTER_TUNING | False | opt_f1_positive | 0.137449 | 11030 | 1783 | 990 | 368 | 0.151789 | 0.171083 | 0.270987 | 0.209746 |
| lightgbm_b_after_tuning | lightgbm | B | AFTER_TUNING | False | reference_0.50 | 0.500000 | 10659 | 2154 | 931 | 427 | 0.182133 | 0.165440 | 0.314433 | 0.216806 |
| lightgbm_b_after_tuning | lightgbm | B | AFTER_TUNING | False | opt_f1_positive | 0.503159 | 10712 | 2101 | 941 | 417 | 0.177687 | 0.165608 | 0.307069 | 0.215170 |
| exp02_ablation_rf_b1 | random_forest | B1 | CONTROLLED_ABLATION | False | reference_0.50 | 0.500000 | 12813 | 0 | 1358 | 0 | 0.000000 | NaN | 0.000000 | 0.000000 |
| exp02_ablation_rf_b1 | random_forest | B1 | CONTROLLED_ABLATION | False | opt_f1_positive | 0.183138 | 10982 | 1831 | 996 | 362 | 0.154753 | 0.165071 | 0.266568 | 0.203886 |
| exp02_ablation_rf_b2 | random_forest | B2 | CONTROLLED_ABLATION | False | reference_0.50 | 0.500000 | 12813 | 0 | 1358 | 0 | 0.000000 | NaN | 0.000000 | 0.000000 |
| exp02_ablation_rf_b2 | random_forest | B2 | CONTROLLED_ABLATION | False | opt_f1_positive | 0.194036 | 11090 | 1723 | 1027 | 331 | 0.144944 | 0.161149 | 0.243741 | 0.194021 |

## Kiểm toán W48 (Set A & Set B)

| Audit_Item | Scope | Status | SHA256 | Notes |
| --- | --- | --- | --- | --- |
| fig05_groupC_confusion_matrices_setA.png | TASK_07 Supplement (W48) | CREATED_FROM_FROZEN_PREDICTIONS | 5c7257de1463ce7b939e758d56a94a66cc2f0bdf2ac0d1c450b56f9202d26854 | Rendered 300 DPI 2x4 grid across 4 model families (Set A @0.50 & @Opt F1+) without retraining |
| fig05_groupC_confusion_matrices_setB.png | TASK_07 Existing | EXISTS | 5b96e8c9c0b07adb7806683788e8091d73ec65654fcbf74120d2baf915f680da | Existing Set B Group C figure verified |
| TASK_08_Full_Set_AB_Coverage_Rule | TASK_08 Mandatory | ENFORCED_IN_CONFIG | NaN | All TASK 08 Test tables & figures must cover both Feature Set A and Feature Set B plus 0.50 & opt_f1 |
