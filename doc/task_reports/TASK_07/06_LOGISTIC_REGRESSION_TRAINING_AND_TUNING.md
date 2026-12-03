# 06 — HUẤN LUYỆN & TUNING: LOGISTIC REGRESSION (`A/B`, `16` cấu hình/bộ)

- `LOGI_A_01` (`C=0.01, lbfgs, unweighted`) hội tụ hoàn toàn (`920` iter, `0` warnings). `LOGI_B_01` hội tụ sạch cả 5 CV folds (`0` warnings) và chạm `1000` iter tại Outer Fit (`1` ConvergenceWarning được ghi nhận trung thực); các cấu hình `saga` với `C >= 0.1` thường chạm `max_iter=1000`.

## Kết quả Before/After Tuning trên CV & Effective Validation (Opt F1+)

| Model_ID | Feature_Set | Training_Stage | Weighting_Mode | CV_Mean_AP | CV_Std_AP | Val_AP | Val_ROC_AUC | Val_Brier_Score | Threshold | Val_F1_Pos | Fit_Time_Sec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| logistic_regression_a_before_tuning | A | BEFORE_TUNING | unweighted | 0.257383 | 0.045892 | 0.198707 | 0.626315 | 0.094503 | 0.149263 | 0.258099 | 11.045977 |
| logistic_regression_b_before_tuning | B | BEFORE_TUNING | unweighted | 0.258412 | 0.056318 | 0.187082 | 0.630241 | 0.100254 | 0.179028 | 0.257653 | 14.144787 |
| logistic_regression_a_after_tuning | A | AFTER_TUNING | unweighted | 0.270124 | 0.046298 | 0.200259 | 0.625466 | 0.094367 | 0.151248 | 0.256352 | 9.548724 |
| logistic_regression_b_after_tuning | B | AFTER_TUNING | unweighted | 0.270337 | 0.054206 | 0.190111 | 0.629376 | 0.100117 | 0.189154 | 0.260583 | 13.668616 |

## Độ phức tạp mô hình

| Model_ID | Model_Family | Feature_Set | Training_Stage | N_Input_Features | N_Transformed_Features | Model_Size_Bytes | n_coefficients | n_nonzero_coefficients | n_iter | tree_depth | n_leaves | n_nodes | n_trees | converged | convergence_warnings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| logistic_regression_a_before_tuning | logistic_regression | A | BEFORE_TUNING | 66 | 563 | 21482 | 563.000000 | 563.000000 | 1000.000000 | NaN | NaN | NaN | NaN | False | 1 |
| logistic_regression_b_before_tuning | logistic_regression | B | BEFORE_TUNING | 93 | 590 | 24826 | 590.000000 | 590.000000 | 1000.000000 | NaN | NaN | NaN | NaN | False | 1 |
| logistic_regression_a_after_tuning | logistic_regression | A | AFTER_TUNING | 66 | 563 | 21482 | 563.000000 | 563.000000 | 920.000000 | NaN | NaN | NaN | NaN | True | 0 |
| logistic_regression_b_after_tuning | logistic_regression | B | AFTER_TUNING | 93 | 590 | 24826 | 590.000000 | 590.000000 | 1000.000000 | NaN | NaN | NaN | NaN | False | 1 |

## Top 6 cấu hình CV mỗi Feature Set

| Candidate_ID | Feature_Set | Weighting_Mode | CV_Mean_AP | CV_Std_AP | CV_Mean_Brier_Score | Total_Fit_Time_Sec | All_Folds_Converged |
| --- | --- | --- | --- | --- | --- | --- | --- |
| LOGI_A_01_1e030c | A | unweighted | 0.270124 | 0.046298 | 0.127417 | 20.926874 | True |
| LOGI_A_03_84870e | A | unweighted | 0.269234 | 0.047181 | 0.127583 | 29.872216 | True |
| LOGI_A_02_a4602f | A | balanced | 0.266574 | 0.044678 | 0.222562 | 24.983080 | False |
| LOGI_A_04_e7088b | A | balanced | 0.266521 | 0.044786 | 0.222124 | 28.184410 | True |
| LOGI_A_05_8bc477 | A | unweighted | 0.264030 | 0.046146 | 0.127250 | 24.056884 | False |
| LOGI_A_07_bd4c0f | A | unweighted | 0.263813 | 0.046984 | 0.127304 | 101.536110 | False |
| LOGI_B_01_1e030c | B | unweighted | 0.270337 | 0.054206 | 0.127172 | 21.919623 | True |
| LOGI_B_03_84870e | B | unweighted | 0.268936 | 0.055081 | 0.127397 | 36.568158 | True |
| LOGI_B_02_a4602f | B | balanced | 0.268075 | 0.052813 | 0.218851 | 33.013608 | False |
| LOGI_B_04_e7088b | B | balanced | 0.267621 | 0.053036 | 0.218631 | 37.138140 | True |
| LOGI_B_05_8bc477 | B | unweighted | 0.265610 | 0.054783 | 0.127627 | 30.379321 | True |
| LOGI_B_07_bd4c0f | B | unweighted | 0.265376 | 0.055317 | 0.127640 | 129.261611 | False |
