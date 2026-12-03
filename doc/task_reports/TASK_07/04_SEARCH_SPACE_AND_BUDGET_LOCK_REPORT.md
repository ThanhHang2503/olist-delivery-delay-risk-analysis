# 04 — KHÓA KHÔNG GIAN TÌM KIẾM & NGÂN SÁCH TUNING (`DEC-035`, `DEC-036`)

- **Phiên bản khóa:** `V1.8_LOCKED`, `random_seed = 42`, `n_folds = 5`.
- **Tổng ngân sách khóa:** `176` cấu hình (`16/24/24/24` × Set A & B) = `880` CV fits + `8` final fits = **`888` fits**, SHA256 registry = `89525b53e53c1bc998f8d65dfb0e50e973162cae7c1c5ad1a75cfb71ea835509`.
- Toàn bộ danh sách tham số giống nhau 100% giữa Set A và B, thiết kế các cặp `unweighted` vs `class_weight` song song.

| Fit_Category | Planned_Fits | Actual_Completed_Fits | Notes |
| --- | --- | --- | --- |
| Benchmark_Fold3_Tiers | 16 | 16 | TASK 07.3 Fold 3 hardware benchmark (separate from 888 budget) |
| Before_Tuning_CV_Folds | 40 | 40 | 8 reference candidates x 5 CV folds (40 CV fits) |
| Before_Tuning_Outer_Fits | 8 | 8 | 8 reference candidates fitted on Effective Train (62,654) |
| Tuning_5Fold_CV_Budget_DEC035 | 880 | 880 | 16+24+24+24 candidates x 2 Feature Sets x 5 CV folds |
| After_Tuning_Best_Outer_Budget_DEC035 | 8 | 8 | 8 best CV configs fitted on Effective Train (Option A) |
| After_Tuning_Winner_OOF_Export_Verification | 40 | 40 | 5 CV folds for 8 winners to export OOF prediction vectors & verify determinism |
