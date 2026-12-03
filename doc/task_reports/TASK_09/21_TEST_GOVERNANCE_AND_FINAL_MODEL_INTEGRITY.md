# 21_TEST_GOVERNANCE_AND_FINAL_MODEL_INTEGRITY — QUẢN TRỊ TEST ACCESS, CONFIRMATORY VS EXPLORATORY & GIT AUDIT

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## Phân tách Epistemic Status (`PRE_REGISTERED_CONFIRMATORY` vs `POST_HOC_EXPLORATORY`)

| Analysis_Item | Epistemic_Status | Locked_Specification | Scope_And_Limitations |
| --- | --- | --- | --- |
| EXP_PROP_02_Primary_Contrast_B3_vs_A | PRE_REGISTERED_CONFIRMATORY | Controlled Ablation A vs B3, AP primary, Delta_AP >= 0.005, 2,000 paired day-cluster bootstrap (seed=42, CI 95%) | EXP_02_FINAL_PRE_TEST_PROTOCOL mentions 'theo ngày' + Holm-Bonferroni; DEC-043 explicitly specifies resampling by prediction_date (day-cluster) and percentile CI. |
| EXP_PROP_02_Secondary_Contrasts_B1_B2 | PRE_REGISTERED_CONFIRMATORY | B1-A, B2-A, B3-B1, B3-B2 marginal 95% CIs + Holm check note | Marginal CIs reported distinctly from family-wise claims. |
| EXP_PROP_02_7_Historical_Segments | PRE_REGISTERED_DESCRIPTIVE | Seller Cold/Thin/Sufficient, Route Cold/Thin/Sufficient, Mixed Cold-Start | Point estimates primary; exploratory CIs tagged clearly. |
| Main_Model_FP_FN_Segment_Taxonomy | PRE_REGISTERED_DESCRIPTIVE | State, route, seasonality, est_lead_time, multi-seller, missing distance/weight + delay retrospective | Min sample rule n>=30 (sensitivity 50/100) carried from DEC-015. |
| Cost_Sensitive_Pre_Registered_2_3_5 | PRE_REGISTERED_DESCRIPTIVE | FN:FP = 2:1, 3:1, 5:1 | Equal 1:1, 10:1, 20:1 added as POST_HOC_EXPLORATORY. |
| Review_Conflict_96_Sensitivity | PRE_REGISTERED_DESCRIPTIVE | 96 total conflict orders slice inspection on Test | Checks how many conflict orders fall in Test. |
| Rolling_vs_Frozen_History_Sensitivity | PRE_REGISTERED_DESCRIPTIVE | Freeze history cutoff at end of Validation (2018-06-19 08:36:58) vs Rolling As-of | Model A verified invariant; Model B3/B1/B2 tested with frozen feature recomputation. |
| Threshold_Full_Sweep_000_100_Step001 | POST_HOC_EXPLORATORY | 0.00..1.00 step 0.01 + locked 0.15476736 + 0.50 | Strictly ANALYSIS_ONLY_NOT_FOR_THRESHOLD_SELECTION. |
| Capacity_TopK_1_to_30pct | POST_HOC_EXPLORATORY | Top 1%, 5%, 10%, 15%, 20%, 30% Precision@K / Recall@K / Lift@K | Descriptive workload capacity benchmark only. |
| Moving_Block_Bootstrap_7d | POST_HOC_EXPLORATORY | Moving block length = 7 consecutive days, 2,000 replicates | Distinguished cleanly from DEC-043 paired day-cluster bootstrap. |
| WhatIf_Valid_T1_Scenarios | POST_HOC_EXPLORATORY | Representative cases via structured payload builder | Descriptive sensitivity only; non-causal. |

## Bản ghi `TEST_ACCESS_LOG.csv`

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

## Trạng thái Git & Lock cuối TASK 09
- `.git/HEAD`: `ref: refs/heads/main`
- `.git/logs/HEAD`: `False`
- `Main Model SHA-256`: `8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c` (khớp `100%` trước & sau TASK 09)
- `Threshold`: `0.1547673640213468` (bất biến).
