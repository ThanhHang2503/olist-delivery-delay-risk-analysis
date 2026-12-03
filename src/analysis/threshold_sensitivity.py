"""Threshold Sensitivity Analysis (ANALYSIS_ONLY_NOT_FOR_THRESHOLD_SELECTION) (TASK 09.6)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.evaluation.classification_metrics import compute_threshold_metrics
from src.evaluation.frozen_prediction_loader import load_verified_error_population
from src.evaluation.probability_evaluation import compute_probability_metrics
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def _sweep_population(
    yt: np.ndarray,
    ys: np.ndarray,
    pop_name: str,
    locked_thr: float,
    grid_vals: list[float],
) -> pd.DataFrame:
    prob_m = compute_probability_metrics(yt, ys)
    const_ap = float(prob_m["average_precision"])
    const_roc = float(prob_m["roc_auc"])
    const_brier = float(prob_m["brier_score"])
    const_ll = float(prob_m["log_loss"])

    rows = []
    for t in grid_vals:
        m = compute_threshold_metrics(yt, ys, threshold=t)
        tp, fp, fn, tn = int(m["tp"]), int(m["fp"]), int(m["fn"]), int(m["tn"])
        pred_pos = tp + fp
        is_locked = abs(t - locked_thr) < 1e-12
        is_ref = abs(t - 0.50) < 1e-12
        rows.append(
            {
                "Population": pop_name,
                "Threshold": float(t),
                "Is_Locked_Official_Threshold": is_locked,
                "Is_Reference_050": is_ref,
                "Policy_Status": "LOCKED_OFFICIAL_THRESHOLD" if is_locked else ("REFERENCE_0.50" if is_ref else "POST_HOC_EXPLORATORY_SWEEP"),
                "ANALYSIS_ONLY_FLAG": "ANALYSIS_ONLY_NOT_FOR_THRESHOLD_SELECTION",
                "N_Orders": len(yt),
                "TN": tn,
                "FP": fp,
                "FN": fn,
                "TP": tp,
                "Alert_Rate": pred_pos / len(yt),
                "Alerts_Per_Detected_Positive": (pred_pos / tp) if tp > 0 else np.nan,
                "Precision_Pos": m["precision_positive"],
                "Recall_Pos": m["recall_positive"],
                "F1_Pos": m["f1_positive"],
                "Accuracy": m["accuracy"],
                "Balanced_Accuracy": m["balanced_accuracy"],
                "Specificity": m["specificity"],
                "FPR": m["false_positive_rate"],
                "FNR": m["false_negative_rate"],
                "Invariant_AP": const_ap,
                "Invariant_ROC_AUC": const_roc,
                "Invariant_Brier": const_brier,
                "Invariant_LogLoss": const_ll,
            }
        )
    return pd.DataFrame(rows)


def run_threshold_sensitivity() -> dict[str, pd.DataFrame]:
    """Compute threshold trade-off curves on Effective Validation and Frozen Test without changing lock."""
    adv_cfg = load_yaml_config("configs/advanced_analysis_config.yaml")["advanced_analysis"]
    sens_cfg = load_yaml_config("configs/sensitivity_config.yaml")["sensitivity"]
    locked_thr = float(adv_cfg["locked_threshold"])

    base_grid = np.round(np.arange(0.0, 1.0 + 1e-9, float(sens_cfg["threshold_sweep"]["step"])), 4).tolist()
    grid_vals = sorted(set(base_grid + [locked_thr, 0.50]))

    # 1. Validation frozen predictions
    val_df = pd.read_parquet(resolve_project_path("artifacts/predictions/trained/random_forest_a_after_tuning_val_predictions.parquet"))
    val_sweep = _sweep_population(
        val_df["Y_True"].to_numpy(dtype="int64"),
        val_df["Y_Score"].to_numpy(dtype="float64"),
        "Effective Validation (11,560)",
        locked_thr,
        grid_vals,
    )

    # 2. Test frozen predictions
    err_df = load_verified_error_population()
    yt_t = err_df["y_true"].to_numpy(dtype="int64")
    ys_t = err_df["Y_Score_Main"].to_numpy(dtype="float64")
    test_sweep = _sweep_population(
        yt_t,
        ys_t,
        "Nominal Test (14,171)",
        locked_thr,
        grid_vals,
    )

    out_dir = resolve_project_path("artifacts/sensitivity")
    out_dir.mkdir(parents=True, exist_ok=True)
    val_sweep.to_csv(out_dir / "threshold_sensitivity_validation.csv", index=False, encoding="utf-8")
    test_sweep.to_csv(out_dir / "threshold_sensitivity_test.csv", index=False, encoding="utf-8")

    # 3. Reference policies table (No-alert extreme vs 0.50 vs Locked vs All-alert extreme)
    n_tot = len(yt_t)
    n_pos = int(yt_t.sum())
    n_neg = n_tot - n_pos
    r_ref = test_sweep[test_sweep["Is_Reference_050"]].iloc[0]
    r_loc = test_sweep[test_sweep["Is_Locked_Official_Threshold"]].iloc[0]

    ref_rows = [
        {"Policy_Name": "All_Negative_No_Alert", "Rule": "predict 0 for all", "TN": n_neg, "FP": 0, "FN": n_pos, "TP": 0, "Alert_Rate": 0.0, "Precision_Pos": np.nan, "Recall_Pos": 0.0, "F1_Pos": 0.0, "Specificity": 1.0, "ANALYSIS_ONLY_FLAG": "ANALYSIS_ONLY_NOT_FOR_THRESHOLD_SELECTION"},
        {"Policy_Name": "Reference_0.50", "Rule": "score >= 0.50", "TN": int(r_ref["TN"]), "FP": int(r_ref["FP"]), "FN": int(r_ref["FN"]), "TP": int(r_ref["TP"]), "Alert_Rate": float(r_ref["Alert_Rate"]), "Precision_Pos": float(r_ref["Precision_Pos"]), "Recall_Pos": float(r_ref["Recall_Pos"]), "F1_Pos": float(r_ref["F1_Pos"]), "Specificity": float(r_ref["Specificity"]), "ANALYSIS_ONLY_FLAG": "ANALYSIS_ONLY_NOT_FOR_THRESHOLD_SELECTION"},
        {"Policy_Name": "Locked_Official_Threshold", "Rule": f"score >= {locked_thr:.16f}", "TN": int(r_loc["TN"]), "FP": int(r_loc["FP"]), "FN": int(r_loc["FN"]), "TP": int(r_loc["TP"]), "Alert_Rate": float(r_loc["Alert_Rate"]), "Precision_Pos": float(r_loc["Precision_Pos"]), "Recall_Pos": float(r_loc["Recall_Pos"]), "F1_Pos": float(r_loc["F1_Pos"]), "Specificity": float(r_loc["Specificity"]), "ANALYSIS_ONLY_FLAG": "OFFICIAL_LOCKED_POLICY"},
        {"Policy_Name": "All_Positive_All_Alert", "Rule": "predict 1 for all", "TN": 0, "FP": n_neg, "FN": 0, "TP": n_pos, "Alert_Rate": 1.0, "Precision_Pos": n_pos / n_tot, "Recall_Pos": 1.0, "F1_Pos": (2 * n_pos) / (2 * n_pos + n_neg), "Specificity": 0.0, "ANALYSIS_ONLY_FLAG": "ANALYSIS_ONLY_NOT_FOR_THRESHOLD_SELECTION"},
    ]
    ref_df = pd.DataFrame(ref_rows)
    ref_df.to_csv(out_dir / "threshold_reference_comparison.csv", index=False, encoding="utf-8")

    # Trade-off summary across key representative operating points (strictly descriptive)
    key_thrs = [0.08, 0.10, 0.12, locked_thr, 0.18, 0.20, 0.25, 0.30, 0.50]
    tradeoff_df = test_sweep[test_sweep["Threshold"].apply(lambda v: any(abs(v - k) < 1e-6 for k in key_thrs))].copy()
    tradeoff_df.to_csv(out_dir / "threshold_tradeoff_summary.csv", index=False, encoding="utf-8")

    # Lock integrity audit confirming locked threshold remained immutable
    ec = load_yaml_config("configs/evaluation_config.yaml")["evaluation"]
    lock_ok = abs(float(ec["threshold_protocol"]["selected_threshold"]) - locked_thr) < 1e-15
    audit_df = pd.DataFrame(
        [
            {
                "Audit_Check": "Locked_Threshold_Immutable_Post_Sensitivity",
                "Expected_Threshold": locked_thr,
                "Config_Threshold": float(ec["threshold_protocol"]["selected_threshold"]),
                "AP_Constant_Across_Test_Sweep": bool(test_sweep["Invariant_AP"].nunique() == 1),
                "ROC_Constant_Across_Test_Sweep": bool(test_sweep["Invariant_ROC_AUC"].nunique() == 1),
                "Monotonic_NonIncreasing_TP": bool((np.diff(test_sweep["TP"].to_numpy()) <= 0).all()),
                "Monotonic_NonIncreasing_FP": bool((np.diff(test_sweep["FP"].to_numpy()) <= 0).all()),
                "Status": "PASS" if lock_ok else "FAIL",
            }
        ]
    )
    audit_df.to_csv(out_dir / "threshold_lock_integrity_audit.csv", index=False, encoding="utf-8")
    return {"val": val_sweep, "test": test_sweep, "ref": ref_df, "tradeoff": tradeoff_df, "audit": audit_df}
