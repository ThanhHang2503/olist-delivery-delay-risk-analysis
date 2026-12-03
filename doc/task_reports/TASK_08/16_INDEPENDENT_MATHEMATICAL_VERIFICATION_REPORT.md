# 16_INDEPENDENT_MATHEMATICAL_VERIFICATION_REPORT — KIỂM CHỨNG TOÁN HỌC ĐỘC LẬP TRÊN TEST

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Kiểm chứng độc lập (`19/19` pipelines, `Max_Abs_Diff < 1e-12`)

| Model_ID | AP_Evaluator | AP_Step_Integral | F1_Evaluator | F1_Formula | Brier_Evaluator | Brier_Formula | Max_Abs_Verification_Diff | Verification_Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dummy_prior | 0.095830 | 0.095830 | 0.174899 | 0.174899 | 0.088240 | 0.088240 | 0.000000 | PASS |
| logistic_regression_a_before_tuning | 0.161861 | 0.161861 | 0.191994 | 0.191994 | 0.085071 | 0.085071 | 0.000000 | PASS |
| decision_tree_a_before_tuning | 0.098564 | 0.098564 | 0.174899 | 0.174899 | 0.220521 | 0.220521 | 0.000000 | PASS |
| random_forest_a_before_tuning | 0.156169 | 0.156169 | 0.194329 | 0.194329 | 0.089670 | 0.089670 | 0.000000 | PASS |
| lightgbm_a_before_tuning | 0.156036 | 0.156036 | 0.196852 | 0.196852 | 0.086188 | 0.086188 | 0.000000 | PASS |
| logistic_regression_b_before_tuning | 0.145234 | 0.145234 | 0.187559 | 0.187559 | 0.089863 | 0.089863 | 0.000000 | PASS |
| decision_tree_b_before_tuning | 0.096049 | 0.096049 | 0.174899 | 0.174899 | 0.330464 | 0.330464 | 0.000000 | PASS |
| random_forest_b_before_tuning | 0.153685 | 0.153685 | 0.195057 | 0.195057 | 0.101439 | 0.101439 | 0.000000 | PASS |
| lightgbm_b_before_tuning | 0.144443 | 0.144443 | 0.192628 | 0.192628 | 0.088166 | 0.088166 | 0.000000 | PASS |
| logistic_regression_a_after_tuning | 0.162265 | 0.162265 | 0.185908 | 0.185908 | 0.084891 | 0.084891 | 0.000000 | PASS |
| logistic_regression_b_after_tuning | 0.149027 | 0.149027 | 0.181930 | 0.181930 | 0.089507 | 0.089507 | 0.000000 | PASS |
| decision_tree_a_after_tuning | 0.139574 | 0.139574 | 0.199619 | 0.199619 | 0.193958 | 0.193958 | 0.000000 | PASS |
| decision_tree_b_after_tuning | 0.130767 | 0.130767 | 0.198178 | 0.198178 | 0.244216 | 0.244216 | 0.000000 | PASS |
| random_forest_a_after_tuning | 0.171554 | 0.171554 | 0.216435 | 0.216435 | 0.085264 | 0.085264 | 0.000000 | PASS |
| random_forest_b_after_tuning | 0.159390 | 0.159390 | 0.199304 | 0.199304 | 0.089438 | 0.089438 | 0.000000 | PASS |
| lightgbm_a_after_tuning | 0.167094 | 0.167094 | 0.209746 | 0.209746 | 0.084750 | 0.084750 | 0.000000 | PASS |
| lightgbm_b_after_tuning | 0.164005 | 0.164005 | 0.215170 | 0.215170 | 0.170748 | 0.170748 | 0.000000 | PASS |
| exp02_ablation_rf_b1 | 0.165841 | 0.165841 | 0.203886 | 0.203886 | 0.086713 | 0.086713 | 0.000000 | PASS |
| exp02_ablation_rf_b2 | 0.159567 | 0.159567 | 0.194021 | 0.194021 | 0.088008 | 0.088008 | 0.000000 | PASS |
