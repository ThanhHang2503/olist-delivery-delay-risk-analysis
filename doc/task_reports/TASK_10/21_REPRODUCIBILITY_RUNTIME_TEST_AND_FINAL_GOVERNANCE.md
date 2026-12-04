# 21_REPRODUCIBILITY_RUNTIME_TEST_AND_FINAL_GOVERNANCE — TÁI LẬP, RUNTIME, PEAK RSS, PYTEST & TEST GOVERNANCE

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

## Runtime & Peak RSS từng Stage TASK 10

| Stage | Duration_Sec | RSS_MB | Status | Peak_RSS_MB_Overall | Total_Runtime_Sec |
| --- | --- | --- | --- | --- | --- |
| preflight | 0.000000 | 107.200000 | RESUMED_EXISTING | 564.070000 | 47.682800 |
| benchmark | 371.127800 | 436.540000 | RESUMED_EXISTING | 564.070000 | 47.682800 |
| feature-mapping | 0.000000 | 109.000000 | RESUMED_EXISTING | 564.070000 | 47.682800 |
| global-shap | 0.000000 | 109.000000 | RESUMED_EXISTING | 564.070000 | 47.682800 |
| native-importance | 0.000000 | 109.000000 | RESUMED_EXISTING | 564.070000 | 47.682800 |
| permutation | 0.000000 | 109.000000 | RESUMED_EXISTING | 564.070000 | 47.682800 |
| importance-comparison | 0.000000 | 109.000000 | RESUMED_EXISTING | 564.070000 | 47.682800 |
| local-shap | 0.000000 | 109.000000 | RESUMED_EXISTING | 564.070000 | 47.682800 |
| stability | 0.000000 | 109.000000 | RESUMED_EXISTING | 564.070000 | 47.682800 |
| whatif-explanation | 15.492500 | 445.380000 | COMPLETED | 564.070000 | 47.682800 |
| business-insights | 0.573400 | 446.310000 | COMPLETED | 564.070000 | 47.682800 |
| dashboard-handoff | 0.129200 | 446.320000 | COMPLETED | 564.070000 | 47.682800 |
| figures | 23.575500 | 298.760000 | COMPLETED | 564.070000 | 47.682800 |
| service-benchmark | 6.053800 | 563.530000 | COMPLETED | 564.070000 | 47.682800 |
| verify | 1.806600 | 564.070000 | COMPLETED | 564.070000 | 47.682800 |

## Test Access Audit (`TEST_ACCESS_LOG.csv`)

