# 12_PAIRED_BOOTSTRAP_METHOD_AND_IMPLEMENTATION — PHƯƠNG PHÁP & KIỂM CHỨNG CÀI ĐẶT PAIRED DAY-CLUSTER BOOTSTRAP

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## Cấu hình đã khóa (`DEC-043` & `W56`)
```json
{
  "protocol_id": "EXP-PROP-02",
  "sampling_unit": "prediction_date",
  "sampling_scheme": "paired_day_cluster_bootstrap",
  "n_replicates": 2000,
  "random_seed": 42,
  "confidence_level": 0.95,
  "ci_method": "percentile",
  "practical_threshold": 0.005,
  "n_unique_prediction_days": 70,
  "n_test_orders": 14171
}
```

## Kiểm chứng tương đương `sample_weight` vs lặp dòng & tái lập

| Check_Name | Max_Abs_Diff | Status |
| --- | --- | --- |
| Weighted_vs_Explicit_Replication_Parity_10_Reps | 0.000000 | PASS |
| Same_Score_Zero_Delta | 0.000000 | PASS |
| Requested_Equals_Completed_Replicates | 0.000000 | PASS |
| Zero_Invalid_Single_Class_Replicates | 0.000000 | PASS |

| Verification_Item | Exact_Match | Max_Abs_Diff | Status |
| --- | --- | --- | --- |
| Bootstrap_Sampling_Plan_2000xD_Seed42_Exact_Replay | True | 0.000000 | PASS |
| Primary_CI95_Regeneration_From_Replicates | True | 0.000000 | PASS |
| Sample_Weight_vs_Explicit_Row_Replication | True | 0.000000 | PASS |
