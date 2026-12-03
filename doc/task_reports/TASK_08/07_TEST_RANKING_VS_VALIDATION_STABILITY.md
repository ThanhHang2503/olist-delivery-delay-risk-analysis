# 07_TEST_RANKING_VS_VALIDATION_STABILITY — ĐỐI CHIẾU THỨ TỰ VALIDATION VS TEST

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Bảng đối chiếu hạng Validation vs Test

| Model_ID | Feature_Set | Training_Stage | Is_Locked_Main_Model | Val_AP | Test_AP | Val_Minus_Test_AP | Val_ROC_AUC | Test_ROC_AUC | Val_F1_Opt | Test_F1_Opt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dummy_prior | A_B_INVARIANT | BASELINE | False | 0.108997 | 0.095830 | 0.013167 | 0.500000 | 0.500000 | 0.196568 | 0.174899 |
| logistic_regression_a_before_tuning | A | BEFORE_TUNING | False | 0.198707 | 0.161861 | 0.036846 | 0.626315 | 0.583086 | 0.258099 | 0.191994 |
| decision_tree_a_before_tuning | A | BEFORE_TUNING | False | 0.118742 | 0.098564 | 0.020179 | 0.535706 | 0.513667 | 0.196568 | 0.174899 |
| random_forest_a_before_tuning | A | BEFORE_TUNING | False | 0.193458 | 0.156169 | 0.037289 | 0.612869 | 0.581255 | 0.242155 | 0.194329 |
| lightgbm_a_before_tuning | A | BEFORE_TUNING | False | 0.183135 | 0.156036 | 0.027099 | 0.604050 | 0.587881 | 0.240602 | 0.196852 |
| logistic_regression_b_before_tuning | B | BEFORE_TUNING | False | 0.187082 | 0.145234 | 0.041848 | 0.630241 | 0.581488 | 0.257653 | 0.187559 |
| decision_tree_b_before_tuning | B | BEFORE_TUNING | False | 0.108449 | 0.096049 | 0.012400 | 0.497144 | 0.501257 | 0.196568 | 0.174899 |
| random_forest_b_before_tuning | B | BEFORE_TUNING | False | 0.194338 | 0.153685 | 0.040653 | 0.619178 | 0.583134 | 0.251737 | 0.195057 |
| lightgbm_b_before_tuning | B | BEFORE_TUNING | False | 0.161495 | 0.144443 | 0.017052 | 0.574947 | 0.570385 | 0.220556 | 0.192628 |
| logistic_regression_a_after_tuning | A | AFTER_TUNING | False | 0.200259 | 0.162265 | 0.037994 | 0.625466 | 0.586889 | 0.256352 | 0.185908 |
| logistic_regression_b_after_tuning | B | AFTER_TUNING | False | 0.190111 | 0.149027 | 0.041084 | 0.629376 | 0.587776 | 0.260583 | 0.181930 |
| decision_tree_a_after_tuning | A | AFTER_TUNING | False | 0.160561 | 0.139574 | 0.020988 | 0.573358 | 0.562786 | 0.225184 | 0.199619 |
| decision_tree_b_after_tuning | B | AFTER_TUNING | False | 0.172127 | 0.130767 | 0.041360 | 0.609480 | 0.561337 | 0.253555 | 0.198178 |
| random_forest_a_after_tuning | A | AFTER_TUNING | True | 0.216009 | 0.171554 | 0.044455 | 0.626193 | 0.585716 | 0.263716 | 0.216435 |
| random_forest_b_after_tuning | B | AFTER_TUNING | False | 0.207890 | 0.159390 | 0.048500 | 0.623191 | 0.574508 | 0.254446 | 0.199304 |
| lightgbm_a_after_tuning | A | AFTER_TUNING | False | 0.207837 | 0.167094 | 0.040744 | 0.628170 | 0.590328 | 0.265033 | 0.209746 |
| lightgbm_b_after_tuning | B | AFTER_TUNING | False | 0.203308 | 0.164005 | 0.039303 | 0.617026 | 0.582268 | 0.258378 | 0.215170 |
