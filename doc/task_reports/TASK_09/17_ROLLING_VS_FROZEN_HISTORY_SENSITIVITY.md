# 17_ROLLING_VS_FROZEN_HISTORY_SENSITIVITY — ĐỘ NHẠY CHÍNH SÁCH LỊCH SỬ ROLLING AS-OF VS FROZEN

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## So sánh Rolling As-of vs Frozen History (cutoff = end of Validation `2018-06-19 08:36:58`)

| Ablation_Variant | Model_ID | Freeze_Cutoff | Rolling_Seller_ColdStart_Rate | Frozen_Seller_ColdStart_Rate | Rolling_Route_ColdStart_Rate | Frozen_Route_ColdStart_Rate | AP_Rolling | AP_Frozen_History | Delta_AP_Frozen_Minus_Rolling | ROC_Rolling | ROC_Frozen_History | Brier_Rolling | Brier_Frozen_History | F1_Rolling | F1_Frozen_History | Alert_Rate_Rolling | Alert_Rate_Frozen | Max_Abs_Score_Diff | Alert_Flip_Rate | Epistemic_Status | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | random_forest_a_after_tuning | 2018-06-19 08:36:58 | 0.042269 | 0.128572 | 0.001200 | 0.001341 | 0.171554 | 0.171554 | 0.000000 | 0.585716 | 0.585716 | 0.085264 | 0.085264 | 0.216435 | 0.216435 | 0.148049 | 0.148049 | 0.000000 | 0.000000 | PRE_REGISTERED_DESCRIPTIVE | Negative-control: Variant A ignores historical features -> Max_Abs_Score_Diff < 1e-12 |
| B1 | exp02_ablation_rf_b1 | 2018-06-19 08:36:58 | 0.042269 | 0.128572 | 0.001200 | 0.001341 | 0.165841 | 0.167056 | 0.001214 | 0.590772 | 0.591826 | 0.086713 | 0.086692 | 0.203886 | 0.204417 | 0.154753 | 0.153412 | 0.078010 | 0.014466 | PRE_REGISTERED_DESCRIPTIVE | History frozen at end of Validation |
| B2 | exp02_ablation_rf_b2 | 2018-06-19 08:36:58 | 0.042269 | 0.128572 | 0.001200 | 0.001341 | 0.159567 | 0.162091 | 0.002524 | 0.570592 | 0.574315 | 0.088008 | 0.087608 | 0.194021 | 0.196563 | 0.144944 | 0.138240 | 0.051721 | 0.012631 | PRE_REGISTERED_DESCRIPTIVE | History frozen at end of Validation |
| B3 | random_forest_b_after_tuning | 2018-06-19 08:36:58 | 0.042269 | 0.128572 | 0.001200 | 0.001341 | 0.159390 | 0.161448 | 0.002058 | 0.574508 | 0.579048 | 0.089438 | 0.089260 | 0.199304 | 0.202811 | 0.188131 | 0.185308 | 0.063127 | 0.022722 | PRE_REGISTERED_DESCRIPTIVE | History frozen at end of Validation |
