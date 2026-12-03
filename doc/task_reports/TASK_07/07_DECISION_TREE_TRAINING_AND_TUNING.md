# 07 — HUẤN LUYỆN & TUNING: DECISION TREE (`A/B`, `24` cấu hình/bộ)

- Không tuning (`before-tuning`) cây mọc sâu `78` (A) / `61` (B) với `Train AP = 1.0` gây overfitting nặng (`Val AP = 0.1187 / 0.1084`). Sau tuning (`max_depth=8 / 4`, `min_samples_leaf=20 / 50`, `balanced`), độ phức tạp giảm mạnh xuống `139 / 16` lá và `Val AP` tăng vọt lên `0.1606 / 0.1721`.

## Kết quả Before/After Tuning trên CV & Effective Validation (Opt F1+)

| Model_ID | Feature_Set | Training_Stage | Weighting_Mode | CV_Mean_AP | CV_Std_AP | Val_AP | Val_ROC_AUC | Val_Brier_Score | Threshold | Val_F1_Pos | Fit_Time_Sec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| decision_tree_a_before_tuning | A | BEFORE_TUNING | unweighted | 0.159073 | 0.032177 | 0.118742 | 0.535706 | 0.217907 | 0.000000 | 0.196568 | 25.623954 |
| decision_tree_b_before_tuning | B | BEFORE_TUNING | unweighted | 0.157386 | 0.033715 | 0.108449 | 0.497144 | 0.413235 | 0.000000 | 0.196568 | 37.369707 |
| decision_tree_a_after_tuning | A | AFTER_TUNING | balanced | 0.221618 | 0.041556 | 0.160561 | 0.573358 | 0.207948 | 0.494821 | 0.225184 | 2.672088 |
| decision_tree_b_after_tuning | B | AFTER_TUNING | balanced | 0.235517 | 0.048496 | 0.172127 | 0.609480 | 0.243271 | 0.556326 | 0.253555 | 1.819994 |

## Độ phức tạp mô hình

| Model_ID | Model_Family | Feature_Set | Training_Stage | N_Input_Features | N_Transformed_Features | Model_Size_Bytes | n_coefficients | n_nonzero_coefficients | n_iter | tree_depth | n_leaves | n_nodes | n_trees | converged | convergence_warnings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| decision_tree_a_before_tuning | decision_tree | A | BEFORE_TUNING | 66 | 563 | 1279828 | NaN | NaN | NaN | 78.000000 | 7899.000000 | 15797.000000 | 1.000000 | True | 0 |
| decision_tree_b_before_tuning | decision_tree | B | BEFORE_TUNING | 93 | 590 | 1159108 | NaN | NaN | NaN | 61.000000 | 7128.000000 | 14255.000000 | 1.000000 | True | 0 |
| decision_tree_a_after_tuning | decision_tree | A | AFTER_TUNING | 66 | 563 | 38244 | NaN | NaN | NaN | 8.000000 | 139.000000 | 277.000000 | 1.000000 | True | 0 |
| decision_tree_b_after_tuning | decision_tree | B | AFTER_TUNING | 93 | 590 | 21204 | NaN | NaN | NaN | 4.000000 | 16.000000 | 31.000000 | 1.000000 | True | 0 |

## Top 6 cấu hình CV mỗi Feature Set

| Candidate_ID | Feature_Set | Weighting_Mode | CV_Mean_AP | CV_Std_AP | CV_Mean_Brier_Score | Total_Fit_Time_Sec | All_Folds_Converged |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DECI_A_20_45d9dc | A | balanced | 0.221618 | 0.041556 | 0.222525 | 5.350530 | True |
| DECI_A_22_d1d05e | A | balanced | 0.220591 | 0.039420 | 0.224629 | 10.221803 | True |
| DECI_A_19_08d739 | A | unweighted | 0.218325 | 0.041006 | 0.130734 | 5.361819 | True |
| DECI_A_13_8197d8 | A | unweighted | 0.216926 | 0.035637 | 0.128918 | 2.167170 | True |
| DECI_A_14_d00973 | A | balanced | 0.214144 | 0.034830 | 0.224408 | 2.208580 | True |
| DECI_A_06_cc37c0 | A | balanced | 0.213613 | 0.033417 | 0.224718 | 1.812728 | True |
| DECI_B_14_d00973 | B | balanced | 0.235517 | 0.048496 | 0.232847 | 3.298779 | True |
| DECI_B_02_4001ba | B | balanced | 0.232559 | 0.041073 | 0.233034 | 2.800198 | True |
| DECI_B_06_cc37c0 | B | balanced | 0.232363 | 0.041466 | 0.232935 | 2.718787 | True |
| DECI_B_22_d1d05e | B | balanced | 0.231696 | 0.051077 | 0.227323 | 16.593634 | True |
| DECI_B_18_7400b5 | B | balanced | 0.231077 | 0.046516 | 0.230931 | 5.419205 | True |
| DECI_B_20_45d9dc | B | balanced | 0.230122 | 0.051361 | 0.227440 | 8.344053 | True |
