# 10_FEATURE_SCORE_AND_CALIBRATION_DRIFT_REPORT — DRIFT ĐẶC TRƯNG, SCORE DRIFT, PREVALENCE & CALIBRATION SHIFT (W57)

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## Prevalence Shift

| Population | N_Orders | Positive_Count | Negative_Count | Positive_Prevalence | Min_T1 | Max_T1 |
| --- | --- | --- | --- | --- | --- | --- |
| Effective_Train | 62654 | 8505 | 54149 | 0.135746 | 2016-09-15 12:16:38 | 2018-04-09 14:55:15 |
| Effective_Validation | 11560 | 1260 | 10300 | 0.108997 | 2018-04-12 15:35:25 | 2018-06-14 18:58:12 |
| Nominal_Test | 14171 | 1358 | 12813 | 0.095830 | 2018-06-19 08:56:46 | 2018-08-29 15:10:26 |

## Score Drift (Val → Test)

| Model_ID | Val_Score_Mean | Test_Score_Mean | Val_Score_Median | Test_Score_Median | Val_Score_P90 | Test_Score_P90 | Val_Alert_Rate | Test_Alert_Rate | Alert_Rate_Shift | Score_PSI_Val_to_Test | PSI_Heuristic_Band | W57_Disclaimer |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dummy_prior | 0.135746 | 0.135746 | 0.135746 | 0.135746 | 0.135746 | 0.135746 | 1.000000 | 1.000000 | 0.000000 | 0.000000 | STABLE (<0.10 heuristic) | Low score PSI does NOT prove absence of concept drift |
| random_forest_a_after_tuning | 0.128354 | 0.123527 | 0.114665 | 0.110175 | 0.177850 | 0.169373 | 0.176384 | 0.148049 | -0.028335 | 0.020315 | STABLE (<0.10 heuristic) | Low score PSI does NOT prove absence of concept drift |
| random_forest_b_after_tuning | 0.154657 | 0.151885 | 0.140901 | 0.137343 | 0.248317 | 0.234522 | 0.207180 | 0.188131 | -0.019049 | 0.046539 | STABLE (<0.10 heuristic) | Low score PSI does NOT prove absence of concept drift |
| lightgbm_a_after_tuning | 0.115810 | 0.104990 | 0.098827 | 0.089841 | 0.177519 | 0.156550 | 0.201730 | 0.151789 | -0.049941 | 0.066918 | STABLE (<0.10 heuristic) | Low score PSI does NOT prove absence of concept drift |
| lightgbm_b_after_tuning | 0.369053 | 0.361118 | 0.372895 | 0.359581 | 0.601059 | 0.563087 | 0.229152 | 0.177687 | -0.051465 | 0.067114 | STABLE (<0.10 heuristic) | Low score PSI does NOT prove absence of concept drift |
| logistic_regression_a_after_tuning | 0.124707 | 0.097006 | 0.105756 | 0.081666 | 0.182562 | 0.138054 | 0.194031 | 0.070426 | -0.123606 | 0.613749 | HIGH (>=0.25 heuristic) | Low score PSI does NOT prove absence of concept drift |
| exp02_ablation_rf_b1 | 0.145025 | 0.137223 | 0.131591 | 0.123419 | 0.212519 | 0.201769 | 0.183218 | 0.154753 | -0.028465 | 0.037473 | STABLE (<0.10 heuristic) | Low score PSI does NOT prove absence of concept drift |
| exp02_ablation_rf_b2 | 0.141609 | 0.141001 | 0.130383 | 0.129867 | 0.228770 | 0.215868 | 0.159775 | 0.144944 | -0.014831 | 0.113294 | MODERATE (0.10-0.25 heuristic) | Low score PSI does NOT prove absence of concept drift |

## Calibration Shift (Uncalibrated DEC-041)

