# 03_MAIN_MODEL_ERROR_ANALYSIS_REPORT — PHÂN TÍCH LỖI TỔNG THỂ MAIN MODEL (TP/FP/FN/TN)

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## Tổng quan 4 nhóm lỗi @ Locked Threshold `0.1547673640213468`

| Error_Type | Actual_Class | Predicted_Alert | Sample_Size | Share_Of_Test | Score_Mean | Score_Std | Score_P10 | Score_P25 | Score_Median | Score_P75 | Score_P90 | Locked_Threshold |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TP | 1 | 1 | 374 | 0.026392 | 0.241541 | 0.084788 | 0.160994 | 0.170761 | 0.208516 | 0.312078 | 0.374788 | 0.154767 |
| FP | 0 | 1 | 1724 | 0.121657 | 0.200495 | 0.056390 | 0.158624 | 0.164796 | 0.179765 | 0.211755 | 0.264991 | 0.154767 |
| FN | 1 | 0 | 984 | 0.069438 | 0.109838 | 0.019690 | 0.087138 | 0.094922 | 0.105690 | 0.123508 | 0.140447 | 0.154767 |
| TN | 0 | 0 | 11089 | 0.782514 | 0.108795 | 0.019730 | 0.085712 | 0.093438 | 0.104887 | 0.122438 | 0.139296 | 0.154767 |

## Phân tích khoảng cách ngưỡng (Margin Severity — Post-hoc)

| Error_Type_OptF1 | Margin_Band | Count | Mean_Score | Median_Abs_Margin | Max_Abs_Margin | Share_Within_Error_Type | Analysis_Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FN | Large_Gap (/diff/>=0.08) | 7 | 0.072184 | 0.081116 | 0.089264 | 0.007114 | POST_HOC_EXPLORATORY |
| FN | Moderate_Gap (0.02</diff/<0.08) | 831 | 0.104157 | 0.051898 | 0.079890 | 0.844512 | POST_HOC_EXPLORATORY |
| FN | Near_Threshold (/diff/<=0.02) | 146 | 0.143978 | 0.011009 | 0.019970 | 0.148374 | POST_HOC_EXPLORATORY |
| FP | Large_Gap (/diff/>=0.08) | 276 | 0.308572 | 0.140974 | 0.278770 | 0.160093 | POST_HOC_EXPLORATORY |
| FP | Moderate_Gap (0.02</diff/<0.08) | 689 | 0.197575 | 0.040469 | 0.079066 | 0.399652 | POST_HOC_EXPLORATORY |
| FP | Near_Threshold (/diff/<=0.02) | 759 | 0.163845 | 0.008524 | 0.019986 | 0.440255 | POST_HOC_EXPLORATORY |
| TN | Large_Gap (/diff/>=0.08) | 86 | 0.071922 | 0.082125 | 0.089574 | 0.007755 | POST_HOC_EXPLORATORY |
| TN | Moderate_Gap (0.02</diff/<0.08) | 9487 | 0.103510 | 0.052728 | 0.079940 | 0.855533 | POST_HOC_EXPLORATORY |
| TN | Near_Threshold (/diff/<=0.02) | 1516 | 0.143961 | 0.011184 | 0.019985 | 0.136712 | POST_HOC_EXPLORATORY |
| TP | Large_Gap (/diff/>=0.08) | 139 | 0.339016 | 0.198241 | 0.316405 | 0.371658 | POST_HOC_EXPLORATORY |
| TP | Moderate_Gap (0.02</diff/<0.08) | 126 | 0.201340 | 0.043036 | 0.079758 | 0.336898 | POST_HOC_EXPLORATORY |
| TP | Near_Threshold (/diff/<=0.02) | 109 | 0.163707 | 0.008380 | 0.019961 | 0.291444 | POST_HOC_EXPLORATORY |

## Hồ sơ biến số theo nhóm lỗi (trích mẫu)

