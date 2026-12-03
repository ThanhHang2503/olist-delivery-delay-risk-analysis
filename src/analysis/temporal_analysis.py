"""Temporal Generalization Trajectory, Weekly/Monthly Stability & July 2018 Diagnostics (TASK 09.9)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.analysis.error_analysis import build_enriched_error_frame
from src.evaluation.probability_evaluation import compute_probability_metrics
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def run_temporal_analysis() -> dict[str, pd.DataFrame]:
    """Analyze Train->CV->Val->Test trajectory, monthly/weekly Test stability, and July 2018 mix shift."""
    df = build_enriched_error_frame()
    df["Prediction_TS"] = pd.to_datetime(df["prediction_timestamp"])
    df["Year_Month"] = df["Prediction_TS"].dt.strftime("%Y-%m")
    df["Week_Start"] = df["Prediction_TS"].dt.to_period("W").apply(lambda p: p.start_time.strftime("%Y-%m-%d"))

    # 1. Trajectory across 4 stages (Train -> CV -> Val -> Test) with W54 metrics
    gen_df = pd.read_csv(resolve_project_path("artifacts/metrics/final_evaluation/train_cv_val_test_generalization.csv"))
    main_g = gen_df[gen_df["Model_ID"] == "random_forest_a_after_tuning"].iloc[0]
    dummy_g = gen_df[gen_df["Model_ID"] == "dummy_prior"].iloc[0]

    traj_rows = [
        {"Stage": "Effective_Train (62,654)", "AP_Model": float(main_g["Train_AP"]), "AP_Dummy": float(dummy_g["Train_AP"]), "ROC_AUC": np.nan, "Brier_Score": np.nan},
        {"Stage": "5_Fold_Expanding_CV_Mean", "AP_Model": float(main_g["CV_Mean_AP"]), "AP_Dummy": float(dummy_g["CV_Mean_AP"]), "ROC_AUC": np.nan, "Brier_Score": np.nan},
        {"Stage": "Effective_Validation (11,560)", "AP_Model": float(main_g["Val_AP"]), "AP_Dummy": float(dummy_g["Val_AP"]), "ROC_AUC": float(main_g["Val_ROC_AUC"]), "Brier_Score": float(main_g["Val_Brier"])},
        {"Stage": "Nominal_Test (14,171)", "AP_Model": float(main_g["Test_AP"]), "AP_Dummy": float(dummy_g["Test_AP"]), "ROC_AUC": float(main_g["Test_ROC_AUC"]), "Brier_Score": float(main_g["Test_Brier"])},
    ]
    for r in traj_rows:
        r["Delta_AP"] = r["AP_Model"] - r["AP_Dummy"]
        r["AP_Lift_Ratio"] = r["AP_Model"] / r["AP_Dummy"]
        r["Relative_AP_Gain"] = r["Delta_AP"] / r["AP_Dummy"]
    traj_df = pd.DataFrame(traj_rows)

    # 2. Monthly & Weekly stability + Coverage notes (June partial starts 2018-06-19; August end date logged)
    def _slice_metrics(grp_df: pd.DataFrame, gran: str, label: str) -> dict:
        yt = grp_df["y_true"].to_numpy(dtype="int64")
        ys = grp_df["Y_Score_Main"].to_numpy(dtype="float64")
        yp = grp_df["Y_Pred_Main_OptF1"].to_numpy(dtype="int64")
        n_pos = int(yt.sum())
        n_neg = int(len(yt) - n_pos)
        both = n_pos > 0 and n_neg > 0
        pm = compute_probability_metrics(yt, ys) if both else {"average_precision": np.nan, "roc_auc": np.nan, "brier_score": float(np.mean((ys - yt) ** 2)), "log_loss": np.nan}
        tp = int(np.sum((yt == 1) & (yp == 1)))
        fp = int(np.sum((yt == 0) & (yp == 1)))
        fn = int(np.sum((yt == 1) & (yp == 0)))
        tn = int(np.sum((yt == 0) & (yp == 0)))
        return {
            "Granularity": gran,
            "Period": label,
            "Min_T1": str(grp_df["Prediction_TS"].min()),
            "Max_T1": str(grp_df["Prediction_TS"].max()),
            "N_Orders": len(grp_df),
            "N_Positive": n_pos,
            "Positive_Prevalence": float(yt.mean()),
            "AP": pm["average_precision"],
            "ROC_AUC": pm["roc_auc"],
            "Brier_Score": pm["brier_score"],
            "Log_Loss": pm["log_loss"],
            "Mean_Score": float(np.mean(ys)),
            "Alert_Rate": float(yp.mean()),
            "Precision_Pos": tp / (tp + fp) if (tp + fp) > 0 else np.nan,
            "Recall_Pos": tp / (tp + fn) if (tp + fn) > 0 else np.nan,
            "F1_Pos": (2 * tp) / (2 * tp + fp + fn) if (2 * tp + fp + fn) > 0 else np.nan,
            "TP": tp,
            "FP": fp,
            "FN": fn,
            "TN": tn,
            "Coverage_Note": "Partial Test start (from 2018-06-19 08:56:46)" if label == "2018-06" else ("Test end month" if label == "2018-08" else "Full period within Test"),
        }

    period_rows = []
    for ym, g in df.groupby("Year_Month"):
        period_rows.append(_slice_metrics(g, "Monthly", str(ym)))
    for wk, g in df.groupby("Week_Start"):
        period_rows.append(_slice_metrics(g, "Weekly", str(wk)))
    period_df = pd.DataFrame(period_rows)

    # 3. July 2018 Diagnostic Comparison vs June & August (descriptive covariates & post-outcome context)
    df["Is_July_2018"] = np.where(df["Year_Month"] == "2018-07", "2018-07 (Low AP=0.1461)", "2018-06 & 2018-08 Combined")
    diag_rows = []
    for grp_lbl, g in df.groupby("Is_July_2018"):
        has_del = pd.to_numeric(g["has_delivery_date_pair"], errors="coerce").fillna(0) > 0
        late_rate = float(g.loc[has_del, "is_late"].mean()) if has_del.any() else np.nan
        sp_share = float((g["customer_state_clean"] == "SP").mean())
        seller_sp_share = float((g["primary_seller_state"] == "SP").mean())
        unk_cat = float((g["primary_category_english"].astype(str) == "unknown").mean())
        diag_rows.append(
            {
                "Cohort_Group": grp_lbl,
                "N_Orders": len(g),
                "Positive_Prevalence": float(g["y_true"].mean()),
                "Main_AP": float(compute_probability_metrics(g["y_true"], g["Y_Score_Main"])["average_precision"]),
                "Main_Mean_Score": float(g["Y_Score_Main"].mean()),
                "Main_Alert_Rate": float(g["Y_Pred_Main_OptF1"].mean()),
                "Customer_State_SP_Share": sp_share,
                "Seller_State_SP_Share": seller_sp_share,
                "Multi_Seller_Rate": float(g["is_multi_seller"].mean()),
                "Missing_Distance_Rate": float(g["missing_distance_flag"].mean()) if "missing_distance_flag" in g.columns else np.nan,
                "Missing_Weight_Rate": float(g["missing_weight_flag"].mean()) if "missing_weight_flag" in g.columns else np.nan,
                "Unknown_Category_Rate": unk_cat,
                "Median_Order_Price": float(pd.to_numeric(g["total_price"], errors="coerce").median()),
                "Median_Freight": float(pd.to_numeric(g["total_freight"], errors="coerce").median()),
                "Median_Distance_Km": float(pd.to_numeric(g["primary_seller_distance_km"], errors="coerce").median()),
                "Median_Promised_Lead_Days": float(pd.to_numeric(g["remaining_promised_delivery_time_at_t1_days"], errors="coerce").median()),
                "PostOutcome_Delivered_Late_Rate": late_rate,
                "Interpretation_Boundary": "POST_HOC_DESCRIPTIVE_CORRELATION_NOT_PROVEN_CONCEPT_DRIFT",
            }
        )
    july_df = pd.DataFrame(diag_rows)

    out_dir = resolve_project_path("artifacts/drift")
    out_dir.mkdir(parents=True, exist_ok=True)
    traj_df.to_csv(out_dir / "temporal_performance_trajectory.csv", index=False, encoding="utf-8")
    period_df.to_csv(out_dir / "monthly_performance_diagnostics.csv", index=False, encoding="utf-8")
    july_df.to_csv(out_dir / "july_2018_diagnostic_comparison.csv", index=False, encoding="utf-8")
    return {"trajectory": traj_df, "periods": period_df, "july_diag": july_df}
