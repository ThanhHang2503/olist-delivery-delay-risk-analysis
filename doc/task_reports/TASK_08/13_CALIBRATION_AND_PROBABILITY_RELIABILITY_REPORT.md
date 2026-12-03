# 13_CALIBRATION_AND_PROBABILITY_RELIABILITY_REPORT — CALIBRATION VÀ ĐỘ TIN CẬY XÁC SUẤT TRÊN TEST

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Bảng Brier Score, Abs Calibration Gap & ECE (10-Bin)

| Model_ID | Model_Family | Feature_Set | Training_Stage | Is_Locked_Main_Model | Test_Prevalence | Mean_Pred_Probability | Abs_Calibration_Gap | Test_Brier_Score | ECE_10Bin |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dummy_prior | DUMMY_BASELINE | A_B_INVARIANT | BASELINE | False | 0.095830 | 0.135746 | 0.039916 | 0.088240 | 0.039916 |
| logistic_regression_a_before_tuning | logistic_regression | A | BEFORE_TUNING | False | 0.095830 | 0.094488 | 0.001342 | 0.085071 | 0.019509 |
| decision_tree_a_before_tuning | decision_tree | A | BEFORE_TUNING | False | 0.095830 | 0.160116 | 0.064286 | 0.220521 | 0.220521 |
| random_forest_a_before_tuning | random_forest | A | BEFORE_TUNING | False | 0.095830 | 0.150936 | 0.055107 | 0.089670 | 0.055514 |
| lightgbm_a_before_tuning | lightgbm | A | BEFORE_TUNING | False | 0.095830 | 0.105718 | 0.009888 | 0.086188 | 0.020865 |
| logistic_regression_b_before_tuning | logistic_regression | B | BEFORE_TUNING | False | 0.095830 | 0.116438 | 0.020609 | 0.089863 | 0.035428 |
| decision_tree_b_before_tuning | decision_tree | B | BEFORE_TUNING | False | 0.095830 | 0.290805 | 0.194976 | 0.330464 | 0.330464 |
| random_forest_b_before_tuning | random_forest | B | BEFORE_TUNING | False | 0.095830 | 0.213745 | 0.117916 | 0.101439 | 0.117972 |
| lightgbm_b_before_tuning | lightgbm | B | BEFORE_TUNING | False | 0.095830 | 0.093823 | 0.002006 | 0.088166 | 0.039385 |
| logistic_regression_a_after_tuning | logistic_regression | A | AFTER_TUNING | False | 0.095830 | 0.097006 | 0.001176 | 0.084891 | 0.013508 |
| logistic_regression_b_after_tuning | logistic_regression | B | AFTER_TUNING | False | 0.095830 | 0.128595 | 0.032766 | 0.089507 | 0.032766 |
| decision_tree_a_after_tuning | decision_tree | A | AFTER_TUNING | False | 0.095830 | 0.413505 | 0.317675 | 0.193958 | 0.321345 |
| decision_tree_b_after_tuning | decision_tree | B | AFTER_TUNING | False | 0.095830 | 0.474922 | 0.379093 | 0.244216 | 0.379093 |
| random_forest_a_after_tuning | random_forest | A | AFTER_TUNING | True | 0.095830 | 0.123527 | 0.027697 | 0.085264 | 0.029655 |
| random_forest_b_after_tuning | random_forest | B | AFTER_TUNING | False | 0.095830 | 0.151885 | 0.056056 | 0.089438 | 0.056201 |
| lightgbm_a_after_tuning | lightgbm | A | AFTER_TUNING | False | 0.095830 | 0.104990 | 0.009160 | 0.084750 | 0.012071 |
| lightgbm_b_after_tuning | lightgbm | B | AFTER_TUNING | False | 0.095830 | 0.361118 | 0.265288 | 0.170748 | 0.265288 |
| exp02_ablation_rf_b1 | random_forest | B1 | CONTROLLED_ABLATION | False | 0.095830 | 0.137223 | 0.041394 | 0.086713 | 0.042645 |
| exp02_ablation_rf_b2 | random_forest | B2 | CONTROLLED_ABLATION | False | 0.095830 | 0.141001 | 0.045171 | 0.088008 | 0.045358 |

## 10 Bins Reliability của Main Model trên Test

| Bin_Index | Bin_Range | Sample_Count | Positive_Count | Mean_Predicted_Prob | Observed_Positive_Fraction | Abs_Gap |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | [0.0, 0.1) | 4766 | 374 | 0.090162 | 0.078473 | 0.011689 |
| 1 | [0.1, 0.2) | 8661 | 786 | 0.129032 | 0.090752 | 0.038280 |
| 2 | [0.2, 0.3) | 512 | 99 | 0.230696 | 0.193359 | 0.037336 |
| 3 | [0.3, 0.4) | 192 | 80 | 0.356169 | 0.416667 | 0.060498 |
| 4 | [0.4, 0.5) | 40 | 19 | 0.418560 | 0.475000 | 0.056440 |
