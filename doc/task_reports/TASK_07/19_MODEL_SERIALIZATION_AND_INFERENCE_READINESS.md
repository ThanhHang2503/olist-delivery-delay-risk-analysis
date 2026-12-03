# 19 — SERIALIZATION `PIPELINE.JOBLIB`, RELOAD PARITY & SMOKE TEST

- Cả `16/16` pipeline (gồm fitted preprocessor + classifier) đạt `reload_status = PASS` (`Max_Abs_Diff <= 1.67e-16 < 1e-12`, trong đó 14/16 bằng `0.0` tuyệt đối và 2 pipeline `Random Forest n_jobs=4` lệch `1 ULP` float64 `1.11e-16 / 1.67e-16` do thứ tự cộng đa luồng).
- Smoke test qua `build_inference_features_from_payload` trên cả `8` mô hình sau tuning đạt **`16/16 PASS`** (`W35` parity mở rộng và Streamlit hoàn tất ở TASK 09–12).

| model_id | size_bytes | reload_max_abs_diff | pred_ref_match | pred_opt_match | positive_class_last_verified | reload_status |
| --- | --- | --- | --- | --- | --- | --- |
| logistic_regression_a_before_tuning | 21482 | 0.000000 | True | True | True | PASS |
| decision_tree_a_before_tuning | 1279828 | 0.000000 | True | True | True | PASS |
| random_forest_a_before_tuning | 291943739 | 0.000000 | True | True | True | PASS |
| lightgbm_a_before_tuning | 1054879 | 0.000000 | True | True | True | PASS |
| logistic_regression_b_before_tuning | 24826 | 0.000000 | True | True | True | PASS |
| decision_tree_b_before_tuning | 1159108 | 0.000000 | True | True | True | PASS |
| random_forest_b_before_tuning | 252272779 | 0.000000 | True | True | True | PASS |
| lightgbm_b_before_tuning | 1057839 | 0.000000 | True | True | True | PASS |
| logistic_regression_a_after_tuning | 21482 | 0.000000 | True | True | True | PASS |
| logistic_regression_b_after_tuning | 24826 | 0.000000 | True | True | True | PASS |
| decision_tree_a_after_tuning | 38244 | 0.000000 | True | True | True | PASS |
| decision_tree_b_after_tuning | 21204 | 0.000000 | True | True | True | PASS |
| random_forest_a_after_tuning | 21739115 | 0.000000 | True | True | True | PASS |
| random_forest_b_after_tuning | 30879195 | 0.000000 | True | True | True | PASS |
| lightgbm_a_after_tuning | 1854063 | 0.000000 | True | True | True | PASS |
| lightgbm_b_after_tuning | 1419007 | 0.000000 | True | True | True | PASS |

## Inference Smoke Test

| Model_ID | Feature_Set | Payload_Case | Predicted_Score | In_Valid_Prob_Range | Status | Scope_Note |
| --- | --- | --- | --- | --- | --- | --- |
| logistic_regression_a_after_tuning | A | Single_Item_Established | 0.133878 | True | PASS | Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12) |
| logistic_regression_a_after_tuning | A | Cold_Start_Multi_Item | 0.316047 | True | PASS | Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12) |
| logistic_regression_b_after_tuning | B | Single_Item_Established | 0.136746 | True | PASS | Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12) |
| logistic_regression_b_after_tuning | B | Cold_Start_Multi_Item | 0.367730 | True | PASS | Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12) |
| decision_tree_a_after_tuning | A | Single_Item_Established | 0.556471 | True | PASS | Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12) |
| decision_tree_a_after_tuning | A | Cold_Start_Multi_Item | 0.553167 | True | PASS | Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12) |
| decision_tree_b_after_tuning | B | Single_Item_Established | 0.490531 | True | PASS | Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12) |
| decision_tree_b_after_tuning | B | Cold_Start_Multi_Item | 0.673602 | True | PASS | Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12) |
| random_forest_a_after_tuning | A | Single_Item_Established | 0.110221 | True | PASS | Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12) |
| random_forest_a_after_tuning | A | Cold_Start_Multi_Item | 0.268597 | True | PASS | Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12) |
| random_forest_b_after_tuning | B | Single_Item_Established | 0.144173 | True | PASS | Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12) |
| random_forest_b_after_tuning | B | Cold_Start_Multi_Item | 0.268323 | True | PASS | Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12) |
| lightgbm_a_after_tuning | A | Single_Item_Established | 0.111055 | True | PASS | Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12) |
| lightgbm_a_after_tuning | A | Cold_Start_Multi_Item | 0.427239 | True | PASS | Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12) |
| lightgbm_b_after_tuning | B | Single_Item_Established | 0.545289 | True | PASS | Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12) |
| lightgbm_b_after_tuning | B | Cold_Start_Multi_Item | 0.711527 | True | PASS | Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12) |
