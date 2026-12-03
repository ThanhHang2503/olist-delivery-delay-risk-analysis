# 20_REPRODUCIBILITY_RUNTIME_AND_TEST_RESULTS — TÁI LẬP, THỜI GIAN CHẠY, PEAK RSS & KẾT QUẢ KIỂM THỬ

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## Runtime & Peak RSS theo từng giai đoạn

| Stage | Duration_Sec | RSS_MB | Status | Peak_RSS_MB_Overall | Total_Runtime_Sec |
| --- | --- | --- | --- | --- | --- |
| preflight_w50_w57 | 27.765300 | 331.080000 | COMPLETED | 671.710000 | 988.371280 |
| error_analysis | 3.313800 | 340.430000 | COMPLETED | 671.710000 | 988.371280 |
| segment_analysis | 5.859800 | 344.000000 | COMPLETED | 671.710000 | 988.371280 |
| statistical_comparison | 2.236300 | 341.140000 | COMPLETED | 671.710000 | 988.371280 |
| threshold_sensitivity | 17.479300 | 337.030000 | COMPLETED | 671.710000 | 988.371280 |
| capacity_analysis | 0.165800 | 336.270000 | COMPLETED | 671.710000 | 988.371280 |
| business_cost_analysis | 0.213700 | 338.840000 | COMPLETED | 671.710000 | 988.371280 |
| temporal_analysis | 4.333200 | 343.010000 | COMPLETED | 671.710000 | 988.371280 |
| drift_analysis | 14.431300 | 521.960000 | COMPLETED | 671.710000 | 988.371280 |
| controlled_ablation | 0.555400 | 525.140000 | COMPLETED | 671.710000 | 988.371280 |
| paired_bootstrap_2000 | 257.333500 | 373.680000 | COMPLETED | 671.710000 | 988.371280 |
| cold_start_thin_history | 379.432300 | 434.050000 | COMPLETED | 671.710000 | 988.371280 |
| snapshot_sensitivity | 19.307500 | 407.650000 | COMPLETED | 671.710000 | 988.371280 |
| rolling_vs_frozen_history | 90.985400 | 653.020000 | COMPLETED | 671.710000 | 988.371280 |
| whatif_analysis | 110.473500 | 669.120000 | COMPLETED | 671.710000 | 988.371280 |
| insights_bq_readiness | 0.427200 | 671.710000 | COMPLETED | 671.710000 | 988.371280 |
| advanced_visualization | 49.873000 | 462.480000 | COMPLETED | 671.710000 | 988.371280 |
| bootstrap_validation_repro | 1.099300 | 451.990000 | COMPLETED | 671.710000 | 988.371280 |
| final_lock_reverification | 3.053400 | 399.950000 | COMPLETED | 671.710000 | 988.371280 |

## Tái lập Bootstrap (`2,000` reps) & Replay

| Verification_Item | Exact_Match | Max_Abs_Diff | Status |
| --- | --- | --- | --- |
| Bootstrap_Sampling_Plan_2000xD_Seed42_Exact_Replay | True | 0.000000 | PASS |
| Primary_CI95_Regeneration_From_Replicates | True | 0.000000 | PASS |
| Sample_Weight_vs_Explicit_Row_Replication | True | 0.000000 | PASS |

- **Pytest Full Regression + TASK 09:** `92 passed, 0 failed, 0 skipped via pytest -v tests`
- **Pip Check:** `No broken requirements found.`
