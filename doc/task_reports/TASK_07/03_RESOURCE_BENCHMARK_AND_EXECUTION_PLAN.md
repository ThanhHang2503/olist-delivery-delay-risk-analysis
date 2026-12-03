# 03 — BENCHMARK TÀI NGUYÊN PHẦN CỨNG & CHIẾN LƯỢC THỰC THI (`TASK 07.3`)

- **Phần cứng thực tế:** CPU `Intel64 Family 6 Model 140 Stepping 1, GenuineIntel`, `4` nhân / `8` luồng, RAM `23.69 GB` (trống `11.35 GB`), GPU: `False`, chính sách `n_jobs <= 4`.
- **Peak RSS đo thực tế ở Benchmark Fold 3 (`35,472` train / `8,571` val):** `733.75 MB`; tổng ước tính workload search từ benchmark worst-case `19,309.68s` (nhờ không có ứng viên nào kết hợp `depth=None + n_estimators=300` đồng thời nên tổng runtime tuning thực tế toàn bộ 880 fits đạt `11567.16s` fit CPU).

| Model_Family | Feature_Set | Benchmark_Tier | Transformed_Cols | Sparse_Matrix_MB | Fit_Time_Sec | Process_RSS_MB |
| --- | --- | --- | --- | --- | --- | --- |
| logistic_regression | A | Low_C0.01_lbfgs | 513 | 22.960000 | 3.115900 | 516.650000 |
| logistic_regression | A | High_C10_saga_balanced | 513 | 22.960000 | 20.749500 | 516.830000 |
| decision_tree | A | Low_depth4 | 513 | 22.960000 | 0.345400 | 546.030000 |
| decision_tree | A | High_depthNone_balanced | 513 | 22.960000 | 6.916900 | 546.810000 |
| random_forest | A | Low_n150_depth8 | 513 | 22.960000 | 1.646800 | 546.390000 |
| random_forest | A | High_n300_depthNone_balanced | 513 | 22.960000 | 102.364200 | 645.570000 |
| lightgbm | A | Low_n200_leaves31 | 513 | 22.960000 | 0.743100 | 550.070000 |
| lightgbm | A | High_n400_leaves127_balanced | 513 | 22.960000 | 3.745000 | 551.510000 |
| logistic_regression | B | Low_C0.01_lbfgs | 540 | 30.780000 | 4.246400 | 605.470000 |
| logistic_regression | B | High_C10_saga_balanced | 540 | 30.780000 | 23.241600 | 605.470000 |
| decision_tree | B | Low_depth4 | 540 | 30.780000 | 0.489200 | 643.900000 |
| decision_tree | B | High_depthNone_balanced | 540 | 30.780000 | 9.793300 | 644.000000 |
| random_forest | B | Low_n150_depth8 | 540 | 30.780000 | 2.276600 | 636.020000 |
| random_forest | B | High_n300_depthNone_balanced | 540 | 30.780000 | 150.864600 | 733.750000 |
| lightgbm | B | Low_n200_leaves31 | 540 | 30.780000 | 1.455500 | 639.800000 |
| lightgbm | B | High_n400_leaves127_balanced | 540 | 30.780000 | 5.966700 | 645.150000 |

## Bảng ước tính trước tuning (`ESTIMATED_FROM_FOLD3_BENCHMARK`)

| Model_Family | Feature_Set | Planned_CV_Fits | Avg_Benchmark_Fit_Plus_Pred_Sec | Estimated_CV_Workload_Sec | Estimated_Type |
| --- | --- | --- | --- | --- | --- |
| logistic_regression | A | 80 | 11.934400 | 954.750000 | ESTIMATED_FROM_FOLD3_BENCHMARK |
| logistic_regression | B | 80 | 13.745500 | 1099.640000 | ESTIMATED_FROM_FOLD3_BENCHMARK |
| decision_tree | A | 120 | 3.634500 | 436.150000 | ESTIMATED_FROM_FOLD3_BENCHMARK |
| decision_tree | B | 120 | 5.145000 | 617.390000 | ESTIMATED_FROM_FOLD3_BENCHMARK |
| random_forest | A | 120 | 52.130300 | 6255.640000 | ESTIMATED_FROM_FOLD3_BENCHMARK |
| random_forest | B | 120 | 76.717700 | 9206.120000 | ESTIMATED_FROM_FOLD3_BENCHMARK |
| lightgbm | A | 120 | 2.342400 | 281.090000 | ESTIMATED_FROM_FOLD3_BENCHMARK |
| lightgbm | B | 120 | 3.824200 | 458.900000 | ESTIMATED_FROM_FOLD3_BENCHMARK |
