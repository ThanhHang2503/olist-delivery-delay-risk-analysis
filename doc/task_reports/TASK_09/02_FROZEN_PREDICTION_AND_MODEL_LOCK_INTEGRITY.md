# 02_FROZEN_PREDICTION_AND_MODEL_LOCK_INTEGRITY — TOÀN VẸN MAIN MODEL LOCK & FROZEN PREDICTIONS (W50/W51)

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## Model Lock Audit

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

## Pre-Test Timeline Audit (W51)

| Sequence_Order | Event | Recorded_Timestamp | Filesystem_MTime | Evidence_Source | Order_Verified |
| --- | --- | --- | --- | --- | --- |
| 1 | Main Model Selected & Locked | 2026-12-04T01:58:18 | 2026-12-04T01:58:18 | models/main_model/main_model_lock.json (locked_at) | True |
| 2 | Controlled Ablation B1/B2 Fitted & Locked | 2026-12-04T02:02:54 | 2026-12-04T02:02:54 | models/experiments/exp_prop_02/controlled_ablation_lock.json | True |
| 3 | Pre-Test Lock Manifest Sealed (.sha256) | 2026-12-04T02:06:11 | 2026-12-04T02:06:11 | doc/experiments/PRE_TEST_LOCK_MANIFEST.json | True |
| 4 | Stage A Test Features Read & Predictions Frozen | 2018-N/A -> 2026-12-04T02:06:20 | 2026-12-04T02:06:32 | doc/logs/TEST_ACCESS_LOG.csv (row 11) | True |
| 5 | Stage B Test Target Joined onto Frozen Predictions | 2026-12-04T02:06:31 | 2026-12-04T02:06:32 | doc/logs/TEST_ACCESS_LOG.csv (row 12) | True |

## Replay Parity vs Locked Models

| Model_ID | Pipeline_Path | Frozen_Prediction_Path | Replay_Max_Abs_Diff | Tolerance | Status |
| --- | --- | --- | --- | --- | --- |
| dummy_prior | models/baseline/dummy_prior.joblib | artifacts/predictions/final_evaluation/dummy_prior_test_predictions.parquet | 0.000000 | 0.000000 | PASS |
| random_forest_a_after_tuning | models/trained/random_forest/feature_set_a/after_tuning/pipeline.joblib | artifacts/predictions/final_evaluation/random_forest_a_after_tuning_test_predictions.parquet | 0.000000 | 0.000000 | PASS |
| exp02_ablation_rf_b1 | models/experiments/exp_prop_02/ablation_b1/pipeline.joblib | artifacts/predictions/final_evaluation/exp02_ablation_rf_b1_test_predictions.parquet | 0.000000 | 0.000000 | PASS |
| exp02_ablation_rf_b2 | models/experiments/exp_prop_02/ablation_b2/pipeline.joblib | artifacts/predictions/final_evaluation/exp02_ablation_rf_b2_test_predictions.parquet | 0.000000 | 0.000000 | PASS |
| random_forest_b_after_tuning | models/trained/random_forest/feature_set_b/after_tuning/pipeline.joblib | artifacts/predictions/final_evaluation/random_forest_b_after_tuning_test_predictions.parquet | 0.000000 | 0.000000 | PASS |

## Manifest 22 Frozen Artifacts

| Artifact_Role | Model_ID | Row_Count | Score_Domain_OK | Target_Alignment_OK | Pred_Threshold_Alignment_OK | Status |
| --- | --- | --- | --- | --- | --- | --- |
| FROZEN_TEST_PREDICTION (OFFICIAL_BASELINE) | dummy_prior | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CANDIDATE_EVAL_ONLY) | logistic_regression_a_before_tuning | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CANDIDATE_EVAL_ONLY) | decision_tree_a_before_tuning | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CANDIDATE_EVAL_ONLY) | random_forest_a_before_tuning | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CANDIDATE_EVAL_ONLY) | lightgbm_a_before_tuning | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CANDIDATE_EVAL_ONLY) | logistic_regression_b_before_tuning | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CANDIDATE_EVAL_ONLY) | decision_tree_b_before_tuning | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CANDIDATE_EVAL_ONLY) | random_forest_b_before_tuning | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CANDIDATE_EVAL_ONLY) | lightgbm_b_before_tuning | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CANDIDATE_EVAL_ONLY) | logistic_regression_a_after_tuning | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CANDIDATE_EVAL_ONLY) | logistic_regression_b_after_tuning | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CANDIDATE_EVAL_ONLY) | decision_tree_a_after_tuning | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CANDIDATE_EVAL_ONLY) | decision_tree_b_after_tuning | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (LOCKED_MAIN_MODEL) | random_forest_a_after_tuning | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CANDIDATE_EVAL_ONLY) | random_forest_b_after_tuning | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CANDIDATE_EVAL_ONLY) | lightgbm_a_after_tuning | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CANDIDATE_EVAL_ONLY) | lightgbm_b_after_tuning | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CONTROLLED_ABLATION_VARIANT) | exp02_ablation_rf_b1 | 14171 | True | True | True | PASS_WITH_LIMITATION |
| FROZEN_TEST_PREDICTION (CONTROLLED_ABLATION_VARIANT) | exp02_ablation_rf_b2 | 14171 | True | True | True | PASS_WITH_LIMITATION |
| PAIRED_ABLATION_PREDICTIONS | SCORE_GROUP_EXP02 | 14171 | True | True | True | PASS |
| WIDE_ALL_MODELS_PREDICTIONS | ALL_19_PIPELINES | 14171 | True | True | True | PASS |
| MAIN_MODEL_ERROR_POPULATION | random_forest_a_after_tuning | 14171 | True | True | True | PASS |