| Feature | Availability_Group | Error_Type | Valid_N | Missing_Rate | Mean | Std | Median | Q25 | Q75 | IQR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Y_Score_Main | MODEL_SCORE_T1 | TP | 374 | 0.000000 | 0.241541 | 0.084788 | 0.208516 | 0.170761 | 0.312078 | 0.141318 |
| Y_Score_Main | MODEL_SCORE_T1 | FP | 1724 | 0.000000 | 0.200495 | 0.056390 | 0.179765 | 0.164796 | 0.211755 | 0.046960 |
| Y_Score_Main | MODEL_SCORE_T1 | FN | 984 | 0.000000 | 0.109838 | 0.019690 | 0.105690 | 0.094922 | 0.123508 | 0.028586 |
| Y_Score_Main | MODEL_SCORE_T1 | TN | 11089 | 0.000000 | 0.108795 | 0.019730 | 0.104887 | 0.093438 | 0.122438 | 0.029000 |
| total_price | T1_ORDER_INPUT | TP | 374 | 0.000000 | 286.859225 | 521.492297 | 157.400000 | 75.050000 | 292.027500 | 216.977500 |
| total_price | T1_ORDER_INPUT | FP | 1724 | 0.000000 | 256.989478 | 404.889063 | 139.000000 | 73.300000 | 253.985000 | 180.685000 |
| total_price | T1_ORDER_INPUT | FN | 984 | 0.000000 | 121.949350 | 149.929696 | 78.000000 | 43.372500 | 139.900000 | 96.527500 |
| total_price | T1_ORDER_INPUT | TN | 11089 | 0.000000 | 112.933858 | 128.946354 | 78.000000 | 41.900000 | 134.990000 | 93.090000 |
| total_freight | T1_ORDER_INPUT | TP | 374 | 0.000000 | 53.012112 | 43.798327 | 38.760000 | 27.750000 | 62.032500 | 34.282500 |
| total_freight | T1_ORDER_INPUT | FP | 1724 | 0.000000 | 52.976218 | 57.943644 | 39.720000 | 27.692500 | 60.590000 | 32.897500 |
| total_freight | T1_ORDER_INPUT | FN | 984 | 0.000000 | 19.429726 | 11.736679 | 17.845000 | 13.045000 | 22.302500 | 9.257500 |
| total_freight | T1_ORDER_INPUT | TN | 11089 | 0.000000 | 19.815294 | 11.973163 | 18.230000 | 13.180000 | 22.580000 | 9.400000 |
| freight_ratio | T1_ORDER_INPUT | TP | 374 | 0.000000 | 0.370034 | 0.341386 | 0.282762 | 0.165593 | 0.438522 | 0.272929 |
| freight_ratio | T1_ORDER_INPUT | FP | 1724 | 0.000000 | 0.441164 | 0.467242 | 0.321714 | 0.175600 | 0.517172 | 0.341572 |
| freight_ratio | T1_ORDER_INPUT | FN | 984 | 0.000000 | 0.294970 | 0.259040 | 0.225975 | 0.125869 | 0.369739 | 0.243870 |
| freight_ratio | T1_ORDER_INPUT | TN | 11089 | 0.000000 | 0.304470 | 0.262361 | 0.232278 | 0.135546 | 0.387699 | 0.252152 |
| n_items | T1_ORDER_INPUT | TP | 374 | 0.000000 | 2.016043 | 1.117619 | 2.000000 | 1.000000 | 2.000000 | 1.000000 |
| n_items | T1_ORDER_INPUT | FP | 1724 | 0.000000 | 1.718677 | 1.026226 | 1.000000 | 1.000000 | 2.000000 | 1.000000 |
| n_items | T1_ORDER_INPUT | FN | 984 | 0.000000 | 1.025407 | 0.163771 | 1.000000 | 1.000000 | 1.000000 | 0.000000 |
| n_items | T1_ORDER_INPUT | TN | 11089 | 0.000000 | 1.018757 | 0.145922 | 1.000000 | 1.000000 | 1.000000 | 0.000000 |
| n_distinct_sellers | T1_ORDER_INPUT | TP | 374 | 0.000000 | 1.296791 | 0.491363 | 1.000000 | 1.000000 | 2.000000 | 1.000000 |
| n_distinct_sellers | T1_ORDER_INPUT | FP | 1724 | 0.000000 | 1.077146 | 0.277560 | 1.000000 | 1.000000 | 1.000000 | 0.000000 |
| n_distinct_sellers | T1_ORDER_INPUT | FN | 984 | 0.000000 | 1.000000 | 0.000000 | 1.000000 | 1.000000 | 1.000000 | 0.000000 |
| n_distinct_sellers | T1_ORDER_INPUT | TN | 11089 | 0.000000 | 1.000000 | 0.000000 | 1.000000 | 1.000000 | 1.000000 | 0.000000 |
| n_distinct_categories | T1_ORDER_INPUT | TP | 374 | 0.000000 | 1.171123 | 0.404559 | 1.000000 | 1.000000 | 1.000000 | 0.000000 |
| n_distinct_categories | T1_ORDER_INPUT | FP | 1724 | 0.000000 | 1.049304 | 0.221860 | 1.000000 | 1.000000 | 1.000000 | 0.000000 |
| n_distinct_categories | T1_ORDER_INPUT | FN | 984 | 0.000000 | 1.000000 | 0.000000 | 1.000000 | 1.000000 | 1.000000 | 0.000000 |
| n_distinct_categories | T1_ORDER_INPUT | TN | 11089 | 0.000000 | 1.000000 | 0.000000 | 1.000000 | 1.000000 | 1.000000 | 0.000000 |
