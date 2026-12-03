# 18 — ĐỘ PHỨC TẠP, RUNTIME & XẾP HẠNG TẠM THỜI ỨNG VIÊN (`W32`)

> **Cảnh báo phạm vi:** Đây là `PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION` trên Effective Validation; chưa chọn mô hình chính thức và chưa mở Test.

| Provisional_Rank | Model_ID | CV_Mean_AP | Val_AP | Val_Recall_Pos | Val_F1_Pos | Val_Precision_Pos | Val_Brier_Score | Fit_Time_Sec | Model_Size_Bytes | Selection_Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | random_forest_a_after_tuning | 0.265878 | 0.216009 | 0.345238 | 0.263716 | 0.213340 | 0.093723 | 46.623483 | 21739115 | PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION |
| 2 | random_forest_b_after_tuning | 0.273981 | 0.207890 | 0.369048 | 0.254446 | 0.194154 | 0.096548 | 53.372143 | 30879195 | PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION |
| 3 | lightgbm_a_after_tuning | 0.255795 | 0.207837 | 0.377778 | 0.265033 | 0.204117 | 0.093451 | 4.803532 | 1854063 | PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION |
| 4 | lightgbm_b_after_tuning | 0.261812 | 0.203308 | 0.400794 | 0.258378 | 0.190638 | 0.178831 | 6.648702 | 1419007 | PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION |
| 5 | logistic_regression_a_after_tuning | 0.270124 | 0.200259 | 0.356349 | 0.256352 | 0.200178 | 0.094367 | 9.548724 | 21482 | PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION |
| 6 | logistic_regression_a_before_tuning | 0.257383 | 0.198707 | 0.379365 | 0.258099 | 0.195581 | 0.094503 | 11.045977 | 21482 | PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION |
| 7 | random_forest_b_before_tuning | 0.227975 | 0.194338 | 0.388095 | 0.251737 | 0.186286 | 0.103876 | 140.175343 | 252272779 | PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION |
| 8 | random_forest_a_before_tuning | 0.242264 | 0.193458 | 0.410317 | 0.242155 | 0.171761 | 0.096731 | 106.540298 | 291943739 | PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION |
| 9 | logistic_regression_b_after_tuning | 0.270337 | 0.190111 | 0.407937 | 0.260583 | 0.191434 | 0.100117 | 13.668616 | 24826 | PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION |
| 10 | logistic_regression_b_before_tuning | 0.258412 | 0.187082 | 0.400794 | 0.257653 | 0.189850 | 0.100254 | 14.144787 | 24826 | PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION |
| 11 | lightgbm_a_before_tuning | 0.233994 | 0.183135 | 0.368254 | 0.240602 | 0.178668 | 0.095334 | 2.211913 | 1054879 | PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION |
| 12 | decision_tree_b_after_tuning | 0.235517 | 0.172127 | 0.332540 | 0.253555 | 0.204890 | 0.243271 | 1.819994 | 21204 | PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION |
| 13 | lightgbm_b_before_tuning | 0.231833 | 0.161495 | 0.361905 | 0.220556 | 0.158609 | 0.099279 | 3.173602 | 1057839 | PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION |
| 14 | decision_tree_a_after_tuning | 0.221618 | 0.160561 | 0.328571 | 0.225184 | 0.171287 | 0.207948 | 2.672088 | 38244 | PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION |
| 15 | decision_tree_a_before_tuning | 0.159073 | 0.118742 | 1.000000 | 0.196568 | 0.108997 | 0.217907 | 25.623954 | 1279828 | PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION |
| 16 | decision_tree_b_before_tuning | 0.157386 | 0.108449 | 1.000000 | 0.196568 | 0.108997 | 0.413235 | 37.369707 | 1159108 | PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION |

## Runtime & Throughput

| Model_ID | Model_Family | Feature_Set | Training_Stage | Fit_Time_Sec | Train_Predict_Time_Sec | Val_Predict_Time_Sec | Val_Throughput_Orders_Per_Sec | Peak_RSS_MB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| logistic_regression_a_before_tuning | logistic_regression | A | BEFORE_TUNING | 11.045977 | 0.292347 | 0.063946 | 180777.250000 | 668.667969 |
| decision_tree_a_before_tuning | decision_tree | A | BEFORE_TUNING | 25.623954 | 0.221441 | 0.050382 | 229448.850000 | 826.765625 |
| random_forest_a_before_tuning | random_forest | A | BEFORE_TUNING | 106.540298 | 1.591066 | 0.310569 | 37222.050000 | 1106.304688 |
| lightgbm_a_before_tuning | lightgbm | A | BEFORE_TUNING | 2.211913 | 0.505054 | 0.118212 | 97790.660000 | 830.441406 |
| logistic_regression_b_before_tuning | logistic_regression | B | BEFORE_TUNING | 14.144787 | 0.296263 | 0.065327 | 176956.200000 | 1053.195312 |
| decision_tree_b_before_tuning | decision_tree | B | BEFORE_TUNING | 37.369707 | 0.285319 | 0.062600 | 184664.240000 | 1255.882812 |
| random_forest_b_before_tuning | random_forest | B | BEFORE_TUNING | 140.175343 | 1.616475 | 0.317229 | 36440.560000 | 1499.292969 |
| lightgbm_b_before_tuning | lightgbm | B | BEFORE_TUNING | 3.173602 | 0.612923 | 0.135502 | 85312.390000 | 1262.906250 |
| logistic_regression_a_after_tuning | logistic_regression | A | AFTER_TUNING | 9.548724 | 0.233117 | 0.050581 | 228544.320000 | 676.199219 |
| logistic_regression_b_after_tuning | logistic_regression | B | AFTER_TUNING | 13.668616 | 0.296438 | 0.064954 | 177973.200000 | 895.546875 |
| decision_tree_a_after_tuning | decision_tree | A | AFTER_TUNING | 2.672088 | 0.228098 | 0.052628 | 219653.680000 | 1033.453125 |
| decision_tree_b_after_tuning | decision_tree | B | AFTER_TUNING | 1.819994 | 0.339980 | 0.080923 | 142851.670000 | 1250.968750 |
| random_forest_a_after_tuning | random_forest | A | AFTER_TUNING | 46.623483 | 2.684243 | 1.059836 | 10907.350000 | 1254.773438 |
| random_forest_b_after_tuning | random_forest | B | AFTER_TUNING | 53.372143 | 2.010793 | 0.560086 | 20639.680000 | 1284.066406 |
| lightgbm_a_after_tuning | lightgbm | A | AFTER_TUNING | 4.803532 | 1.080234 | 0.225653 | 51229.030000 | 1262.378906 |
| lightgbm_b_after_tuning | lightgbm | B | AFTER_TUNING | 6.648702 | 1.038085 | 0.243532 | 47468.110000 | 1287.800781 |