| Access_Date | Task_ID | Dataset_Version | Access_Purpose | Access_Type | Authorized_Scope | Result | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-03 | TASK_05 | Olist_v2_FE_v1 | Determine deterministic Test order_id membership & T1 lower boundary ONLY (no target/feature analysis) | METADATA_BOUNDARY_ONLY | order_id membership, prediction_timestamp lower bound, SHA-256 hash | ALLOWED_TEST_LOCKED | Nominal Test count=14171; metrics/tuning/threshold untouched |
| 2026-12-03 | TASK_06 | Olist_v2_FE_v1 | Verify nominal Test Lock timestamp boundary only (no Test features/target read) | READ_METADATA_ONLY_TEST_LOCKED | split_registry nominal_split and prediction_timestamp ONLY | ALLOWED_TEST_LOCK_VERIFIED | Verified max(Val)=2018-06-19 08:36:58 < min(Test)=2018-06-19 08:56:46; Nominal Test rows=14171 remained strictly locked. |
| 2026-12-03 | TASK_06 | Olist_v2_FE_v1 | Load Train+Validation data (Feature Set A) | READ_EXCLUDING_TEST | Train & Validation ONLY (Test Excluded) | ALLOWED_TEST_EXCLUDED | Enforced allow_test=False per test_access_policy.yaml |
| 2026-12-03 | TASK_06 | Olist_v2_FE_v1 | Load Train+Validation data (Feature Set B) | READ_EXCLUDING_TEST | Train & Validation ONLY (Test Excluded) | ALLOWED_TEST_EXCLUDED | Enforced allow_test=False per test_access_policy.yaml |
| 2026-12-03 | TASK_07 | Olist_v2_FE_v1 | TASK 07 Preflight & Input Revalidation boundary timestamp audit only (zero Test features/targets read) | READ_METADATA_ONLY_TEST_LOCKED | split_registry nominal_split and prediction_timestamp ONLY | ALLOWED_TEST_LOCK_VERIFIED | Verified max(Val)=2018-06-19 08:36:58 < min(Test)=2018-06-19 08:56:46; Test rows=14171 locked. |
| 2026-12-04 | TASK_07 | Olist_v2_FE_v1 | Load Train+Validation data (Feature Set A) | READ_EXCLUDING_TEST | Train & Validation ONLY (Test Excluded) | ALLOWED_TEST_EXCLUDED | Enforced allow_test=False per test_access_policy.yaml |
| 2026-12-04 | TASK_07 | Olist_v2_FE_v1 | Load Train+Validation data (Feature Set B) | READ_EXCLUDING_TEST | Train & Validation ONLY (Test Excluded) | ALLOWED_TEST_EXCLUDED | Enforced allow_test=False per test_access_policy.yaml |
| 2026-12-04 | TASK_08 | Olist_v2_FE_v1 | Load Train+Validation data (Feature Set B) | READ_EXCLUDING_TEST | Train & Validation ONLY (Test Excluded) | ALLOWED_TEST_EXCLUDED | Enforced allow_test=False per test_access_policy.yaml |
| 2026-12-04 | TASK_08 | Olist_v2_FE_v1 | Load Train+Validation data (Feature Set A) | READ_EXCLUDING_TEST | Train & Validation ONLY (Test Excluded) | ALLOWED_TEST_EXCLUDED | Enforced allow_test=False per test_access_policy.yaml |
| 2026-12-04 | TASK_08 | Olist_v2_FE_v1 | Stage A Controlled Test Unlock: Read locked Test feature columns ONLY for frozen prediction generation (no y_true read) | AUTHORIZED_TEST_READ | Nominal Test (14,171 orders) features ONLY | ALLOWED_TEST_UNLOCKED_FEATURES_ONLY | Pre-Test Gate PASS verified; feature read timestamp=2026-12-04T02:06:20 |
| 2026-12-04 | TASK_08 | Olist_v2_FE_v1 | Stage B Controlled Test Target Read: Join y_true against frozen Test predictions ONLY for locked evaluation metrics | AUTHORIZED_TEST_READ | Nominal Test (14,171 orders) y_true ONLY post-prediction freeze | ALLOWED_TEST_TARGET_EVALUATION | All 19 frozen prediction files verified on disk; target read timestamp=2026-12-04T02:06:31 |
| 2026-12-04 | TASK_09 | Olist_v2_FE_v1 | Analyze frozen Test predictions, error population, sensitivity (snapshot/frozen history) & 2,000-rep Bootstrap using pre-unlocked Test artifacts | AUTHORIZED_LOCKED_TEST_ANALYSIS | Frozen Test predictions (14,171) + Test features/metadata ONLY (NO fit/tuning/threshold change) | ALLOWED_POST_LOCK_ANALYSIS_ONLY | Verified Main Model SHA-256 & Threshold unchanged; EXP-PROP-02 pre-registered conclusions preserved |
| 2026-12-04 | TASK_10 | Olist_v2_FE_v1 | Run post-lock TreeSHAP Global/Local/Stability/What-if & Permutation AP diagnostics on pre-unlocked Test (NO fit/tuning/threshold change) | AUTHORIZED_LOCKED_TEST_ANALYSIS | Locked Main Model A (66 features) + Test predictions/features ONLY | ALLOWED_POST_LOCK_EXPLAINABILITY_ONLY | Test opened at TASK 08; Test SHAP/Permutation classified POST_HOC_EXPLORATORY; Main Model SHA-256 & threshold preserved |

- **Pytest Full Regression:** `97 passed in 168.78s (tests/test_project_foundation.py .. tests/test_task10_explainability.py; 0 failed, 0 skipped)`
- **Pip Check:** `No broken requirements found.`
- **Git Baseline:** Branch `main`, `HEAD = 20bbe40bbd67dabefb37c7a9a393d0a85d71f0c4` (không commit TASK 10).
