# 01_TASK_07_FOLLOWUP_AND_W43_W49_REMEDIATION — ĐỐI SOÁT CHUYỂN TIẾP W43–W49

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Trạng thái W43–W49 trước khi mở Test

| W_ID | Check_Name | Status | Pip_Check_OK | Pytest_Regression_OK | Details |
| --- | --- | --- | --- | --- | --- |
| W43 | Regression Pytest & Pip Check Before Test Unlock | PASS | True | True | pip_check=No broken requirements found. / pytest=83 passed in 33.59s |
| W44 | TASK 07 Fit Budget Reconciliation (888 vs 992 vs 1,002) | PASS | True | True | DEC-035=888 (expected 888); Logged=992 (expected 992); Reproducibility_Replays=10; Total_Fits=1002 (expected 1002) |
| W45 | Logistic Regression Convergence Audit (No Retrain) | PASS | True | True | LR CV fits=160 (114 search warnings; 0 warnings on LOGI_A_01 & LOGI_B_01); LR_B_After outer n_iter=1000 converged=False (preserved untouched) |
| W46 | Unrounded Validation Ranking & Tie-Break Verification (W32) | PASS | True | True | #1=random_forest_a_after_tuning (Val_AP=0.2160085351015884) > #2=random_forest_b_after_tuning (Val_AP=0.2078900836647251); margin=0.0081184514 |
| W47 | Controlled Ablation A/B1/B2/B3 Protocol Readiness | PASS | True | True | Ready for Option A fit of B1 (82) & B2 (77) + lock before Test unlock |
| W48 | Set A Confusion Matrix Supplement & Plot Coverage Rule | PASS | True | True | Generated fig05_groupC_confusion_matrices_setA.png (246,863 bytes) without retraining |
| W49 | Immutable Hash Verification & Git Read-Only Audit | PASS | True | True | Verified 17/17 artifacts (dummy + 16 models), HEAD=ref: refs/heads/main, logs/HEAD=False |

## W44 — Đối soát Fit Budget

| Fit_Category | Planned_Fits | Actual_Fits | In_DEC035_Budget | Audit_Notes |
| --- | --- | --- | --- | --- |
| Benchmark_Fold3_Tiers | 16 | 16 | False | TASK 07.3 Fold 3 hardware benchmark (separate from 888 budget) |
| Before_Tuning_CV_Folds | 40 | 40 | False | 8 reference candidates x 5 CV folds (40 CV fits) |
| Before_Tuning_Outer_Fits | 8 | 8 | False | 8 reference candidates fitted on Effective Train (62,654) |
| Tuning_5Fold_CV_Budget_DEC035 | 880 | 880 | True | 16+24+24+24 candidates x 2 Feature Sets x 5 CV folds |
| After_Tuning_Best_Outer_Budget_DEC035 | 8 | 8 | True | 8 best CV configs fitted on Effective Train (Option A) |
| After_Tuning_Winner_OOF_Export_Verification | 40 | 40 | False | 5 CV folds for 8 winners to export OOF prediction vectors & verify determinism |
| Task07_Subset_Reproducibility_Replay | 10 | 10 | False | Re-fit verification (8 Fold-3 + 2 Outer deterministic replays from task07_reproducibility_subset.csv) |

## W45 — Kiểm toán Hội tụ Logistic Regression

| Model_ID | Feature_Set | Training_Stage | Candidate_ID | Outer_N_Iter | Outer_Converged | Outer_Convergence_Warnings | Best_Config_CV_Folds | Best_Config_CV_Warnings | Action_Taken |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| logistic_regression_a_before_tuning | A | BEFORE_TUNING | REF_LOGISTIC_A | 1000.000000 | False | 1 | 5 | -1 | DOCUMENTED_PRESERVED_NO_RETRAIN (DEC-037/W45) |
| logistic_regression_b_before_tuning | B | BEFORE_TUNING | REF_LOGISTIC_B | 1000.000000 | False | 1 | 5 | -1 | DOCUMENTED_PRESERVED_NO_RETRAIN (DEC-037/W45) |
| logistic_regression_a_after_tuning | A | AFTER_TUNING | LOGI_A_01_1e030c | 920.000000 | True | 0 | 5 | 0 | DOCUMENTED_PRESERVED_NO_RETRAIN (DEC-037/W45) |
| logistic_regression_b_after_tuning | B | AFTER_TUNING | LOGI_B_01_1e030c | 1000.000000 | False | 1 | 5 | 0 | DOCUMENTED_PRESERVED_NO_RETRAIN (DEC-037/W45) |

