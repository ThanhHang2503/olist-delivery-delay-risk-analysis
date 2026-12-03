# 08 — HUẤN LUYỆN & TUNING: RANDOM FOREST (`A/B`, `24` cấu hình/bộ)

- Ràng buộc `max_depth=16, min_samples_leaf=20, max_features='sqrt', n_estimators=300` giúp giảm dung lượng `pipeline.joblib` từ `291.9 MB` (before) xuống `21.7 MB` (Set A) đồng thời đưa `Val AP` lên **`0.216009`** (hạng 1 tạm thời trên Effective Validation) và Set B đạt `CV Mean AP = 0.273981`.

## Kết quả Before/After Tuning trên CV & Effective Validation (Opt F1+)

| Model_ID | Feature_Set | Training_Stage | Weighting_Mode | CV_Mean_AP | CV_Std_AP | Val_AP | Val_ROC_AUC | Val_Brier_Score | Threshold | Val_F1_Pos | Fit_Time_Sec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| random_forest_a_before_tuning | A | BEFORE_TUNING | unweighted | 0.242264 | 0.038641 | 0.193458 | 0.612869 | 0.096731 | 0.180000 | 0.242155 | 106.540298 |
| random_forest_b_before_tuning | B | BEFORE_TUNING | unweighted | 0.227975 | 0.055582 | 0.194338 | 0.619178 | 0.103876 | 0.255000 | 0.251737 | 140.175343 |
| random_forest_a_after_tuning | A | AFTER_TUNING | unweighted | 0.265878 | 0.039434 | 0.216009 | 0.626193 | 0.093723 | 0.154767 | 0.263716 | 46.623483 |
| random_forest_b_after_tuning | B | AFTER_TUNING | unweighted | 0.273981 | 0.052696 | 0.207890 | 0.623191 | 0.096548 | 0.200417 | 0.254446 | 53.372143 |

## Độ phức tạp mô hình

| Model_ID | Model_Family | Feature_Set | Training_Stage | N_Input_Features | N_Transformed_Features | Model_Size_Bytes | n_coefficients | n_nonzero_coefficients | n_iter | tree_depth | n_leaves | n_nodes | n_trees | converged | convergence_warnings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| random_forest_a_before_tuning | random_forest | A | BEFORE_TUNING | 66 | 563 | 291943739 | NaN | NaN | NaN | 57.995000 | 1824027.000000 | 3647854.000000 | 200.000000 | True | 0 |
| random_forest_b_before_tuning | random_forest | B | BEFORE_TUNING | 93 | 590 | 252272779 | NaN | NaN | NaN | 54.100000 | 1576067.000000 | 3151934.000000 | 200.000000 | True | 0 |
| random_forest_a_after_tuning | random_forest | A | AFTER_TUNING | 66 | 563 | 21739115 | NaN | NaN | NaN | 16.000000 | 134988.000000 | 269676.000000 | 300.000000 | True | 0 |
| random_forest_b_after_tuning | random_forest | B | AFTER_TUNING | 93 | 590 | 30879195 | NaN | NaN | NaN | 16.000000 | 192097.000000 | 383894.000000 | 300.000000 | True | 0 |

## Top 6 cấu hình CV mỗi Feature Set

| Candidate_ID | Feature_Set | Weighting_Mode | CV_Mean_AP | CV_Std_AP | CV_Mean_Brier_Score | Total_Fit_Time_Sec | All_Folds_Converged |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RAND_A_19_4a7180 | A | unweighted | 0.265878 | 0.039434 | 0.127858 | 63.565330 | True |
| RAND_A_22_ee79ad | A | unweighted | 0.265056 | 0.038874 | 0.127597 | 67.434676 | True |
| RAND_A_20_0d4f6b | A | balanced | 0.264239 | 0.042624 | 0.212212 | 57.668736 | True |
| RAND_A_21_25dc76 | A | balanced_subsample | 0.263950 | 0.043840 | 0.196803 | 73.902320 | True |
| RAND_A_23_84aebd | A | balanced | 0.263093 | 0.041875 | 0.203543 | 65.306030 | True |
| RAND_A_13_2d0d9d | A | unweighted | 0.262215 | 0.037490 | 0.127856 | 128.255266 | True |
| RAND_B_19_4a7180 | B | unweighted | 0.273981 | 0.052696 | 0.126411 | 131.656872 | True |
| RAND_B_20_0d4f6b | B | balanced | 0.270957 | 0.054575 | 0.198086 | 115.633706 | True |
| RAND_B_21_25dc76 | B | balanced_subsample | 0.270226 | 0.053538 | 0.177320 | 129.010506 | True |
| RAND_B_22_ee79ad | B | unweighted | 0.267654 | 0.049944 | 0.125972 | 105.460471 | True |
| RAND_B_05_f867de | B | balanced | 0.266059 | 0.047389 | 0.175813 | 226.379283 | True |
| RAND_B_07_afeadf | B | unweighted | 0.266033 | 0.050444 | 0.125532 | 98.982608 | True |
