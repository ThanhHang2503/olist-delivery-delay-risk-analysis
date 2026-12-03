# 19_BUSINESS_INSIGHTS_AND_TASK10_READINESS — TỔNG HỢP BUSINESS INSIGHTS, DELAY RETROSPECTIVE & SẴN SÀNG TASK 10

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## Độ trễ giao hàng hậu nghiệm theo TP/FP/FN/TN

| Error_Type_OptF1 | Delivery_Outcome_Group | Count | Median_Delay_Days | Mean_Delay_Days | Median_Processing_Hours | Median_Transit_Hours | Share_Within_Error_Type | Usage_Boundary |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FN | DELIVERED_LATE | 214 | 6.000000 | 7.817757 | 150.836250 | 157.068194 | 0.217480 | POST_OUTCOME_RETROSPECTIVE_ONLY_NOT_AT_T1 |
| FN | DELIVERED_ON_TIME_OR_EARLY | 770 | -10.000000 | -11.189610 | 46.137083 | 122.859583 | 0.782520 | POST_OUTCOME_RETROSPECTIVE_ONLY_NOT_AT_T1 |
| FP | DELIVERED_LATE | 31 | 2.000000 | 3.290323 | 85.583889 | 330.746667 | 0.017981 | POST_OUTCOME_RETROSPECTIVE_ONLY_NOT_AT_T1 |
| FP | DELIVERED_ON_TIME_OR_EARLY | 1693 | -13.000000 | -13.597165 | 44.425000 | 151.608056 | 0.982019 | POST_OUTCOME_RETROSPECTIVE_ONLY_NOT_AT_T1 |
| TN | DELIVERED_LATE | 297 | 2.000000 | 4.626263 | 85.607500 | 149.678611 | 0.026783 | POST_OUTCOME_RETROSPECTIVE_ONLY_NOT_AT_T1 |
| TN | DELIVERED_ON_TIME_OR_EARLY | 10787 | -10.000000 | -11.228794 | 42.111111 | 118.780000 | 0.972766 | POST_OUTCOME_RETROSPECTIVE_ONLY_NOT_AT_T1 |
| TN | MISSING_OR_UNDELIVERED | 5 | NaN | NaN | 44.863611 | NaN | 0.000451 | POST_OUTCOME_RETROSPECTIVE_ONLY_NOT_AT_T1 |
| TP | DELIVERED_LATE | 58 | 6.000000 | 7.689655 | 106.302083 | 388.990139 | 0.155080 | POST_OUTCOME_RETROSPECTIVE_ONLY_NOT_AT_T1 |
| TP | DELIVERED_ON_TIME_OR_EARLY | 316 | -13.000000 | -14.458861 | 46.060556 | 135.780694 | 0.844920 | POST_OUTCOME_RETROSPECTIVE_ONLY_NOT_AT_T1 |

## Review Conflict Sensitivity (`96` đơn xung đột)

| Cohort | N_Orders | Conflict_Orders | Positive_Prevalence | Main_AP | Main_ROC_AUC | Main_Brier |
| --- | --- | --- | --- | --- | --- | --- |
| Full_Test_Cohort (All 14,171) | 14171 | 1 | 0.095830 | 0.171554 | 0.585716 | 0.085264 |
| Excluding_Binary_Conflict_Orders | 14170 | 0 | 0.095766 | 0.171531 | 0.585658 | 0.085215 |

## Error-Driven Insights (`TASK 09` -> `TASK 10`)

