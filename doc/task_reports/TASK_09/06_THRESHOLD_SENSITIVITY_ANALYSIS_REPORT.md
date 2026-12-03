# 06_THRESHOLD_SENSITIVITY_ANALYSIS_REPORT — PHÂN TÍCH ĐỘ NHẠY NGƯỠNG (`ANALYSIS_ONLY_NOT_FOR_THRESHOLD_SELECTION`)

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## Đối chiếu các mốc tham chiếu trên Test

| Policy_Name | Rule | TN | FP | FN | TP | Alert_Rate | Precision_Pos | Recall_Pos | F1_Pos | Specificity | ANALYSIS_ONLY_FLAG |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All_Negative_No_Alert | predict 0 for all | 12813 | 0 | 1358 | 0 | 0.000000 | NaN | 0.000000 | 0.000000 | 1.000000 | ANALYSIS_ONLY_NOT_FOR_THRESHOLD_SELECTION |
| Reference_0.50 | score >= 0.50 | 12813 | 0 | 1358 | 0 | 0.000000 | NaN | 0.000000 | 0.000000 | 1.000000 | ANALYSIS_ONLY_NOT_FOR_THRESHOLD_SELECTION |
| Locked_Official_Threshold | score >= 0.1547673640213468 | 11089 | 1724 | 984 | 374 | 0.148049 | 0.178265 | 0.275405 | 0.216435 | 0.865449 | OFFICIAL_LOCKED_POLICY |
| All_Positive_All_Alert | predict 1 for all | 0 | 12813 | 0 | 1358 | 1.000000 | 0.095830 | 1.000000 | 0.174899 | 0.000000 | ANALYSIS_ONLY_NOT_FOR_THRESHOLD_SELECTION |

## Các điểm vận hành tiêu biểu trên đường cong quét Test

| Threshold | Policy_Status | TN | FP | FN | TP | Alert_Rate | Precision_Pos | Recall_Pos | F1_Pos | Invariant_AP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.080000 | POST_HOC_EXPLORATORY_SWEEP | 384 | 12429 | 29 | 1329 | 0.970856 | 0.096598 | 0.978645 | 0.175840 | 0.171554 |
| 0.100000 | POST_HOC_EXPLORATORY_SWEEP | 4392 | 8421 | 374 | 984 | 0.663679 | 0.104625 | 0.724595 | 0.182849 | 0.171554 |
| 0.120000 | POST_HOC_EXPLORATORY_SWEEP | 8020 | 4793 | 702 | 656 | 0.384518 | 0.120389 | 0.483063 | 0.192743 | 0.171554 |
| 0.154767 | LOCKED_OFFICIAL_THRESHOLD | 11089 | 1724 | 984 | 374 | 0.148049 | 0.178265 | 0.275405 | 0.216435 | 0.171554 |
| 0.180000 | POST_HOC_EXPLORATORY_SWEEP | 11958 | 855 | 1112 | 246 | 0.077694 | 0.223433 | 0.181149 | 0.200081 | 0.171554 |
| 0.200000 | POST_HOC_EXPLORATORY_SWEEP | 12267 | 546 | 1160 | 198 | 0.052502 | 0.266129 | 0.145803 | 0.188392 | 0.171554 |
| 0.250000 | POST_HOC_EXPLORATORY_SWEEP | 12607 | 206 | 1228 | 130 | 0.023710 | 0.386905 | 0.095729 | 0.153483 | 0.171554 |
| 0.300000 | POST_HOC_EXPLORATORY_SWEEP | 12680 | 133 | 1259 | 99 | 0.016371 | 0.426724 | 0.072901 | 0.124528 | 0.171554 |
| 0.500000 | REFERENCE_0.50 | 12813 | 0 | 1358 | 0 | 0.000000 | NaN | 0.000000 | 0.000000 | 0.171554 |

## Kiểm toán bất biến Threshold

| Audit_Check | Expected_Threshold | Config_Threshold | AP_Constant_Across_Test_Sweep | ROC_Constant_Across_Test_Sweep | Monotonic_NonIncreasing_TP | Monotonic_NonIncreasing_FP | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Locked_Threshold_Immutable_Post_Sensitivity | 0.154767 | 0.154767 | True | True | True | True | PASS |
