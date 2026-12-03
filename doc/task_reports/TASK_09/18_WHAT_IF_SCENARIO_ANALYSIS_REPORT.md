# 18_WHAT_IF_SCENARIO_ANALYSIS_REPORT — PHÂN TÍCH WHAT-IF HỢP LỆ TẠI `T1` (PHI NHÂN QUẢ)

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## 8 Case đại diện trên Test

| Case_ID | Base_Order_ID | Selection_Reason | Error_Type_OptF1 | Original_Score | Original_Pred | Base_Price | Base_Freight | Base_N_Items | Epistemic_Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CASE_01_TP_HIGH | 01cce1175ac3c4a450e3a0f856d02734 | True Positive High Risk | TP | 0.348597 | 1 | 96.230000 | 27.510000 | 2 | POST_HOC_EXPLORATORY |
| CASE_02_TP_NEAR_THR | 00526a9d4ebde463baee25f386963ddc | True Positive Near Threshold | TP | 0.167485 | 1 | 135.560000 | 33.600000 | 4 | POST_HOC_EXPLORATORY |
| CASE_03_FP_HIGH | 013a98b3a668bcef05b98898177f6923 | False Positive High Score | FP | 0.379678 | 1 | 152.000000 | 46.700000 | 2 | POST_HOC_EXPLORATORY |
| CASE_04_FP_NEAR_THR | 0025c5d1a8ca53a240ec2634bb4492ea | False Positive Near Threshold | FP | 0.157678 | 1 | 390.000000 | 29.390000 | 1 | POST_HOC_EXPLORATORY |
| CASE_05_FN_LOW_SCORE | 00995d799817ecc3bd2abd8fbe59c430 | False Negative Low Score (Post-Outcome Late) | FN | 0.098174 | 0 | 49.900000 | 12.920000 | 1 | POST_HOC_EXPLORATORY |
| CASE_06_FN_NEAR_THR | 00ad1a02d4d9decad15c7e8f8a9470cc | False Negative Near Threshold | FN | 0.143032 | 0 | 49.000000 | 19.250000 | 1 | POST_HOC_EXPLORATORY |
| CASE_07_TN_SAFE | 00c47cfa491ef55779ec7557673087fc | True Negative Low Score Single Seller | TN | 0.072996 | 0 | 59.000000 | 13.070000 | 1 | POST_HOC_EXPLORATORY |
| CASE_08_MULTI_SELLER | 02c9fa29186a8d00b3e73d3837ea40e5 | Multi-Seller Order in Test | TP | 0.335180 | 1 | 44.990000 | 36.500000 | 2 | POST_HOC_EXPLORATORY |

## Tóm tắt thay đổi Score theo kịch bản

| Scenario_ID | Scenario_Kind | Cases_Evaluated | Mean_Delta_Score | Min_Delta_Score | Max_Delta_Score | Alert_Flips |
| --- | --- | --- | --- | --- | --- | --- |
| COMBINED_HIGHER_FREIGHT_SHORTER_LEAD | Multi-variable | 8 | 0.008294 | -0.001389 | 0.020124 | 1 |
| FREIGHT_MINUS_20 | One-at-a-time | 8 | -0.004380 | -0.017151 | 0.003742 | 1 |
| FREIGHT_PLUS_20 | One-at-a-time | 8 | 0.003470 | -0.002598 | 0.011331 | 0 |
| INSTALLMENTS_SET_10 | One-at-a-time | 8 | 0.001551 | -0.007338 | 0.007319 | 0 |
| LEAD_TIME_MINUS_5D | One-at-a-time | 8 | 0.005064 | -0.002064 | 0.014488 | 1 |
| LEAD_TIME_PLUS_5D | One-at-a-time | 8 | -0.001180 | -0.010154 | 0.007183 | 1 |
| PRICE_MINUS_20 | One-at-a-time | 8 | -0.008042 | -0.032040 | 0.000103 | 1 |
| PRICE_PLUS_20 | One-at-a-time | 8 | 0.003639 | -0.008153 | 0.013296 | 1 |

## Alert Flips quan sát được & Validation Guard

| Case_ID | Base_Order_ID | Scenario_ID | Scenario_Kind | Original_Score | Scenario_Score | Delta_Score | Original_Prediction | Scenario_Prediction | Alert_Flip | Validity_Status | Out_Of_Distribution_Flag | Model_SHA256 | Locked_Threshold | Interpretation_Limitation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CASE_04_FP_NEAR_THR | 0025c5d1a8ca53a240ec2634bb4492ea | FREIGHT_MINUS_20 | One-at-a-time | 0.157678 | 0.146528 | -0.011150 | 1 | 0 | True | VALID | IN_SUPPORT | 8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c | 0.154767 | Hypothetical T1 score sensitivity ONLY; NOT causal or counterfactual ground truth |
| CASE_04_FP_NEAR_THR | 0025c5d1a8ca53a240ec2634bb4492ea | PRICE_MINUS_20 | One-at-a-time | 0.157678 | 0.147903 | -0.009775 | 1 | 0 | True | VALID | IN_SUPPORT | 8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c | 0.154767 | Hypothetical T1 score sensitivity ONLY; NOT causal or counterfactual ground truth |
| CASE_04_FP_NEAR_THR | 0025c5d1a8ca53a240ec2634bb4492ea | PRICE_PLUS_20 | One-at-a-time | 0.157678 | 0.154059 | -0.003618 | 1 | 0 | True | VALID | IN_SUPPORT | 8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c | 0.154767 | Hypothetical T1 score sensitivity ONLY; NOT causal or counterfactual ground truth |
| CASE_04_FP_NEAR_THR | 0025c5d1a8ca53a240ec2634bb4492ea | LEAD_TIME_PLUS_5D | One-at-a-time | 0.157678 | 0.147524 | -0.010154 | 1 | 0 | True | VALID | IN_SUPPORT | 8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c | 0.154767 | Hypothetical T1 score sensitivity ONLY; NOT causal or counterfactual ground truth |
| CASE_06_FN_NEAR_THR | 00ad1a02d4d9decad15c7e8f8a9470cc | LEAD_TIME_MINUS_5D | One-at-a-time | 0.143032 | 0.157520 | 0.014488 | 0 | 1 | True | VALID | IN_SUPPORT | 8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c | 0.154767 | Hypothetical T1 score sensitivity ONLY; NOT causal or counterfactual ground truth |
| CASE_06_FN_NEAR_THR | 00ad1a02d4d9decad15c7e8f8a9470cc | COMBINED_HIGHER_FREIGHT_SHORTER_LEAD | Multi-variable | 0.143032 | 0.163156 | 0.020124 | 0 | 1 | True | VALID | IN_SUPPORT | 8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c | 0.154767 | Hypothetical T1 score sensitivity ONLY; NOT causal or counterfactual ground truth |

_Ghi chú: Tổng dòng kiểm tra input validation (gồm ca chặn giá trị âm): `65`._
