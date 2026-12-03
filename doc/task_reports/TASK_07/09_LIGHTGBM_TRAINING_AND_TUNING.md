# 09 — HUẤN LUYỆN & TUNING: LIGHTGBM (`A/B`, `24` cấu hình/bộ)

- LightGBM 4.7.0 CPU (`n_jobs=4`), ràng buộc `subsample_freq=1` bất cứ khi nào `subsample < 1.0`, `early_stopping=False` giữ đúng ngân sách 5 folds. Set A (`LIGH_A_11`, unweighted) đạt `Val AP = 0.207837` và `Opt F1+ = 0.265033`; Set B (`LIGH_B_02`, balanced) đạt `CV Mean AP = 0.261812`, `Val AP = 0.203308`.

## Kết quả Before/After Tuning trên CV & Effective Validation (Opt F1+)

| Model_ID | Feature_Set | Training_Stage | Weighting_Mode | CV_Mean_AP | CV_Std_AP | Val_AP | Val_ROC_AUC | Val_Brier_Score | Threshold | Val_F1_Pos | Fit_Time_Sec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lightgbm_a_before_tuning | A | BEFORE_TUNING | unweighted | 0.233994 | 0.046021 | 0.183135 | 0.604050 | 0.095334 | 0.138776 | 0.240602 | 2.211913 |
| lightgbm_b_before_tuning | B | BEFORE_TUNING | unweighted | 0.231833 | 0.048159 | 0.161495 | 0.574947 | 0.099279 | 0.127561 | 0.220556 | 3.173602 |
| lightgbm_a_after_tuning | A | AFTER_TUNING | unweighted | 0.255795 | 0.044740 | 0.207837 | 0.628170 | 0.093451 | 0.137449 | 0.265033 | 4.803532 |
| lightgbm_b_after_tuning | B | AFTER_TUNING | balanced | 0.261812 | 0.050945 | 0.203308 | 0.617026 | 0.178831 | 0.503159 | 0.258378 | 6.648702 |

## Độ phức tạp mô hình

| Model_ID | Model_Family | Feature_Set | Training_Stage | N_Input_Features | N_Transformed_Features | Model_Size_Bytes | n_coefficients | n_nonzero_coefficients | n_iter | tree_depth | n_leaves | n_nodes | n_trees | converged | convergence_warnings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lightgbm_a_before_tuning | lightgbm | A | BEFORE_TUNING | 66 | 563 | 1054879 | NaN | NaN | 300.000000 | NaN | NaN | NaN | 300.000000 | True | 0 |
| lightgbm_b_before_tuning | lightgbm | B | BEFORE_TUNING | 93 | 590 | 1057839 | NaN | NaN | 300.000000 | NaN | NaN | NaN | 300.000000 | True | 0 |
| lightgbm_a_after_tuning | lightgbm | A | AFTER_TUNING | 66 | 563 | 1854063 | NaN | NaN | 400.000000 | NaN | NaN | NaN | 400.000000 | True | 0 |
| lightgbm_b_after_tuning | lightgbm | B | AFTER_TUNING | 93 | 590 | 1419007 | NaN | NaN | 200.000000 | NaN | NaN | NaN | 200.000000 | True | 0 |

## Top 6 cấu hình CV mỗi Feature Set

| Candidate_ID | Feature_Set | Weighting_Mode | CV_Mean_AP | CV_Std_AP | CV_Mean_Brier_Score | Total_Fit_Time_Sec | All_Folds_Converged |
| --- | --- | --- | --- | --- | --- | --- | --- |
| LIGH_A_11_0be21e | A | unweighted | 0.255795 | 0.044740 | 0.128552 | 8.871696 | True |
| LIGH_A_02_a6e7c2 | A | balanced | 0.255539 | 0.044471 | 0.187988 | 8.706013 | True |
| LIGH_A_01_3dc6d0 | A | unweighted | 0.252786 | 0.043459 | 0.128663 | 7.870541 | True |
| LIGH_A_03_b1900a | A | unweighted | 0.252172 | 0.044006 | 0.128554 | 6.954180 | True |
| LIGH_A_12_6ed846 | A | balanced | 0.251153 | 0.049289 | 0.187772 | 9.670385 | True |
| LIGH_A_04_7402c9 | A | balanced | 0.250604 | 0.044033 | 0.190777 | 7.132415 | True |
| LIGH_B_02_a6e7c2 | B | balanced | 0.261812 | 0.050945 | 0.177370 | 12.663557 | True |
| LIGH_B_01_3dc6d0 | B | unweighted | 0.261222 | 0.052199 | 0.127816 | 11.517119 | True |
| LIGH_B_03_b1900a | B | unweighted | 0.257465 | 0.049168 | 0.128022 | 9.959728 | True |
| LIGH_B_04_7402c9 | B | balanced | 0.254878 | 0.049108 | 0.179162 | 9.264583 | True |
| LIGH_B_11_0be21e | B | unweighted | 0.253866 | 0.050704 | 0.128346 | 12.688891 | True |
| LIGH_B_12_6ed846 | B | balanced | 0.250968 | 0.051947 | 0.172842 | 12.139259 | True |