| Insight_ID | Finding | Population | Evidence | Metric | Actionability_Class | Limitation | Next_Step_TASK10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INS-09-01 | T1 Information Ceiling drives False Negatives linked with unforeseen post-approval delays | Nominal Test FN (n=984) vs TP (n=374) | artifacts/error_analysis/advanced/error_delay_relationship.csv | Late_Share(FN)=21.75%, Late_Share(TP)=15.51% | POST_OUTCOME_ONLY_REQUIRES_T2_T3_MONITORING | Delivery delay occurs strictly after T1; not actionable pre-handoff without carrier-stage alerts. | Analyze top SHAP features distinguishing TP vs FN at T1. |
| INS-09-02 | Adding Seller & Route historical features (Feature Set B) did NOT improve AP on Test cohort | Nominal Test (14,171; 70 prediction days) | artifacts/experiments/exp_prop_02/bootstrap_ci_summary.csv | Delta_AP(B3-A)=-0.012163, 95% CI [-0.018716, -0.005795] | MODEL_FEATURE_GOVERNANCE_CONFIRMATORY | CI excludes practical >=0.005 gain; historical late-rates suffered from non-stationary prevalence shift (13.57% -> 9.58%). | Compare Set A feature stability vs Set B historical drift. |
| INS-09-03 | Main Model score PSI Val->Test is low (0.0203) while Prevalence dropped 1.32 pp -> uncalibrated over-prediction | Validation (11,560) vs Test (14,171) | artifacts/drift/calibration_shift_analysis.csv; artifacts/drift/score_drift_analysis.csv | Mean Score=0.1235 vs Test Prevalence=0.0958 (ECE=0.0297) | MONITOR_AND_RECALIBRATE_IN_FUTURE_HOLDOUT | Per DEC-041 no calibration applied on Test; PSI alone does not rule out concept drift. | Map SHAP partial dependence & UI calibration disclaimers. |
| INS-09-04 | Pure linear cost advantage depends heavily on Cost_FN / Cost_FP > 4.61x | Nominal Test (FP=1,724, FN=984) | artifacts/business/cost_analysis/business_cost_break_even.csv | Advantage Interval: 4.6096 < Cost_FN/Cost_FP < 11.2693 | SIMULATED_POLICY_MONITOR_ONLY | Relative assumed cost units only; lacks real Olist CSKH & return financial costs. | Translate precision/recall bands into practical operational playbook. |

## Cập nhật 28 Business Questions (`Q22–Q28`)

| Question_ID | Answer_Status | Assigned_Task | Result_Summary |
| --- | --- | --- | --- |
| Q22 | ANSWERED | TASK_08; TASK_09 | Random Forest (Feature Set A, After-Tuning) dẫn đầu cả Validation (AP=0.216009) lẫn Test (AP=0.171554, ROC-AUC=0.585716, Opt F1+=0.216435). |
| Q23 | ANSWERED | TASK_08; TASK_09 | Dẫn đầu Val & Test AP không làm tròn, Brier thấp (0.085264), PSI thấp (0.0203), không phụ thuộc dữ liệu lịch sử (EXP-PROP-02 Delta_AP B3-A âm). |
| Q24 | PENDING_TASK_10 | TASK_10 | Global SHAP & Permutation Importance thực hiện chuyên sâu tại TASK 10 (ngoài phạm vi TASK 09). |
| Q25 | PENDING_TASK_10 | TASK_10; TASK_11 | Local SHAP waterfall giải thích từng đơn hàng thực hiện tại TASK 10 và hiển thị Trang 4 Streamlit ở TASK 11. |
| Q26 | ANSWERED | TASK_09 | Đã phân tách chi tiết TP=374, FP=1,724, FN=984, TN=11,089 cùng FNR/FPR/Contribution theo bang, tuyến, khoảng cách, danh mục, đa người bán và độ trễ hậu nghiệm. |
| Q27 | ANSWERED | TASK_09 | Đã phân tích đánh đổi threshold [0,1], Top-K Capacity (1-30%) và hòa vốn chi phí giả định (lợi thế Main Model trong khoảng 4.61 < Cost_FN/Cost_FP < 11.27). |
| Q28 | PARTIALLY_ANSWERED | TASK_09; TASK_11 | Đã kiểm chứng What-if T1 trên 8 case đại diện qua structured payload; giao diện tương tác đầy đủ hoàn tất ở TASK 11. |

## TASK 10 Readiness

| Item | Path | Status | For_Task | Contract_Rule |
| --- | --- | --- | --- | --- |
| Main_Model_Package | models/main_model/main_model.joblib | READY_LOCKED | TASK_10; TASK_11 | Do NOT retrain or alter threshold 0.1547673640213468 |
| Test_Error_Population_14171 | artifacts/error_analysis/main_model_test_error_population.parquet | READY_FROZEN | TASK_10; TASK_11 | Use TP/FP/FN/TN cases for Local SHAP selection |
| EXP02_Bootstrap_Summary | artifacts/experiments/exp_prop_02/bootstrap_ci_summary.csv | READY_VERIFIED | TASK_10; TASK_11 | Keep confirmatory B3-A negative result transparent |
| Error_Segment_Dashboard_Tables | artifacts/error_analysis/advanced/segment_error_metrics.csv | READY_DASHBOARD_SCHEMA | TASK_11 | Display denominator flags & sample sizes |
| Threshold_WhatIf_Simulation_Contract | artifacts/sensitivity/threshold_sensitivity_test.csv; artifacts/whatif/whatif_score_change_summary.csv | READY_SIMULATION_ONLY | TASK_11 | Simulators MUST NEVER overwrite locked threshold or canonical predictions |
