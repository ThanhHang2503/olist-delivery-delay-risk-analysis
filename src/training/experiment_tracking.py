"""Experiment Tracking, Baseline Registry & Candidate Comparison Registry (TASK 06.15)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import numpy as np
import pandas as pd

from src.utils.paths import resolve_project_path


def update_experiment_registry_baseline() -> pd.DataFrame:
    """Update data/metadata/experiment_registry.csv for completed TASK 06 baseline while keeping TASK 07/09 PLANNED."""
    reg_p = resolve_project_path("data/metadata/experiment_registry.csv")
    df = pd.read_csv(reg_p)

    mask_a = df["Experiment_ID"] == "EXP_TASK_06_DUMMY_CLASSIFIER_SET_A"
    mask_b = df["Experiment_ID"] == "EXP_TASK_06_DUMMY_CLASSIFIER_SET_B"

    if mask_a.any():
        df.loc[mask_a, "Model_Name"] = "Dummy Classifier (Prior)"
        df.loc[mask_a, "CV_Version"] = "EXPANDING_5FOLD_V1"
        df.loc[mask_a, "Hyperparameter_Config"] = "strategy=prior, random_state=42 (DEC-031)"
        df.loc[mask_a, "Threshold_Protocol"] = "REF_0.50_AND_OPT_F1_BASELINE_ONLY"
        df.loc[mask_a, "Status"] = "COMPLETED"
        df.loc[mask_a, "Evidence"] = "models/baseline/dummy_prior.joblib; artifacts/metrics/baseline/baseline_metrics.csv"

    if mask_b.any():
        df.loc[mask_b, "Model_Name"] = "Dummy Classifier (Prior) — Invariance Check"
        df.loc[mask_b, "CV_Version"] = "EXPANDING_5FOLD_V1"
        df.loc[mask_b, "Hyperparameter_Config"] = "strategy=prior, random_state=42 (DEC-031 shared single baseline)"
        df.loc[mask_b, "Threshold_Protocol"] = "INVARIANT_WITH_SET_A"
        df.loc[mask_b, "Status"] = "COMPLETED"
        df.loc[mask_b, "Evidence"] = "artifacts/tables/baseline/baseline_feature_set_invariance.csv"

    # Keep TASK 07 and TASK 09 strictly PLANNED
    df.loc[df["Task_ID"].isin(["TASK_07", "TASK_09"]), "Status"] = "PLANNED"
    df.to_csv(reg_p, index=False, encoding="utf-8")
    return df


def write_model_comparison_registry(
    *,
    eval_ref_val: dict[str, Any],
    eval_opt_val: dict[str, Any],
    cv_summary_df: pd.DataFrame,
    opt_threshold: float,
    fit_time_sec: float,
    inference_time_sec: float,
    model_size_bytes: int,
    peak_rss_mb: float,
) -> pd.DataFrame:
    """Create artifacts/metrics/model_comparison_registry.csv with real Dummy metrics and NOT_TRAINED placeholders for candidates."""
    out_p = resolve_project_path("artifacts/metrics/model_comparison_registry.csv")
    out_p.parent.mkdir(parents=True, exist_ok=True)

    cv_ap_row = cv_summary_df.loc[cv_summary_df["Metric_Name"] == "Average_Precision"]
    cv_ap_mean = float(cv_ap_row["Mean"].iloc[0]) if not cv_ap_row.empty else np.nan
    cv_ap_std = float(cv_ap_row["Std"].iloc[0]) if not cv_ap_row.empty else np.nan

    def _dummy_row(exp_id: str, thr_proto: str, thr_val: float, summary: dict[str, Any]) -> dict[str, Any]:
        return {
            "Experiment_ID": exp_id,
            "Task_ID": "TASK_06",
            "Model_ID": "dummy_prior",
            "Model_Name": "Dummy Classifier (Prior)",
            "Model_Family": "DUMMY_BASELINE",
            "Feature_Set": "A_B_INVARIANT",
            "Evaluation_Population": "Effective Validation",
            "Threshold_Protocol": thr_proto,
            "Threshold": float(thr_val),
            "Status": "COMPLETED",
            "Average_Precision": float(summary["average_precision"]),
            "ROC_AUC": float(summary["roc_auc"]),
            "Brier_Score": float(summary["brier_score"]),
            "Log_Loss": float(summary["log_loss"]),
            "Accuracy": float(summary["accuracy"]),
            "Balanced_Accuracy": float(summary["balanced_accuracy"]),
            "Recall_Positive": float(summary["recall_positive"]),
            "Precision_Positive": float(summary["precision_positive"]) if not np.isnan(summary["precision_positive"]) else np.nan,
            "F1_Positive": float(summary["f1_positive"]),
            "Macro_F1": float(summary["macro_f1"]),
            "Weighted_F1": float(summary["weighted_f1"]),
            "Specificity": float(summary["specificity"]),
            "FPR": float(summary["false_positive_rate"]),
            "FNR": float(summary["false_negative_rate"]),
            "CV_AP_Mean": cv_ap_mean,
            "CV_AP_Std": cv_ap_std,
            "Fit_Time_Sec": float(fit_time_sec),
            "Inference_Time_Sec": float(inference_time_sec),
            "Model_Size_Bytes": int(model_size_bytes),
            "Peak_RSS_MB": float(peak_rss_mb),
            "Notes": "DEC-031 official baseline; invariant across Set A and Set B",
        }

    rows: list[dict[str, Any]] = [
        _dummy_row("EXP-BASELINE-PRIOR-OUTER-REF050", "reference_0.50", 0.50, eval_ref_val["summary"]),
        _dummy_row("EXP-BASELINE-PRIOR-OUTER-OPTF1", "BASELINE_THRESHOLD_ONLY_MAX_F1", opt_threshold, eval_opt_val["summary"]),
    ]

    candidates = [
        ("logistic_regression", "Logistic Regression", "LINEAR"),
        ("decision_tree", "Decision Tree", "TREE"),
        ("random_forest", "Random Forest", "TREE"),
        ("lightgbm", "LightGBM", "TREE"),
    ]
    for mid, mname, fam in candidates:
        for fs in ["A", "B"]:
            rows.append(
                {
                    "Experiment_ID": f"EXP_TASK_07_{mid.upper()}_SET_{fs}",
                    "Task_ID": "TASK_07",
                    "Model_ID": mid,
                    "Model_Name": mname,
                    "Model_Family": fam,
                    "Feature_Set": fs,
                    "Evaluation_Population": "Effective Validation (Planned)",
                    "Threshold_Protocol": "PENDING_TASK_07_08",
                    "Threshold": np.nan,
                    "Status": "NOT_TRAINED",
                    "Average_Precision": np.nan,
                    "ROC_AUC": np.nan,
                    "Brier_Score": np.nan,
                    "Log_Loss": np.nan,
                    "Accuracy": np.nan,
                    "Balanced_Accuracy": np.nan,
                    "Recall_Positive": np.nan,
                    "Precision_Positive": np.nan,
                    "F1_Positive": np.nan,
                    "Macro_F1": np.nan,
                    "Weighted_F1": np.nan,
                    "Specificity": np.nan,
                    "FPR": np.nan,
                    "FNR": np.nan,
                    "CV_AP_Mean": np.nan,
                    "CV_AP_Std": np.nan,
                    "Fit_Time_Sec": np.nan,
                    "Inference_Time_Sec": np.nan,
                    "Model_Size_Bytes": np.nan,
                    "Peak_RSS_MB": np.nan,
                    "Notes": "Scheduled for TASK 07; NO fake metrics allowed in TASK 06",
                }
            )

    comp_df = pd.DataFrame(rows)
    comp_df.to_csv(out_p, index=False, encoding="utf-8")
    return comp_df


def write_experiment_runs_log(runs: list[dict[str, Any]]) -> pd.DataFrame:
    """Write structured experiment run tracking table for TASK 06 baseline executions."""
    out_p = resolve_project_path("artifacts/tables/baseline/experiment_runs_log.csv")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(runs)
    df.to_csv(out_p, index=False, encoding="utf-8")
    return df
