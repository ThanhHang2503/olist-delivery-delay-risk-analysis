"""Business Insights, Review-Conflict Sensitivity, BQ Coverage & TASK 10 Readiness (TASK 09.18-09.20)."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from src.evaluation.frozen_prediction_loader import load_verified_error_population
from src.evaluation.probability_evaluation import compute_probability_metrics
from src.utils.paths import resolve_project_path


def run_business_insight_and_readiness() -> dict[str, pd.DataFrame]:
    """Synthesize error-driven insights, 96-conflict sensitivity, Q01-Q28 updates & TASK 10 handoff."""
    adv_tbl_dir = resolve_project_path("artifacts/tables/advanced_analysis")
    adv_tbl_dir.mkdir(parents=True, exist_ok=True)
    err_df = load_verified_error_population()

    # 1. Pre-registered 96-review-conflict sensitivity on Test cohort
    conf_mask = pd.to_numeric(err_df["has_review_binary_conflict"], errors="coerce").fillna(0) > 0
    n_conf_test = int(conf_mask.sum())
    all_pm = compute_probability_metrics(err_df["y_true"], err_df["Y_Score_Main"])
    excl_df = err_df[~conf_mask]
    excl_pm = compute_probability_metrics(excl_df["y_true"], excl_df["Y_Score_Main"])
    conf_sens_df = pd.DataFrame(
        [
            {"Cohort": "Full_Test_Cohort (All 14,171)", "N_Orders": len(err_df), "Conflict_Orders": n_conf_test, "Positive_Prevalence": float(err_df["y_true"].mean()), "Main_AP": float(all_pm["average_precision"]), "Main_ROC_AUC": float(all_pm["roc_auc"]), "Main_Brier": float(all_pm["brier_score"])},
            {"Cohort": "Excluding_Binary_Conflict_Orders", "N_Orders": len(excl_df), "Conflict_Orders": 0, "Positive_Prevalence": float(excl_df["y_true"].mean()), "Main_AP": float(excl_pm["average_precision"]), "Main_ROC_AUC": float(excl_pm["roc_auc"]), "Main_Brier": float(excl_pm["brier_score"])},
        ]
    )
    conf_sens_df.to_csv(adv_tbl_dir / "review_conflict_sensitivity_test.csv", index=False, encoding="utf-8")

    # 2. Error-driven business insights with actionability & limitations
    delay_rel = pd.read_csv(resolve_project_path("artifacts/error_analysis/advanced/error_delay_relationship.csv"))
    ci_df = pd.read_csv(resolve_project_path("artifacts/experiments/exp_prop_02/bootstrap_ci_summary.csv"))
    prim_ci = ci_df[ci_df["Contrast_ID"] == "B3_minus_A"].iloc[0]
    fn_late = delay_rel[(delay_rel["Error_Type_OptF1"] == "FN") & (delay_rel["Delivery_Outcome_Group"] == "DELIVERED_LATE")]
    fn_late_share = float(fn_late["Share_Within_Error_Type"].iloc[0]) if len(fn_late) else 0.0
    tp_late = delay_rel[(delay_rel["Error_Type_OptF1"] == "TP") & (delay_rel["Delivery_Outcome_Group"] == "DELIVERED_LATE")]
    tp_late_share = float(tp_late["Share_Within_Error_Type"].iloc[0]) if len(tp_late) else 0.0

    insights = [
        {
            "Insight_ID": "INS-09-01",
            "Finding": "T1 Information Ceiling drives False Negatives linked with unforeseen post-approval delays",
            "Population": "Nominal Test FN (n=984) vs TP (n=374)",
            "Evidence": "artifacts/error_analysis/advanced/error_delay_relationship.csv",
            "Metric": f"Late_Share(FN)={fn_late_share:.2%}, Late_Share(TP)={tp_late_share:.2%}",
            "Actionability_Class": "POST_OUTCOME_ONLY_REQUIRES_T2_T3_MONITORING",
            "Limitation": "Delivery delay occurs strictly after T1; not actionable pre-handoff without carrier-stage alerts.",
            "Next_Step_TASK10": "Analyze top SHAP features distinguishing TP vs FN at T1.",
        },
        {
            "Insight_ID": "INS-09-02",
            "Finding": "Adding Seller & Route historical features (Feature Set B) did NOT improve AP on Test cohort",
            "Population": "Nominal Test (14,171; 70 prediction days)",
            "Evidence": "artifacts/experiments/exp_prop_02/bootstrap_ci_summary.csv",
            "Metric": f"Delta_AP(B3-A)={prim_ci['Original_Point_Estimate']:.6f}, 95% CI [{prim_ci['CI95_Lower']:.6f}, {prim_ci['CI95_Upper']:.6f}]",
            "Actionability_Class": "MODEL_FEATURE_GOVERNANCE_CONFIRMATORY",
            "Limitation": "CI excludes practical >=0.005 gain; historical late-rates suffered from non-stationary prevalence shift (13.57% -> 9.58%).",
            "Next_Step_TASK10": "Compare Set A feature stability vs Set B historical drift.",
        },
        {
            "Insight_ID": "INS-09-03",
            "Finding": "Main Model score PSI Val->Test is low (0.0203) while Prevalence dropped 1.32 pp -> uncalibrated over-prediction",
            "Population": "Validation (11,560) vs Test (14,171)",
            "Evidence": "artifacts/drift/calibration_shift_analysis.csv; artifacts/drift/score_drift_analysis.csv",
            "Metric": "Mean Score=0.1235 vs Test Prevalence=0.0958 (ECE=0.0297)",
            "Actionability_Class": "MONITOR_AND_RECALIBRATE_IN_FUTURE_HOLDOUT",
            "Limitation": "Per DEC-041 no calibration applied on Test; PSI alone does not rule out concept drift.",
            "Next_Step_TASK10": "Map SHAP partial dependence & UI calibration disclaimers.",
        },
        {
            "Insight_ID": "INS-09-04",
            "Finding": "Pure linear cost advantage depends heavily on Cost_FN / Cost_FP > 4.61x",
            "Population": "Nominal Test (FP=1,724, FN=984)",
            "Evidence": "artifacts/business/cost_analysis/business_cost_break_even.csv",
            "Metric": "Advantage Interval: 4.6096 < Cost_FN/Cost_FP < 11.2693",
            "Actionability_Class": "SIMULATED_POLICY_MONITOR_ONLY",
            "Limitation": "Relative assumed cost units only; lacks real Olist CSKH & return financial costs.",
            "Next_Step_TASK10": "Translate precision/recall bands into practical operational playbook.",
        },
    ]
    ins_df = pd.DataFrame(insights)
    ins_df.to_csv(adv_tbl_dir / "error_driven_business_insights.csv", index=False, encoding="utf-8")

    # 3. Update Q22-Q28 in business_question_coverage.csv cleanly without losing Q01-Q21 or faking Q24/Q25 (SHAP belongs to TASK 10!)
    bq = pd.read_csv(resolve_project_path("data/metadata/business_question_analysis_v3.csv"))
    bq_updates = {
        "Q22": ("ANSWERED", "TASK_08; TASK_09", "Random Forest (Feature Set A, After-Tuning) dẫn đầu cả Validation (AP=0.216009) lẫn Test (AP=0.171554, ROC-AUC=0.585716, Opt F1+=0.216435).", "artifacts/metrics/final_evaluation/test_official_17_states_metrics.csv"),
        "Q23": ("ANSWERED", "TASK_08; TASK_09", "Dẫn đầu Val & Test AP không làm tròn, Brier thấp (0.085264), PSI thấp (0.0203), không phụ thuộc dữ liệu lịch sử (EXP-PROP-02 Delta_AP B3-A âm).", "doc/experiments/MAIN_MODEL_SELECTION_DECISION.md; artifacts/experiments/exp_prop_02/bootstrap_ci_summary.csv"),
        "Q24": ("PENDING_TASK_10", "TASK_10", "Global SHAP & Permutation Importance thực hiện chuyên sâu tại TASK 10 (ngoài phạm vi TASK 09).", "artifacts/tables/advanced_analysis/task10_readiness_register.csv"),
        "Q25": ("PENDING_TASK_10", "TASK_10; TASK_11", "Local SHAP waterfall giải thích từng đơn hàng thực hiện tại TASK 10 và hiển thị Trang 4 Streamlit ở TASK 11.", "artifacts/tables/advanced_analysis/task10_readiness_register.csv"),
        "Q26": ("ANSWERED", "TASK_09", "Đã phân tách chi tiết TP=374, FP=1,724, FN=984, TN=11,089 cùng FNR/FPR/Contribution theo bang, tuyến, khoảng cách, danh mục, đa người bán và độ trễ hậu nghiệm.", "artifacts/error_analysis/advanced/segment_error_metrics.csv"),
        "Q27": ("ANSWERED", "TASK_09", "Đã phân tích đánh đổi threshold [0,1], Top-K Capacity (1-30%) và hòa vốn chi phí giả định (lợi thế Main Model trong khoảng 4.61 < Cost_FN/Cost_FP < 11.27).", "artifacts/sensitivity/threshold_sensitivity_test.csv; artifacts/business/cost_analysis/business_cost_break_even.csv"),
        "Q28": ("PARTIALLY_ANSWERED", "TASK_09; TASK_11", "Đã kiểm chứng What-if T1 trên 8 case đại diện qua structured payload; giao diện tương tác đầy đủ hoàn tất ở TASK 11.", "artifacts/whatif/whatif_score_change_summary.csv"),
    }
    for qid, (st, tsk, summ, ev) in bq_updates.items():
        mask = bq["Question_ID"] == qid
        bq.loc[mask, "Answer_Status"] = st
        bq.loc[mask, "Assigned_Task"] = tsk
        bq.loc[mask, "Result_Summary"] = summ
        bq.loc[mask, "Evidence_Table"] = ev
    bq.to_csv(adv_tbl_dir / "business_question_coverage.csv", index=False, encoding="utf-8")
    bq.to_csv(resolve_project_path("data/metadata/business_question_analysis_v4.csv"), index=False, encoding="utf-8")

    # 4. TASK 10 Readiness & Streamlit UI Contract Register
    ready_df = pd.DataFrame(
        [
            {"Item": "Main_Model_Package", "Path": "models/main_model/main_model.joblib", "Status": "READY_LOCKED", "For_Task": "TASK_10; TASK_11", "Contract_Rule": "Do NOT retrain or alter threshold 0.1547673640213468"},
            {"Item": "Test_Error_Population_14171", "Path": "artifacts/error_analysis/main_model_test_error_population.parquet", "Status": "READY_FROZEN", "For_Task": "TASK_10; TASK_11", "Contract_Rule": "Use TP/FP/FN/TN cases for Local SHAP selection"},
            {"Item": "EXP02_Bootstrap_Summary", "Path": "artifacts/experiments/exp_prop_02/bootstrap_ci_summary.csv", "Status": "READY_VERIFIED", "For_Task": "TASK_10; TASK_11", "Contract_Rule": "Keep confirmatory B3-A negative result transparent"},
            {"Item": "Error_Segment_Dashboard_Tables", "Path": "artifacts/error_analysis/advanced/segment_error_metrics.csv", "Status": "READY_DASHBOARD_SCHEMA", "For_Task": "TASK_11", "Contract_Rule": "Display denominator flags & sample sizes"},
            {"Item": "Threshold_WhatIf_Simulation_Contract", "Path": "artifacts/sensitivity/threshold_sensitivity_test.csv; artifacts/whatif/whatif_score_change_summary.csv", "Status": "READY_SIMULATION_ONLY", "For_Task": "TASK_11", "Contract_Rule": "Simulators MUST NEVER overwrite locked threshold or canonical predictions"},
        ]
    )
    ready_df.to_csv(adv_tbl_dir / "task10_readiness_register.csv", index=False, encoding="utf-8")
    return {"conflict": conf_sens_df, "insights": ins_df, "bq": bq, "readiness": ready_df}