| Model_ID | Val_Prevalence | Test_Prevalence | Val_Mean_Pred | Test_Mean_Pred | Val_Abs_Cal_Gap | Test_Abs_Cal_Gap | Val_Brier | Test_Brier | Val_LogLoss | Test_LogLoss | Val_ECE_10Bin | Test_ECE_10Bin | Calibration_Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dummy_prior | 0.108997 | 0.095830 | 0.135746 | 0.135746 | 0.026749 | 0.039916 | 0.097832 | 0.088240 | 0.347650 | 0.323277 | 0.026749 | 0.039916 | Uncalibrated per DEC-041 |
| random_forest_a_after_tuning | 0.108997 | 0.095830 | 0.128354 | 0.123527 | 0.019358 | 0.027697 | 0.093723 | 0.085264 | 0.332147 | 0.311313 | 0.024703 | 0.029655 | Uncalibrated per DEC-041 |
| random_forest_b_after_tuning | 0.108997 | 0.095830 | 0.154657 | 0.151885 | 0.045661 | 0.056056 | 0.096548 | 0.089438 | 0.341867 | 0.326050 | 0.046983 | 0.056201 | Uncalibrated per DEC-041 |
| lightgbm_a_after_tuning | 0.108997 | 0.095830 | 0.115810 | 0.104990 | 0.006814 | 0.009160 | 0.093451 | 0.084750 | 0.330245 | 0.308378 | 0.008449 | 0.012071 | Uncalibrated per DEC-041 |
| lightgbm_b_after_tuning | 0.108997 | 0.095830 | 0.369053 | 0.361118 | 0.260056 | 0.265288 | 0.178831 | 0.170748 | 0.536572 | 0.521215 | 0.260056 | 0.265288 | Uncalibrated per DEC-041 |
| logistic_regression_a_after_tuning | 0.108997 | 0.095830 | 0.124707 | 0.097006 | 0.015710 | 0.001176 | 0.094367 | 0.084891 | 0.333243 | 0.308713 | 0.015739 | 0.013508 | Uncalibrated per DEC-041 |
| exp02_ablation_rf_b1 | 0.108997 | 0.095830 | 0.145025 | 0.137223 | 0.036028 | 0.041394 | 0.094804 | 0.086713 | 0.336240 | 0.316576 | 0.038624 | 0.042645 | Uncalibrated per DEC-041 |
| exp02_ablation_rf_b2 | 0.108997 | 0.095830 | 0.141609 | 0.141001 | 0.032613 | 0.045171 | 0.095229 | 0.088008 | 0.337664 | 0.321314 | 0.034545 | 0.045358 | Uncalibrated per DEC-041 |

## Top Numerical Feature PSI (Val → Test)

| Feature | Feature_Set_Scope | PSI_Fixed_Ref_Bins | KS_Stat | SMD_Vs_Ref | PSI_Heuristic_Band |
| --- | --- | --- | --- | --- | --- |
| purchase_month_sin | Set_A_Base | 23.073991 | 0.896107 | -4.469331 | HIGH (>=0.25 heuristic) |
| purchase_month | Set_A_Base | 13.716538 | 0.896107 | 4.029193 | HIGH (>=0.25 heuristic) |
| purchase_month_cos | Set_A_Base | 5.114282 | 0.455419 | 0.152896 | HIGH (>=0.25 heuristic) |
| route_hist_late_count | Set_B_History_Only | 3.989779 | 0.418203 | 0.129856 | HIGH (>=0.25 heuristic) |
| route_hist_completed_delivery_count | Set_B_History_Only | 2.993628 | 0.359255 | 0.178961 | HIGH (>=0.25 heuristic) |
| route_hist_approved_order_count | Set_B_History_Only | 2.777210 | 0.359255 | 0.167608 | HIGH (>=0.25 heuristic) |
| route_hist_order_count_90d | Set_B_History_Only | 2.728628 | 0.245460 | -0.117093 | HIGH (>=0.25 heuristic) |
| route_hist_mean_delivery_hours | Set_B_History_Only | 1.845005 | 0.368655 | -0.061477 | HIGH (>=0.25 heuristic) |
| route_hist_mean_delay_days | Set_B_History_Only | 0.792392 | 0.278032 | -0.262775 | HIGH (>=0.25 heuristic) |
| route_hist_order_count_30d | Set_B_History_Only | 0.657947 | 0.217486 | -0.147220 | HIGH (>=0.25 heuristic) |
| route_hist_late_rate | Set_B_History_Only | 0.588458 | 0.249876 | -0.062254 | HIGH (>=0.25 heuristic) |
| estimated_delivery_window_days | Set_A_Base | 0.356870 | 0.238711 | -0.570963 | HIGH (>=0.25 heuristic) |
| remaining_promised_delivery_time_at_t1_days | Set_A_Base | 0.346721 | 0.237925 | -0.563911 | HIGH (>=0.25 heuristic) |
| approval_time_hours | Set_A_Base | 0.275298 | 0.196664 | -0.074202 | HIGH (>=0.25 heuristic) |
| seller_hist_mean_delay_days | Set_B_History_Only | 0.268750 | 0.223543 | -0.422304 | HIGH (>=0.25 heuristic) |

## Categorical JSD & Unseen Categories (Val → Test)

| Pair | Feature | Ref_Unique_Categories | Cmp_Unique_Categories | JS_Divergence | Ref_Missing_Rate | Cmp_Missing_Rate | Unseen_Category_Count | Unseen_Category_Order_Rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Val_to_Test | customer_state_clean | 27 | 27 | 0.001034 | 0.000000 | 0.000000 | 0 | 0.000000 |
| Val_to_Test | primary_seller_state | 18 | 19 | 0.002798 | 0.000000 | 0.000000 | 1 | 0.000141 |
| Val_to_Test | route_pair | 233 | 286 | 0.010363 | 0.000000 | 0.000000 | 80 | 0.010303 |
| Val_to_Test | primary_category_english | 70 | 68 | 0.006799 | 0.000000 | 0.000000 | 2 | 0.000212 |
| Val_to_Test | primary_payment_type | 4 | 4 | 0.004156 | 0.000000 | 0.000000 | 0 | 0.000000 |
