# 20 — TÁI LẬP TẬP CON, RESUME ATOMIC & KẾT QUẢ KIỂM THỬ

- **Resume & State (`tuning_run_state.json`):** `completed_candidates = 176/176`, `completed_fold_fits = 880`, `failed_events = 0`, `retry_events = 0`.
- **Kiểm chứng tái lập tập con (`TASK 07.30`):** Không chạy lại toàn bộ 880 CV fits lần 2; kiểm chứng trực tiếp trên tái sinh 176 ứng viên (`SHA256` khớp 100%), chạy lại Fold 3 trên cả 8 cấu hình thắng CV (`8/8` khớp `< 1e-12`), chạy lại 2 Outer fit (`LogReg A`, `LightGBM B`), và reload parity `16/16`.

| Check_Scope | Model_Family | Feature_Set | Reference_Value | Repro_Value | Max_Abs_Diff | Tolerance | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Candidate_List_Determinism_176_Configs | ALL_4_FAMILIES | A_AND_B | 89525b53e53c1bc998f8d65dfb0e50e973162cae7c1c5ad1a75cfb71ea835509 | 89525b53e53c1bc998f8d65dfb0e50e973162cae7c1c5ad1a75cfb71ea835509 | 0.000000 | 0.000000 | PASS |
| Subset_CV_Fold3_BestCandidate_Replay | logistic_regression | A | 0.247203416973 | 0.247203416973 | 0.000000 | 0.000000 | PASS |
| Subset_CV_Fold3_BestCandidate_Replay | logistic_regression | B | 0.226486729310 | 0.226486729310 | 0.000000 | 0.000000 | PASS |
| Subset_CV_Fold3_BestCandidate_Replay | decision_tree | A | 0.203893551278 | 0.203893551278 | 0.000000 | 0.000000 | PASS |
| Subset_CV_Fold3_BestCandidate_Replay | decision_tree | B | 0.213211675249 | 0.213211675249 | 0.000000 | 0.000000 | PASS |
| Subset_CV_Fold3_BestCandidate_Replay | random_forest | A | 0.247707376330 | 0.247707376330 | 0.000000 | 0.000000 | PASS |
| Subset_CV_Fold3_BestCandidate_Replay | random_forest | B | 0.241514125868 | 0.241514125868 | 0.000000 | 0.000000 | PASS |
| Subset_CV_Fold3_BestCandidate_Replay | lightgbm | A | 0.240444533711 | 0.240444533711 | 0.000000 | 0.000000 | PASS |
| Subset_CV_Fold3_BestCandidate_Replay | lightgbm | B | 0.242927500800 | 0.242927500800 | 0.000000 | 0.000000 | PASS |
| Subset_Outer_Effective_Train_Refit_Parity | logistic_regression | A | thr=0.151247982297 | thr=0.151247982297 | 0.000000 | 0.000000 | PASS |
| Subset_Outer_Effective_Train_Refit_Parity | lightgbm | B | thr=0.503158529351 | thr=0.503158529351 | 0.000000 | 0.000000 | PASS |
| All_16_Saved_Pipelines_Reload_Parity | ALL_BEFORE_AND_AFTER | A_AND_B | count=16 | all_pass=True | 0.000000 | 0.000000 | PASS |

## Danh mục 9 cụm biểu đồ 300 DPI (`artifacts/figures/training/`)

| Figure_ID | Group | File_Name | Size_Bytes |
| --- | --- | --- | --- |
| T01 | A_Model_Comparison | fig01_groupA_validation_ap_comparison.png | 166534 |
| T02 | A_Model_Comparison | fig02_groupA_cv_roc_brier_overview.png | 276492 |
| T03 | A_Model_Comparison | fig03_groupA_precision_recall_f1_accuracy.png | 225423 |
| T04 | B_ROC_PR_Curves | fig04_groupB_roc_pr_curves_overlay.png | 491404 |
| T05 | C_Confusion_Matrices | fig05_groupC_confusion_matrices_setB.png | 253237 |
| T06 | D_Tuning_Diagnostics | fig06_groupD_tuning_history_and_fold_delta.png | 305797 |
| T07 | E_Feature_Sets | fig07_groupE_feature_set_ab_comparison.png | 165124 |
| T08 | F_Weighting_Calibration | fig08_groupF_weighting_and_calibration.png | 292273 |
| T09 | GH_Efficiency_Generalization | fig09_groupGH_efficiency_and_generalization_gap.png | 332590 |
