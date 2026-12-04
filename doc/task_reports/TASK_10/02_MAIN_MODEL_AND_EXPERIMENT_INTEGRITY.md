# 02_MAIN_MODEL_AND_EXPERIMENT_INTEGRITY — TOÀN VẸN MAIN MODEL, 19-PIPELINE REPLAY & CONTRACT DEC-047

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

## Kiểm toán Lock 11/11

| Audit_ID | Expected | Observed | Status | Notes |
| --- | --- | --- | --- | --- |
| LOCK_01_MAIN_MODEL_SHA256 | 8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c | 8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c | PASS | Verified at TASK TASK_09 |
| LOCK_02_MAIN_MODEL_BYTES | 21739115 | 21739115 | PASS | Verified at TASK TASK_09 |
| LOCK_03_LOCKED_THRESHOLD | 0.1547673640213468 | 0.1547673640213468 | PASS | Verified at TASK TASK_09 |
| LOCK_04_CONFIG_MODEL_ID | random_forest_a_after_tuning | random_forest_a_after_tuning | PASS | Verified at TASK TASK_09 |
| LOCK_05_CONFIG_THRESHOLD | 0.1547673640213468 | 0.1547673640213468 | PASS | Verified at TASK TASK_09 |
| LOCK_06_FEATURE_COUNT_SET_A | 66 | 66 | PASS | Verified at TASK TASK_09 |
| LOCK_07_NO_CALIBRATION | False | False | PASS | Verified at TASK TASK_09 |
| LOCK_08_RF_HYPERPARAMETERS | n_estimators=300,max_depth=16,min_samples_leaf=20,min_samples_split=10,max_features=sqrt,class_weight=None,random_state=42 | n_estimators=300,max_depth=16,min_samples_leaf=20,min_samples_split=10,max_features=sqrt,class_weight=None,random_state=42 | PASS | Verified at TASK TASK_09 |
| LOCK_09_PRE_TEST_MANIFEST_SHA | 61f94164b755b5d169e153e573ead15c14bafa853a5d0fba80dcc1f61142554c | 61f94164b755b5d169e153e573ead15c14bafa853a5d0fba80dcc1f61142554c | PASS | Verified at TASK TASK_09 |
| LOCK_10_ABLATION_SHAS_MATCH | 4/4 exact match | True | PASS | Verified at TASK TASK_09 |
| LOCK_11_ABLATION_HP_EQUALITY | A=B1=B2=B3 exact match | True | PASS | Verified at TASK TASK_09 |

## W61 Replay toàn bộ 19 Pipelines trên Test (14,171)

| Registry_Order | Model_ID | Feature_Set | Pipeline_Exists | Pipeline_SHA256_Match | Row_Count | Max_Abs_Score_Diff | Binary_Alert_Exact_Match | Order_ID_Aligned | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | dummy_prior | A_B_INVARIANT | True | True | 14171 | 0.000000 | True | True | PASS |
| 2 | logistic_regression_a_before_tuning | A | True | True | 14171 | 0.000000 | True | True | PASS |
| 3 | decision_tree_a_before_tuning | A | True | True | 14171 | 0.000000 | True | True | PASS |
| 4 | random_forest_a_before_tuning | A | True | True | 14171 | 0.000000 | True | True | PASS |
| 5 | lightgbm_a_before_tuning | A | True | True | 14171 | 0.000000 | True | True | PASS |
| 6 | logistic_regression_b_before_tuning | B | True | True | 14171 | 0.000000 | True | True | PASS |
| 7 | decision_tree_b_before_tuning | B | True | True | 14171 | 0.000000 | True | True | PASS |
| 8 | random_forest_b_before_tuning | B | True | True | 14171 | 0.000000 | True | True | PASS |
| 9 | lightgbm_b_before_tuning | B | True | True | 14171 | 0.000000 | True | True | PASS |
| 10 | logistic_regression_a_after_tuning | A | True | True | 14171 | 0.000000 | True | True | PASS |
| 11 | logistic_regression_b_after_tuning | B | True | True | 14171 | 0.000000 | True | True | PASS |
| 12 | decision_tree_a_after_tuning | A | True | True | 14171 | 0.000000 | True | True | PASS |
| 13 | decision_tree_b_after_tuning | B | True | True | 14171 | 0.000000 | True | True | PASS |
| 14 | random_forest_a_after_tuning | A | True | True | 14171 | 0.000000 | True | True | PASS |
| 15 | random_forest_b_after_tuning | B | True | True | 14171 | 0.000000 | True | True | PASS |
| 16 | lightgbm_a_after_tuning | A | True | True | 14171 | 0.000000 | True | True | PASS |
| 17 | lightgbm_b_after_tuning | B | True | True | 14171 | 0.000000 | True | True | PASS |
| 18 | exp02_ablation_rf_b1 | B1 | True | True | 14171 | 0.000000 | True | True | PASS |
| 19 | exp02_ablation_rf_b2 | B2 | True | True | 14171 | 0.000000 | True | True | PASS |

## W62 Binary Alert Policy Audit (`DEC-047`)

| Order_ID | Probability_Score | Alert | Threshold | Official_Risk_Policy | No_Risk_Band_In_Output | Exact_Threshold_Rule | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 78319eed3d0e14a32693dcb23db4c0d6 | 0.100814 | 0 | 0.154767 | BINARY_ALERT_WITH_PROBABILITY_SCORE | True | True | PASS |
| 9b3149eabe3d80fae592727f31f103dd | 0.101172 | 0 | 0.154767 | BINARY_ALERT_WITH_PROBABILITY_SCORE | True | True | PASS |
| a6cf11644446a2f66b35c06a3b61917a | 0.103064 | 0 | 0.154767 | BINARY_ALERT_WITH_PROBABILITY_SCORE | True | True | PASS |
| e34b841641aa07f65aedb6b71194a2e2 | 0.109179 | 0 | 0.154767 | BINARY_ALERT_WITH_PROBABILITY_SCORE | True | True | PASS |
