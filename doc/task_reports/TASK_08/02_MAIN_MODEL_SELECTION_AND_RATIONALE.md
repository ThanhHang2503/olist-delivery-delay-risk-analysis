# 02_MAIN_MODEL_SELECTION_AND_RATIONALE — LỰA CHỌN MAIN MODEL TRƯỚC TEST (DEC-038 / W46)

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Bảng xếp hạng không làm tròn trên Effective Validation (`11,560`)

| Verified_Unrounded_Rank | Model_ID | Feature_Set | Training_Stage | Val_AP | Delta_AP_vs_Rank1 | Val_ROC_AUC | Val_Brier_Score | Val_F1_Pos | Optimized_Threshold | Matches_TASK07_Rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | random_forest_a_after_tuning | A | AFTER_TUNING | 0.216009 | 0.000000 | 0.626193 | 0.093723 | 0.263716 | 0.154767 | True |
| 2 | random_forest_b_after_tuning | B | AFTER_TUNING | 0.207890 | -0.008118 | 0.623191 | 0.096548 | 0.254446 | 0.200417 | True |
| 3 | lightgbm_a_after_tuning | A | AFTER_TUNING | 0.207837 | -0.008171 | 0.628170 | 0.093451 | 0.265033 | 0.137449 | True |
| 4 | lightgbm_b_after_tuning | B | AFTER_TUNING | 0.203308 | -0.012700 | 0.617026 | 0.178831 | 0.258378 | 0.503159 | True |
| 5 | logistic_regression_a_after_tuning | A | AFTER_TUNING | 0.200259 | -0.015749 | 0.625466 | 0.094367 | 0.256352 | 0.151248 | True |
| 6 | logistic_regression_a_before_tuning | A | BEFORE_TUNING | 0.198707 | -0.017301 | 0.626315 | 0.094503 | 0.258099 | 0.149263 | True |
| 7 | random_forest_b_before_tuning | B | BEFORE_TUNING | 0.194338 | -0.021670 | 0.619178 | 0.103876 | 0.251737 | 0.255000 | True |
| 8 | random_forest_a_before_tuning | A | BEFORE_TUNING | 0.193458 | -0.022551 | 0.612869 | 0.096731 | 0.242155 | 0.180000 | True |
| 9 | logistic_regression_b_after_tuning | B | AFTER_TUNING | 0.190111 | -0.025898 | 0.629376 | 0.100117 | 0.260583 | 0.189154 | True |
| 10 | logistic_regression_b_before_tuning | B | BEFORE_TUNING | 0.187082 | -0.028927 | 0.630241 | 0.100254 | 0.257653 | 0.179028 | True |
| 11 | lightgbm_a_before_tuning | A | BEFORE_TUNING | 0.183135 | -0.032874 | 0.604050 | 0.095334 | 0.240602 | 0.138776 | True |
| 12 | decision_tree_b_after_tuning | B | AFTER_TUNING | 0.172127 | -0.043882 | 0.609480 | 0.243271 | 0.253555 | 0.556326 | True |
| 13 | lightgbm_b_before_tuning | B | BEFORE_TUNING | 0.161495 | -0.054514 | 0.574947 | 0.099279 | 0.220556 | 0.127561 | True |
| 14 | decision_tree_a_after_tuning | A | AFTER_TUNING | 0.160561 | -0.055447 | 0.573358 | 0.207948 | 0.225184 | 0.494821 | True |
| 15 | decision_tree_a_before_tuning | A | BEFORE_TUNING | 0.118742 | -0.097266 | 0.535706 | 0.217907 | 0.196568 | 0.000000 | True |
| 16 | decision_tree_b_before_tuning | B | BEFORE_TUNING | 0.108449 | -0.107560 | 0.497144 | 0.413235 | 0.196568 | 0.000000 | True |

Xem thêm văn bản quyết định chính thức: `doc/experiments/MAIN_MODEL_SELECTION_DECISION.md`.
