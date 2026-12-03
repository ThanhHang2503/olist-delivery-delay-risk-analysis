"""Train -> CV -> Validation -> Test Generalization & Distribution Drift Analysis (TASK 08.13)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.evaluation.probability_evaluation import compute_probability_metrics
from src.utils.paths import resolve_project_path


def _compute_psi(expected: np.ndarray, actual: np.ndarray, bins: int = 10) -> float:
    """Population Stability Index (PSI) between Validation scores (expected) and Test scores (actual)."""
    qs = np.linspace(0, 1, bins + 1)
    edges = np.quantile(expected, qs)
    edges[0] = -np.inf
    edges[-1] = np.inf
    # Deduplicate edges gracefully if concentrated predictions (e.g. Dummy / shallow DT)
    edges = np.unique(edges)
    if len(edges) < 3:
        return 0.0
    exp_cnt, _ = np.histogram(expected, bins=edges)
    act_cnt, _ = np.histogram(actual, bins=edges)
    exp_pct = np.clip(exp_cnt / max(len(expected), 1), 1e-6, None)
    act_pct = np.clip(act_cnt / max(len(actual), 1), 1e-6, None)
    return float(np.sum((act_pct - exp_pct) * np.log(act_pct / exp_pct)))


def run_generalization_and_drift_analysis() -> dict[str, Any]:
    """Compare Train / CV / Effective Validation / Test generalization and temporal score drift."""
    met_dir = resolve_project_path("artifacts/metrics/final_evaluation")
    val_gen = pd.read_csv(resolve_project_path("artifacts/metrics/trained/generalization_gap_analysis.csv"))
    val_reg = pd.read_csv(resolve_project_path("artifacts/metrics/model_comparison_registry.csv"))
    test_all = pd.read_csv(met_dir / "test_all_models_metrics.csv")

    t_opt = test_all[(test_all["Include_In_17_Official_Eval"] == True) & (test_all["Threshold_Protocol"] == "opt_f1_positive")].copy()
    v_opt16 = val_gen.set_index("Model_ID")
    d_val_row = val_reg[(val_reg["Model_ID"] == "dummy_prior") & (val_reg["Threshold_Protocol"] == "BASELINE_THRESHOLD_ONLY_MAX_F1")].iloc[0]
    d_tr_df = pd.read_parquet(resolve_project_path("artifacts/predictions/baseline/baseline_train_predictions.parquet"))
    d_tr_ap = compute_probability_metrics(d_tr_df["y_true"], d_tr_df["y_score_prior"])["average_precision"]

    gen_rows = []
    drift_rows = []
    for _, tr_r in t_opt.iterrows():
        mid = str(tr_r["Model_ID"])
        test_pred = pd.read_parquet(resolve_project_path(f"artifacts/predictions/final_evaluation/{mid}_test_predictions.parquet"))

        if mid == "dummy_prior":
            tr_ap = float(d_tr_ap)
            tr_prev = float(d_tr_df["y_true"].mean())
            cv_ap = float(d_val_row["CV_AP_Mean"])
            cv_std = float(d_val_row["CV_AP_Std"])
            val_ap = float(d_val_row["Average_Precision"])
            val_prev = float(0.10899653979238755)
            val_roc = float(d_val_row["ROC_AUC"])
            val_brier = float(d_val_row["Brier_Score"])
            val_f1_opt = float(d_val_row["F1_Positive"])
            val_scores = pd.read_parquet(resolve_project_path("artifacts/predictions/baseline/baseline_validation_predictions.parquet"))["y_score_prior"].to_numpy()
        else:
            vg = v_opt16.loc[mid]
            vr_opt = val_reg[(val_reg["Task_ID"] == "TASK_07") & (val_reg["Model_ID"] == mid) & (val_reg["Threshold_Protocol"] == "opt_f1_positive")].iloc[0]
            tr_ap = float(vg["Train_AP"])
            tr_prev = float(vg["Train_Prevalence"])
            cv_ap = float(vg["CV_Mean_AP"])
            cv_std = float(vg["CV_Std_AP"])
            val_ap = float(vg["Val_AP"])
            val_prev = float(vg["Val_Prevalence"])
            val_roc = float(vg["Val_ROC_AUC"])
            val_brier = float(vr_opt["Brier_Score"])
            val_f1_opt = float(vr_opt["F1_Positive"])
            val_scores = pd.read_parquet(resolve_project_path(f"artifacts/predictions/trained/{mid}_val_predictions.parquet"))["Y_Score"].to_numpy()

        test_ap = float(tr_r["Test_AP"])
        test_prev = float(tr_r["Test_Prevalence"])
        test_scores = test_pred["Y_Score"].to_numpy(dtype="float64")
        psi = _compute_psi(val_scores, test_scores)

        gen_rows.append(
            {
                "Model_ID": mid,
                "Model_Family": tr_r["Model_Family"],
                "Feature_Set": tr_r["Feature_Set"],
                "Training_Stage": tr_r["Training_Stage"],
                "Is_Locked_Main_Model": bool(tr_r["Is_Locked_Main_Model"]),
                "Train_AP": tr_ap,
                "CV_Mean_AP": cv_ap,
                "CV_Std_AP": cv_std,
                "Val_AP": val_ap,
                "Test_AP": test_ap,
                "Train_Minus_Test_AP": tr_ap - test_ap,
                "CV_Minus_Test_AP": cv_ap - test_ap,
                "Val_Minus_Test_AP": val_ap - test_ap,
                "Train_AP_Lift": tr_ap - tr_prev,
                "Val_AP_Lift": val_ap - val_prev,
                "Test_AP_Lift": test_ap - test_prev,
                "Val_ROC_AUC": val_roc,
                "Test_ROC_AUC": float(tr_r["Test_ROC_AUC"]),
                "Val_Brier": val_brier,
                "Test_Brier": float(tr_r["Test_Brier_Score"]),
                "Val_F1_Opt": val_f1_opt,
                "Test_F1_Opt": float(tr_r["Test_F1_Pos"]),
            }
        )
        drift_rows.append(
            {
                "Model_ID": mid,
                "Is_Locked_Main_Model": bool(tr_r["Is_Locked_Main_Model"]),
                "Val_Prevalence": val_prev,
                "Test_Prevalence": test_prev,
                "Prevalence_Shift_Test_Minus_Val": test_prev - val_prev,
                "Val_Score_Mean": float(np.mean(val_scores)),
                "Test_Score_Mean": float(np.mean(test_scores)),
                "Score_Mean_Shift": float(np.mean(test_scores) - np.mean(val_scores)),
                "Val_Score_P90": float(np.quantile(val_scores, 0.90)),
                "Test_Score_P90": float(np.quantile(test_scores, 0.90)),
                "Score_PSI_Val_to_Test": psi,
                "PSI_Drift_Band": "STABLE (<0.10)" if psi < 0.10 else ("MODERATE (0.10-0.25)" if psi < 0.25 else "HIGH (>=0.25)"),
            }
        )

    gen_df = pd.DataFrame(gen_rows)
    gen_df.to_csv(met_dir / "train_cv_val_test_generalization.csv", index=False, encoding="utf-8")

    drift_df = pd.DataFrame(drift_rows)
    drift_df.to_csv(met_dir / "target_prevalence_and_score_drift.csv", index=False, encoding="utf-8")

    # Monthly Test stability for Locked Main Model
    main_pred = pd.read_parquet(resolve_project_path("artifacts/predictions/final_evaluation/random_forest_a_after_tuning_test_predictions.parquet"))
    main_pred["Year_Month"] = pd.to_datetime(main_pred["prediction_timestamp"]).dt.strftime("%Y-%m")
    m_rows = []
    for ym, grp in main_pred.groupby("Year_Month"):
        yt_m = grp["y_true"].to_numpy(dtype="int64")
        ys_m = grp["Y_Score"].to_numpy(dtype="float64")
        yp_m = grp["Y_Pred_OptF1"].to_numpy(dtype="int64")
        pm = compute_probability_metrics(yt_m, ys_m) if len(np.unique(yt_m)) > 1 else {"average_precision": np.nan, "roc_auc": np.nan, "brier_score": float(np.mean((ys_m - yt_m) ** 2))}
        tp = int(np.sum((yt_m == 1) & (yp_m == 1)))
        fp = int(np.sum((yt_m == 0) & (yp_m == 1)))
        fn = int(np.sum((yt_m == 1) & (yp_m == 0)))
        prec = tp / (tp + fp) if (tp + fp) > 0 else np.nan
        rec = tp / (tp + fn) if (tp + fn) > 0 else np.nan
        f1 = (2 * tp) / (2 * tp + fp + fn) if (2 * tp + fp + fn) > 0 else 0.0
        m_rows.append(
            {
                "Year_Month": ym,
                "N_Orders": len(grp),
                "Positive_Count": int(yt_m.sum()),
                "Prevalence": float(yt_m.mean()),
                "Mean_Score": float(np.mean(ys_m)),
                "Alert_Rate_OptF1": float(yp_m.mean()),
                "AP": pm["average_precision"],
                "ROC_AUC": pm["roc_auc"],
                "Brier_Score": pm["brier_score"],
                "Precision_OptF1": prec,
                "Recall_OptF1": rec,
                "F1_OptF1": f1,
            }
        )
    m_df = pd.DataFrame(m_rows).sort_values("Year_Month")
    m_df.to_csv(met_dir / "main_model_monthly_test_stability.csv", index=False, encoding="utf-8")

    return {
        "n_models": len(gen_df),
        "main_psi": float(drift_df.loc[drift_df["Model_ID"] == "random_forest_a_after_tuning", "Score_PSI_Val_to_Test"].iloc[0]),
    }
