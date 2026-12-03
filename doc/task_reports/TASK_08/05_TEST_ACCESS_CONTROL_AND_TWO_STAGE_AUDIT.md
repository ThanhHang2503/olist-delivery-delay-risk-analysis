# 05_TEST_ACCESS_CONTROL_AND_TWO_STAGE_AUDIT — NHẬT KÝ MỞ KHÓA TEST CÓ KIỂM SOÁT 2 PHA

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Toàn bộ bản ghi `doc/logs/TEST_ACCESS_LOG.csv`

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

- Pha Stage A chỉ đọc features để đóng băng prediction (`19/19` pipelines); Pha Stage B chỉ đọc `y_true` sau khi kiểm tra đủ `19` tệp frozen Test predictions.
