# 01_TASK_08_CORRECTIONS_AND_PREFLIGHT_REPORT — ĐỐI SOÁT W50–W57 & PREFLIGHT GATE

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## W50–W57 Follow-up Register

| Warning_ID | Requirement | Original_Issue | Validation_Method | Actual_Result | Evidence | Resolution | Status | Blocking_Analysis | Remaining_Work |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W50 | Frozen Prediction Integrity Manifest & Replay Verification | Stage A parquets overwritten in Stage B without separate Stage A SHA-256 | Manifest 22 artifacts + replay locked models vs frozen parquets | 19/19 parquets & 3 derived verified; replay max_diff=1.11e-16 | frozen_prediction_integrity_manifest.csv; frozen_prediction_replay_verification.csv | Recorded current SHA-256 honestly without backdating; verified exact replay match <1e-12 | PASS_WITH_LIMITATION | False | Historical pre-Stage-B parquet checksum absent (methodological audit note only) |
| W51 | Pre-Test Timeline Audit | Audit order of Lock -> Gate -> Stage A -> Stage B | Compare JSON timestamps, TEST_ACCESS_LOG.csv, and mtime | Main Lock (01:58:18) -> Ablation Lock (02:02:54) -> Manifest (02:06:11) -> Stage A (02:06:20) -> Stage B (02:06:31) | pre_test_timeline_audit.csv | Chronological ordering verified | PASS | False | NaN |
| W52 | TASK 08 Acceptance Dossier Addendum | Map custom 26 TASK 08 reports to manifest & requirement coverage CSVs | Generate non-overwriting addendum CSVs preserving all 26 TASK 08 reports | Mapped 26 TASK 08 reports & 2 requirement groups | task08_file_manifest_addendum.csv; task08_requirements_coverage_addendum.csv | Complete non-overwriting traceability added | PASS | False | NaN |
| W53 | Risk Band Governance Audit | 3-tier Risk Bands in PredictionService not user-approved | Audit prediction_service.py + separate official binary alert from provisional bands | Tagged PROVISIONAL_NOT_APPROVED_FOR_OFFICIAL_POLICY; single official threshold=0.1547673640213468 | risk_band_governance_audit.csv; src/inference/prediction_service.py | Enforced governance tag in prediction output & prepared user approval prompt | PASS_WITH_LIMITATION | False | Await user decision on 3-tier UI bands before TASK 11 |
| W54 | Standardize AP Improvement Formulas | Legacy AP_Lift columns contained AP - Prevalence instead of ratio | Recompute exact Delta_AP, AP_Lift_Ratio, Relative_AP_Gain on unrounded Test AP | Main Test Delta_AP=+0.075724, Ratio=1.790196x, Relative Gain=+79.02% | metric_definition_corrections.csv | Documented legacy column note without mutating historical CSVs | PASS | False | NaN |
| W55 | Evaluation Completeness & Upgraded Model Card | Full classification reports & Model Card failure-mode disclaimers | Compute complete classification metrics across all 19 pipelines; upgrade MODEL_CARD.md | 38 rows evaluated; MODEL_CARD.md updated with out-of-scope & no-auto-reject rules | task08_classification_reports_complete.csv; models/main_model/MODEL_CARD.md | All required metrics & governance warnings completed | PASS | False | NaN |
| W56 | Pre-registered Protocol Alignment Verification | Clarify day-cluster bootstrap vs moving-block bootstrap & pre-registered vs post-hoc scope | Cross-check EXP_02 protocols, PRE_TEST_LOCK_MANIFEST, TASK_09 plan & DEC-043 | 11 analytical items classified cleanly; DEC-043 day-cluster confirmatory + 7d moving-block exploratory | pre_registered_analysis_mapping.csv; confirmatory_vs_exploratory_registry.csv | Exact separation locked prior to running Bootstrap | PASS | False | NaN |
| W57 | Drift Terminology Standardization | Prevent equating low PSI or AP drop directly to proven concept drift | Enforce taxonomy across prevalence/covariate/score/calibration/concept drift | Lock 11/11 PASS, pip_ok=True, pytest_ok=True (Verified via pytest execution) | configs/sensitivity_config.yaml; artifacts/drift/ | Taxonomy enforced across all TASK 09 drift code & reports | PASS | False | NaN |

## Chuẩn hóa AP Metrics (W54)

| Model_ID | AP_Model_Test | AP_Dummy_Test | Delta_AP_Exact | AP_Lift_Ratio_Exact | Relative_AP_Gain_Exact | Legacy_Column_Note |
| --- | --- | --- | --- | --- | --- | --- |
| dummy_prior | 0.095830 | 0.095830 | 0.000000 | 1.000000 | 0.000000 | TASK 07/08 Train_AP_Lift/Val_AP_Lift/Test_AP_Lift stored subtraction (AP - Prevalence) rather than ratio; preserved untouched, standardized cleanly here (W54). |
| logistic_regression_a_before_tuning | 0.161861 | 0.095830 | 0.066031 | 1.689051 | 0.689051 | TASK 07/08 Train_AP_Lift/Val_AP_Lift/Test_AP_Lift stored subtraction (AP - Prevalence) rather than ratio; preserved untouched, standardized cleanly here (W54). |
| decision_tree_a_before_tuning | 0.098564 | 0.095830 | 0.002734 | 1.028530 | 0.028530 | TASK 07/08 Train_AP_Lift/Val_AP_Lift/Test_AP_Lift stored subtraction (AP - Prevalence) rather than ratio; preserved untouched, standardized cleanly here (W54). |
| random_forest_a_before_tuning | 0.156169 | 0.095830 | 0.060339 | 1.629653 | 0.629653 | TASK 07/08 Train_AP_Lift/Val_AP_Lift/Test_AP_Lift stored subtraction (AP - Prevalence) rather than ratio; preserved untouched, standardized cleanly here (W54). |
| lightgbm_a_before_tuning | 0.156036 | 0.095830 | 0.060206 | 1.628265 | 0.628265 | TASK 07/08 Train_AP_Lift/Val_AP_Lift/Test_AP_Lift stored subtraction (AP - Prevalence) rather than ratio; preserved untouched, standardized cleanly here (W54). |
| logistic_regression_b_before_tuning | 0.145234 | 0.095830 | 0.049404 | 1.515542 | 0.515542 | TASK 07/08 Train_AP_Lift/Val_AP_Lift/Test_AP_Lift stored subtraction (AP - Prevalence) rather than ratio; preserved untouched, standardized cleanly here (W54). |

## Governance Risk Band (W53)

| Rule_Component | Rule_Expression | Source | User_Approved | Governance_Status | Notes |
| --- | --- | --- | --- | --- | --- |
| Official_Binary_Decision | score >= 0.1547673640213468 -> HAS_LOW_REVIEW_ALERT (1) else NO_LOW_REVIEW_ALERT (0) | DEC-030 / DEC-041 / models/main_model/threshold_config.json | True | APPROVED_OFFICIAL_BINARY_POLICY | Only threshold authorized for binary alert classification on Validation & Test. |
| Provisional_3Tier_Risk_Band | HIGH_RISK (>=0.15476736), MEDIUM_RISK (>=0.15476736*0.65 = 0.10059879), LOW_RISK (<0.10059879) | src/inference/prediction_service.py::_assign_risk_band | False | PROVISIONAL_NOT_APPROVED_FOR_OFFICIAL_POLICY | Must NOT replace binary alerts; labeled provisional until explicit user approval prior to TASK 11. |
