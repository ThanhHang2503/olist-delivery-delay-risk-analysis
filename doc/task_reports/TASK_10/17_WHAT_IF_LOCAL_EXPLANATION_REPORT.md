# 17_WHAT_IF_LOCAL_EXPLANATION_REPORT — HÒA GIẢI WHAT-IF LOCAL EXPLAINABILITY (PHI NHÂN QUẢ)

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

## Đăng ký kịch bản & Sai khác với TASK 09

| Case_ID | Base_Order_ID | Scenario_ID | Original_Score | Scenario_Score | Original_Alert | Scenario_Alert | Alert_Flipped | TASK09_Scenario_Score_Diff | Epistemic_Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CASE_04_FP_NEAR_THR | 0025c5d1a8ca53a240ec2634bb4492ea | FREIGHT_MINUS_20 | 0.157678 | 0.146528 | 1 | 0 | True | 0.000000 | POST_HOC_EXPLORATORY (NOT causal counterfactual outcome) |
| CASE_04_FP_NEAR_THR | 0025c5d1a8ca53a240ec2634bb4492ea | PRICE_MINUS_20 | 0.157678 | 0.147903 | 1 | 0 | True | 0.000000 | POST_HOC_EXPLORATORY (NOT causal counterfactual outcome) |
| CASE_06_FN_NEAR_THR | 00ad1a02d4d9decad15c7e8f8a9470cc | LEAD_TIME_MINUS_5D | 0.143032 | 0.157520 | 0 | 1 | True | 0.000000 | POST_HOC_EXPLORATORY (NOT causal counterfactual outcome) |
| CASE_04_FP_NEAR_THR | 0025c5d1a8ca53a240ec2634bb4492ea | LEAD_TIME_PLUS_5D | 0.157678 | 0.147524 | 1 | 0 | True | 0.000000 | POST_HOC_EXPLORATORY (NOT causal counterfactual outcome) |
| CASE_06_FN_NEAR_THR | 00ad1a02d4d9decad15c7e8f8a9470cc | COMBINED_HIGHER_FREIGHT_SHORTER_LEAD | 0.143032 | 0.163156 | 0 | 1 | True | 0.000000 | POST_HOC_EXPLORATORY (NOT causal counterfactual outcome) |
| CASE_07_TN_SAFE | 00c47cfa491ef55779ec7557673087fc | FREIGHT_PLUS_20 | 0.072996 | 0.084327 | 0 | 0 | False | 0.000000 | POST_HOC_EXPLORATORY (NOT causal counterfactual outcome) |

## Đối chiếu ΔScore vs ΣΔSHAP

| Case_ID | Scenario_ID | Base_Value | Original_Score | Scenario_Score | Delta_Score | Sum_Delta_SHAP_66 | Reconciliation_Error | Alert_Flipped |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CASE_04_FP_NEAR_THR | FREIGHT_MINUS_20 | 0.135798 | 0.157678 | 0.146528 | -0.011150 | -0.011150 | 0.000000 | True |
| CASE_04_FP_NEAR_THR | PRICE_MINUS_20 | 0.135798 | 0.157678 | 0.147903 | -0.009775 | -0.009775 | 0.000000 | True |
| CASE_06_FN_NEAR_THR | LEAD_TIME_MINUS_5D | 0.135798 | 0.143032 | 0.157520 | 0.014488 | 0.014488 | 0.000000 | True |
| CASE_04_FP_NEAR_THR | LEAD_TIME_PLUS_5D | 0.135798 | 0.157678 | 0.147524 | -0.010154 | -0.010154 | 0.000000 | True |
| CASE_06_FN_NEAR_THR | COMBINED_HIGHER_FREIGHT_SHORTER_LEAD | 0.135798 | 0.143032 | 0.163156 | 0.020124 | 0.020124 | 0.000000 | True |
| CASE_07_TN_SAFE | FREIGHT_PLUS_20 | 0.135798 | 0.072996 | 0.084327 | 0.011331 | 0.011331 | 0.000000 | False |

## Kiểm chứng Additivity What-If

| Case_ID | Scenario_ID | Orig_Additivity_Error | Scenario_Additivity_Error | Delta_Reconciliation_Error | Status |
| --- | --- | --- | --- | --- | --- |
| CASE_04_FP_NEAR_THR | FREIGHT_MINUS_20 | 0.000000 | 0.000000 | 0.000000 | PASS |
| CASE_04_FP_NEAR_THR | PRICE_MINUS_20 | 0.000000 | 0.000000 | 0.000000 | PASS |
| CASE_06_FN_NEAR_THR | LEAD_TIME_MINUS_5D | 0.000000 | 0.000000 | 0.000000 | PASS |
| CASE_04_FP_NEAR_THR | LEAD_TIME_PLUS_5D | 0.000000 | 0.000000 | 0.000000 | PASS |
| CASE_06_FN_NEAR_THR | COMBINED_HIGHER_FREIGHT_SHORTER_LEAD | 0.000000 | 0.000000 | 0.000000 | PASS |
| CASE_07_TN_SAFE | FREIGHT_PLUS_20 | 0.000000 | 0.000000 | 0.000000 | PASS |
