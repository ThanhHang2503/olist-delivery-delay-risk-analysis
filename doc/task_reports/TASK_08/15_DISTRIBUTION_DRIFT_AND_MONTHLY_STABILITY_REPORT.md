# 15_DISTRIBUTION_DRIFT_AND_MONTHLY_STABILITY_REPORT — BIẾN ĐỘNG PHÂN PHỐI (PSI) & ỔN ĐỊNH THEO THÁNG TEST

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Target Prevalence Shift & Score PSI (`Effective Validation` → `Nominal Test`)

| Model_ID | Is_Locked_Main_Model | Val_Prevalence | Test_Prevalence | Prevalence_Shift_Test_Minus_Val | Val_Score_Mean | Test_Score_Mean | Score_Mean_Shift | Val_Score_P90 | Test_Score_P90 | Score_PSI_Val_to_Test | PSI_Drift_Band |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dummy_prior | False | 0.108997 | 0.095830 | -0.013167 | 0.135746 | 0.135746 | 0.000000 | 0.135746 | 0.135746 | 0.000000 | STABLE (<0.10) |
| logistic_regression_a_before_tuning | False | 0.108997 | 0.095830 | -0.013167 | 0.123547 | 0.094488 | -0.029059 | 0.189248 | 0.142611 | 0.490936 | HIGH (>=0.25) |
| decision_tree_a_before_tuning | False | 0.108997 | 0.095830 | -0.013167 | 0.157007 | 0.160116 | 0.003109 | 1.000000 | 1.000000 | 0.000072 | STABLE (<0.10) |
| random_forest_a_before_tuning | False | 0.108997 | 0.095830 | -0.013167 | 0.148663 | 0.150936 | 0.002273 | 0.245000 | 0.240000 | 0.017588 | STABLE (<0.10) |
| lightgbm_a_before_tuning | False | 0.108997 | 0.095830 | -0.013167 | 0.114678 | 0.105718 | -0.008961 | 0.193151 | 0.179527 | 0.039157 | STABLE (<0.10) |
| logistic_regression_b_before_tuning | False | 0.108997 | 0.095830 | -0.013167 | 0.154599 | 0.116438 | -0.038161 | 0.309973 | 0.224294 | 0.434111 | HIGH (>=0.25) |
| decision_tree_b_before_tuning | False | 0.108997 | 0.095830 | -0.013167 | 0.387630 | 0.290805 | -0.096825 | 1.000000 | 1.000000 | 0.042040 | STABLE (<0.10) |
| random_forest_b_before_tuning | False | 0.108997 | 0.095830 | -0.013167 | 0.198524 | 0.213745 | 0.015221 | 0.310000 | 0.315000 | 0.083274 | STABLE (<0.10) |
| lightgbm_b_before_tuning | False | 0.108997 | 0.095830 | -0.013167 | 0.093431 | 0.093823 | 0.000392 | 0.201394 | 0.187606 | 0.103804 | MODERATE (0.10-0.25) |
| logistic_regression_a_after_tuning | False | 0.108997 | 0.095830 | -0.013167 | 0.124707 | 0.097006 | -0.027701 | 0.182562 | 0.138054 | 0.613749 | HIGH (>=0.25) |
| logistic_regression_b_after_tuning | False | 0.108997 | 0.095830 | -0.013167 | 0.164218 | 0.128595 | -0.035622 | 0.304224 | 0.235500 | 0.407067 | HIGH (>=0.25) |
| decision_tree_a_after_tuning | False | 0.108997 | 0.095830 | -0.013167 | 0.427983 | 0.413505 | -0.014478 | 0.556471 | 0.528465 | 0.563659 | HIGH (>=0.25) |
| decision_tree_b_after_tuning | False | 0.108997 | 0.095830 | -0.013167 | 0.479972 | 0.474922 | -0.005050 | 0.610063 | 0.610063 | 0.005502 | STABLE (<0.10) |
| random_forest_a_after_tuning | True | 0.108997 | 0.095830 | -0.013167 | 0.128354 | 0.123527 | -0.004827 | 0.177850 | 0.169373 | 0.020315 | STABLE (<0.10) |
| random_forest_b_after_tuning | False | 0.108997 | 0.095830 | -0.013167 | 0.154657 | 0.151885 | -0.002772 | 0.248317 | 0.234522 | 0.046539 | STABLE (<0.10) |
| lightgbm_a_after_tuning | False | 0.108997 | 0.095830 | -0.013167 | 0.115810 | 0.104990 | -0.010820 | 0.177519 | 0.156550 | 0.066918 | STABLE (<0.10) |
| lightgbm_b_after_tuning | False | 0.108997 | 0.095830 | -0.013167 | 0.369053 | 0.361118 | -0.007935 | 0.601059 | 0.563087 | 0.067114 | STABLE (<0.10) |

## Ổn định theo tháng của Main Model trên Test

| Year_Month | N_Orders | Positive_Count | Prevalence | Mean_Score | Alert_Rate_OptF1 | AP | ROC_AUC | Brier_Score | Precision_OptF1 | Recall_OptF1 | F1_OptF1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018-06 | 2350 | 214 | 0.091064 | 0.123981 | 0.150213 | 0.183695 | 0.609577 | 0.081260 | 0.175637 | 0.289720 | 0.218695 |
| 2018-07 | 5452 | 531 | 0.097395 | 0.126297 | 0.175165 | 0.146082 | 0.572318 | 0.087791 | 0.159162 | 0.286252 | 0.204576 |
| 2018-08 | 6369 | 613 | 0.096247 | 0.120988 | 0.124038 | 0.198763 | 0.588582 | 0.084577 | 0.202532 | 0.261011 | 0.228083 |
