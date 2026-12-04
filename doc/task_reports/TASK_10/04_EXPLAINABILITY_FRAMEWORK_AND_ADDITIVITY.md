# 04_EXPLAINABILITY_FRAMEWORK_AND_ADDITIVITY — KHUNG EXPLAINABILITY & KIỂM CHỨNG ADDITIVITY

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

## Phương pháp & Output Space

| Method_ID | Method | Scope | Output_Space | Epistemic_Status | Notes |
| --- | --- | --- | --- | --- | --- |
| M01_TREESHAP | TreeExplainer (tree_path_dependent) | Global (1,000 Val + 1,000 Test + 500 Train diag) & Local Cases | Native RF Class-1 Probability (leaf proportions; exact sum = P(y=1)) | PRE_REGISTERED_DESCRIPTIVE (Val) / POST_HOC_EXPLORATORY (Test) | No background sample required; zero surrogate approximation |
| M02_PERMUTATION_AP | Raw-Feature & Grouped Permutation Importance (scoring=average_precision) | 66 raw features (5 repeats, Effective Val) + 8 groups (5 repeats) | Delta AP = Baseline_AP - Permuted_AP | PRE_REGISTERED_DESCRIPTIVE (Val) / POST_HOC_EXPLORATORY (Test diag) | Preserves negative values; permutes raw columns pre-preprocessor |
| M03_RF_NATIVE | RandomForestClassifier.feature_importances_ (MDI) | 563 transformed -> aggregated to 66 raw & 8 groups | Normalized Mean Decrease Impurity (sum=1.0) | POST_HOC_EXPLORATORY | Reference baseline only; biased toward high cardinality/continuous splits |

## Kiểm chứng Additivity & Cross-Level Sum Conservation (`tolerance = 1e-6`)

| Cohort | N_Orders | Base_Value | Mean_Additivity_Error | Median_Additivity_Error | P95_Additivity_Error | Max_Additivity_Error | Max_Conservation_Diff_563_vs_66 | Max_Conservation_Diff_66_vs_8 | Tolerance | Failed_Cases | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Effective_Validation | 1000 | 0.135798 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000001 | 0 | PASS |
| Nominal_Test | 1000 | 0.135798 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000001 | 0 | PASS |
| Effective_Train_Diag | 300 | 0.135798 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000001 | 0 | PASS |
| Nominal_Test_AltSeed123 | 500 | 0.135798 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000001 | 0 | PASS |
