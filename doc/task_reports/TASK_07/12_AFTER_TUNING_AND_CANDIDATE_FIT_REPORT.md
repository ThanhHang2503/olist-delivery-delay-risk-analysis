# 12 — CẤU HÌNH TỐT NHẤT TỪ CV & HUẤN LUYỆN AFTER-TUNING (OPTION A)

Cả `8` cấu hình thắng CV được fit mới hoàn toàn trên `Effective Train` (`62,654` đơn, Phương án A — **không refit Train+Val**).

## 8 cấu hình tốt nhất chọn từ 5-fold CV

| Model_Family | Feature_Set | Best_Candidate_ID | Weighting_Mode | CV_Mean_AP | CV_Std_AP | CV_Mean_Delta_AP |
| --- | --- | --- | --- | --- | --- | --- |
| logistic_regression | A | LOGI_A_01_1e030c | unweighted | 0.270124 | 0.046298 | 0.116343 |
| logistic_regression | B | LOGI_B_01_1e030c | unweighted | 0.270337 | 0.054206 | 0.116555 |
| decision_tree | A | DECI_A_20_45d9dc | balanced | 0.221618 | 0.041556 | 0.067837 |
| decision_tree | B | DECI_B_14_d00973 | balanced | 0.235517 | 0.048496 | 0.081736 |
| random_forest | A | RAND_A_19_4a7180 | unweighted | 0.265878 | 0.039434 | 0.112097 |
| random_forest | B | RAND_B_19_4a7180 | unweighted | 0.273981 | 0.052696 | 0.120200 |
| lightgbm | A | LIGH_A_11_0be21e | unweighted | 0.255795 | 0.044740 | 0.102014 |
| lightgbm | B | LIGH_B_02_a6e7c2 | balanced | 0.261812 | 0.050945 | 0.108030 |

## Kết quả sau khi fit Effective Train & đánh giá Effective Validation

| Model_ID | Train_AP | CV_Mean_AP | Val_AP | Val_ROC_AUC | Val_Brier_Score | Threshold | Val_F1_Pos | Val_Recall_Pos | Val_Precision_Pos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| logistic_regression_a_after_tuning | 0.256937 | 0.270124 | 0.200259 | 0.625466 | 0.094367 | 0.151248 | 0.256352 | 0.356349 | 0.200178 |
| logistic_regression_b_after_tuning | 0.263968 | 0.270337 | 0.190111 | 0.629376 | 0.100117 | 0.189154 | 0.260583 | 0.407937 | 0.191434 |
| decision_tree_a_after_tuning | 0.288317 | 0.221618 | 0.160561 | 0.573358 | 0.207948 | 0.494821 | 0.225184 | 0.328571 | 0.171287 |
| decision_tree_b_after_tuning | 0.239153 | 0.235517 | 0.172127 | 0.609480 | 0.243271 | 0.556326 | 0.253555 | 0.332540 | 0.204890 |
| random_forest_a_after_tuning | 0.397488 | 0.265878 | 0.216009 | 0.626193 | 0.093723 | 0.154767 | 0.263716 | 0.345238 | 0.213340 |
| random_forest_b_after_tuning | 0.471331 | 0.273981 | 0.207890 | 0.623191 | 0.096548 | 0.200417 | 0.254446 | 0.369048 | 0.194154 |
| lightgbm_a_after_tuning | 0.441121 | 0.255795 | 0.207837 | 0.628170 | 0.093451 | 0.137449 | 0.265033 | 0.377778 | 0.204117 |
| lightgbm_b_after_tuning | 0.440335 | 0.261812 | 0.203308 | 0.617026 | 0.178831 | 0.503159 | 0.258378 | 0.400794 | 0.190638 |
