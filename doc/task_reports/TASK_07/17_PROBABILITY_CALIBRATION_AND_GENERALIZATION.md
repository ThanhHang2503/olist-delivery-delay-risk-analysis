# 17 — CHẤT LƯỢNG XÁC SUẤT, CALIBRATION & TỔNG QUÁT HÓA

- Các mô hình `unweighted` (`Random Forest A/B`, `Logistic Regression A`, `LightGBM A`) cho `Brier Score` tốt hơn Dummy (`0.093451–0.096548` vs `0.097832`) và `Abs_Calibration_Gap` thấp; ngược lại nhóm `class_weight='balanced'` (`LightGBM B`, `DT A/B`) có `Brier Score` tăng cao (`0.1788–0.2433`) do xác suất bị khuếch đại.

## Chất lượng xác suất trên Effective Validation

| Model_ID | Model_Family | Feature_Set | Training_Stage | Weighting_Mode | Val_AP | Val_ROC_AUC | Val_Brier_Score | Val_Log_Loss | Mean_Predicted_Prob | Observed_Prevalence | Abs_Calibration_Gap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| logistic_regression_a_before_tuning | logistic_regression | A | BEFORE_TUNING | unweighted | 0.198707 | 0.626315 | 0.094503 | 0.333498 | 0.123547 | 0.108997 | 0.014550 |
| decision_tree_a_before_tuning | decision_tree | A | BEFORE_TUNING | unweighted | 0.118742 | 0.535706 | 0.217907 | 7.526333 | 0.157007 | 0.108997 | 0.048010 |
| random_forest_a_before_tuning | random_forest | A | BEFORE_TUNING | unweighted | 0.193458 | 0.612869 | 0.096731 | 0.342399 | 0.148663 | 0.108997 | 0.039667 |
| lightgbm_a_before_tuning | lightgbm | A | BEFORE_TUNING | unweighted | 0.183135 | 0.604050 | 0.095334 | 0.336998 | 0.114678 | 0.108997 | 0.005682 |
| logistic_regression_b_before_tuning | logistic_regression | B | BEFORE_TUNING | unweighted | 0.187082 | 0.630241 | 0.100254 | 0.347843 | 0.154599 | 0.108997 | 0.045602 |
| decision_tree_b_before_tuning | decision_tree | B | BEFORE_TUNING | unweighted | 0.108449 | 0.497144 | 0.413235 | 14.272918 | 0.387630 | 0.108997 | 0.278633 |
| random_forest_b_before_tuning | random_forest | B | BEFORE_TUNING | unweighted | 0.194338 | 0.619178 | 0.103876 | 0.364933 | 0.198524 | 0.108997 | 0.089528 |
| lightgbm_b_before_tuning | lightgbm | B | BEFORE_TUNING | unweighted | 0.161495 | 0.574947 | 0.099279 | 0.377011 | 0.093431 | 0.108997 | 0.015565 |
| logistic_regression_a_after_tuning | logistic_regression | A | AFTER_TUNING | unweighted | 0.200259 | 0.625466 | 0.094367 | 0.333243 | 0.124707 | 0.108997 | 0.015710 |
| logistic_regression_b_after_tuning | logistic_regression | B | AFTER_TUNING | unweighted | 0.190111 | 0.629376 | 0.100117 | 0.348918 | 0.164218 | 0.108997 | 0.055221 |
| decision_tree_a_after_tuning | decision_tree | A | AFTER_TUNING | balanced | 0.160561 | 0.573358 | 0.207948 | 0.716503 | 0.427983 | 0.108997 | 0.318986 |
| decision_tree_b_after_tuning | decision_tree | B | AFTER_TUNING | balanced | 0.172127 | 0.609480 | 0.243271 | 0.684307 | 0.479972 | 0.108997 | 0.370975 |
| random_forest_a_after_tuning | random_forest | A | AFTER_TUNING | unweighted | 0.216009 | 0.626193 | 0.093723 | 0.332147 | 0.128354 | 0.108997 | 0.019358 |
| random_forest_b_after_tuning | random_forest | B | AFTER_TUNING | unweighted | 0.207890 | 0.623191 | 0.096548 | 0.341867 | 0.154657 | 0.108997 | 0.045661 |
| lightgbm_a_after_tuning | lightgbm | A | AFTER_TUNING | unweighted | 0.207837 | 0.628170 | 0.093451 | 0.330245 | 0.115810 | 0.108997 | 0.006814 |
| lightgbm_b_after_tuning | lightgbm | B | AFTER_TUNING | balanced | 0.203308 | 0.617026 | 0.178831 | 0.536572 | 0.369053 | 0.108997 | 0.260056 |

## Train – CV – Validation Gap Analysis

| Model_ID | Train_AP | CV_Mean_AP | Val_AP | Train_Minus_Val_AP | CV_Minus_Val_AP | Val_AP_Lift_Over_Prev |
| --- | --- | --- | --- | --- | --- | --- |
| logistic_regression_a_before_tuning | 0.260264 | 0.257383 | 0.198707 | 0.061557 | 0.058676 | 0.089711 |
| decision_tree_a_before_tuning | 1.000000 | 0.159073 | 0.118742 | 0.881258 | 0.040331 | 0.009746 |
| random_forest_a_before_tuning | 1.000000 | 0.242264 | 0.193458 | 0.806542 | 0.048806 | 0.084461 |
| lightgbm_a_before_tuning | 0.676040 | 0.233994 | 0.183135 | 0.492905 | 0.050859 | 0.074138 |
| logistic_regression_b_before_tuning | 0.269718 | 0.258412 | 0.187082 | 0.082636 | 0.071330 | 0.078085 |
| decision_tree_b_before_tuning | 1.000000 | 0.157386 | 0.108449 | 0.891551 | 0.048937 | -0.000548 |
| random_forest_b_before_tuning | 1.000000 | 0.227975 | 0.194338 | 0.805662 | 0.033636 | 0.085342 |
| lightgbm_b_before_tuning | 0.721091 | 0.231833 | 0.161495 | 0.559597 | 0.070338 | 0.052498 |
| logistic_regression_a_after_tuning | 0.256937 | 0.270124 | 0.200259 | 0.056677 | 0.069865 | 0.091263 |
| logistic_regression_b_after_tuning | 0.263968 | 0.270337 | 0.190111 | 0.073857 | 0.080226 | 0.081114 |
| decision_tree_a_after_tuning | 0.288317 | 0.221618 | 0.160561 | 0.127756 | 0.061057 | 0.051565 |
| decision_tree_b_after_tuning | 0.239153 | 0.235517 | 0.172127 | 0.067026 | 0.063390 | 0.063130 |
| random_forest_a_after_tuning | 0.397488 | 0.265878 | 0.216009 | 0.181480 | 0.049870 | 0.107012 |
| random_forest_b_after_tuning | 0.471331 | 0.273981 | 0.207890 | 0.263441 | 0.066091 | 0.098894 |
| lightgbm_a_after_tuning | 0.441121 | 0.255795 | 0.207837 | 0.233284 | 0.047958 | 0.098841 |
| lightgbm_b_after_tuning | 0.440335 | 0.261812 | 0.203308 | 0.237027 | 0.058504 | 0.094312 |
