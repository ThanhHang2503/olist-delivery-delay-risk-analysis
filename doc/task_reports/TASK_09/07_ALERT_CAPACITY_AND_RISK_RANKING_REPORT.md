# 07_ALERT_CAPACITY_AND_RISK_RANKING_REPORT — PHÂN TÍCH XẾP HẠNG RỦI RO & TOP-K CAPACITY (`POST_HOC_EXPLORATORY`)

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## Precision@K, Recall@K và Lift@K theo năng lực giả định (Tie-break cố định theo `order_id`)

| Capacity_Rate | K_Orders | Cutoff_Min_Score_In_TopK | Tie_Break_Rule | Total_Positives_In_Test | Test_Baseline_Prevalence | Detected_Positives | False_Alarms | Remaining_Missed_Positives | Precision_At_K | Recall_At_K | Cumulative_Gain | Lift_At_K | Expected_Random_Detected | Excess_Positives_Over_Random | Epistemic_Status | Capacity_Caveat |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.010000 | 142 | 0.356777 | order_id_ascending (independent of y_true) | 1358 | 0.095830 | 63 | 79 | 1295 | 0.443662 | 0.046392 | 0.046392 | 4.629701 | 13.607791 | 49.392209 | POST_HOC_EXPLORATORY | Hypothetical CSKH queue budget only; NOT actual Olist capacity or official deployment rule |
| 0.050000 | 709 | 0.202964 | order_id_ascending (independent of y_true) | 1358 | 0.095830 | 196 | 513 | 1162 | 0.276446 | 0.144330 | 0.144330 | 2.884766 | 67.943123 | 128.056877 | POST_HOC_EXPLORATORY | Hypothetical CSKH queue budget only; NOT actual Olist capacity or official deployment rule |
| 0.100000 | 1417 | 0.169395 | order_id_ascending (independent of y_true) | 1358 | 0.095830 | 288 | 1129 | 1070 | 0.203246 | 0.212077 | 0.212077 | 2.120915 | 135.790417 | 152.209583 | POST_HOC_EXPLORATORY | Hypothetical CSKH queue budget only; NOT actual Olist capacity or official deployment rule |
| 0.150000 | 2126 | 0.154458 | order_id_ascending (independent of y_true) | 1358 | 0.095830 | 376 | 1750 | 982 | 0.176858 | 0.276878 | 0.276878 | 1.845548 | 203.733540 | 172.266460 | POST_HOC_EXPLORATORY | Hypothetical CSKH queue budget only; NOT actual Olist capacity or official deployment rule |
| 0.200000 | 2834 | 0.144658 | order_id_ascending (independent of y_true) | 1358 | 0.095830 | 435 | 2399 | 923 | 0.153493 | 0.320324 | 0.320324 | 1.601733 | 271.580834 | 163.419166 | POST_HOC_EXPLORATORY | Hypothetical CSKH queue budget only; NOT actual Olist capacity or official deployment rule |
| 0.300000 | 4251 | 0.130141 | order_id_ascending (independent of y_true) | 1358 | 0.095830 | 565 | 3686 | 793 | 0.132910 | 0.416053 | 0.416053 | 1.386941 | 407.371251 | 157.628749 | POST_HOC_EXPLORATORY | Hypothetical CSKH queue budget only; NOT actual Olist capacity or official deployment rule |
