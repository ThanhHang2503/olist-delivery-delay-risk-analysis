"""Cold-Start, Thin-History & Joint History Segmentation Analysis (TASK 09.14 / DEC-026)."""

from __future__ import annotations

import json
from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

from src.evaluation.classification_metrics import compute_threshold_metrics
from src.evaluation.frozen_prediction_loader import load_verified_exp02_paired
from src.experiments.paired_bootstrap import (
    generate_day_cluster_sampling_plan,
    weighted_average_precision,
)
from src.utils.paths import resolve_project_path


def _segment_stats(df_seg: pd.DataFrame, dim: str, seg_label: str, thresholds: dict[str, float]) -> dict[str, Any]:
    yt = df_seg["y_true"].to_numpy(dtype="int64")
    n = int(len(df_seg))
    n_pos = int(yt.sum())
    n_neg = n - n_pos
    has_both = n_pos > 0 and n_neg > 0

    cols = {"A": "score__random_forest_a_after_tuning", "B1": "score__exp02_ablation_rf_b1", "B2": "score__exp02_ablation_rf_b2", "B3": "score__random_forest_b_after_tuning"}
    aps = {k: float(average_precision_score(yt, df_seg[c])) if n_pos > 0 else np.nan for k, c in cols.items()}
    rocs = {k: float(roc_auc_score(yt, df_seg[c])) if has_both else np.nan for k, c in cols.items()}
    briers = {k: float(np.mean((df_seg[c].to_numpy(dtype="float64") - yt) ** 2)) for k, c in cols.items()}
    tm_a = compute_threshold_metrics(yt, df_seg[cols["A"]].to_numpy(), threshold=thresholds["A"])
    tm_b3 = compute_threshold_metrics(yt, df_seg[cols["B3"]].to_numpy(), threshold=thresholds["B3"])

    return {
        "Dimension": dim,
        "Segment_Label": seg_label,
        "N_Orders": n,
        "Share_Of_Test": n / 14171.0,
        "N_Positive": n_pos,
        "N_Negative": n_neg,
        "Positive_Prevalence": float(yt.mean()) if n > 0 else np.nan,
        "AP_A": aps["A"],
        "AP_B1": aps["B1"],
        "AP_B2": aps["B2"],
        "AP_B3": aps["B3"],
        "Delta_B1_minus_A": aps["B1"] - aps["A"],
        "Delta_B2_minus_A": aps["B2"] - aps["A"],
        "Delta_B3_minus_A": aps["B3"] - aps["A"],
        "ROC_A": rocs["A"],
        "ROC_B3": rocs["B3"],
        "Brier_A": briers["A"],
        "Brier_B3": briers["B3"],
        "Precision_A": float(tm_a["precision_positive"]),
        "Recall_A": float(tm_a["recall_positive"]),
        "F1_A": float(tm_a["f1_positive"]),
        "Alert_Rate_A": float((tm_a["tp"] + tm_a["fp"]) / max(n, 1)),
        "Precision_B3": float(tm_b3["precision_positive"]),
        "Recall_B3": float(tm_b3["recall_positive"]),
        "F1_B3": float(tm_b3["f1_positive"]),
        "Alert_Rate_B3": float((tm_b3["tp"] + tm_b3["fp"]) / max(n, 1)),
        "Low_Sample_Warning": n < 30 or n_pos < 10,
        "Epistemic_Status": "PRE_REGISTERED_DESCRIPTIVE",
    }


def _bin_history(count_series: pd.Series) -> pd.Series:
    c = pd.to_numeric(count_series, errors="coerce").fillna(0)
    return pd.Series(
        np.where(c == 0, "Cold_Start (0)", np.where(c <= 4, "Thin_History (1-4)", "Sufficient_History (>=5)")),
        index=count_series.index,
    )


def run_cold_start_and_thin_history_analysis() -> dict[str, pd.DataFrame]:
    """Evaluate A/B1/B2/B3 across pre-registered Seller/Route history coverage groups on Test."""
    out_dir = resolve_project_path("artifacts/experiments/exp_prop_02")
    out_dir.mkdir(parents=True, exist_ok=True)
    abl_lock = json.loads(resolve_project_path("models/experiments/exp_prop_02/controlled_ablation_lock.json").read_text(encoding="utf-8"))
    thresholds = {k: float(abl_lock["variants"][k]["Locked_Opt_Threshold"]) for k in ["A", "B1", "B2", "B3"]}

    paired = load_verified_exp02_paired()
    fb = pd.read_parquet(resolve_project_path("data/processed/feature_set_b.parquet"))
    hist_cols = [
        "order_id",
        "seller_hist_completed_delivery_count",
        "route_hist_completed_delivery_count",
        "seller_cold_start_flag",
        "route_cold_start_flag",
        "is_multi_seller",
        "sellers_cold_start_count",
        "sellers_with_history_ratio",
    ]
    df = paired.merge(fb[hist_cols], on="order_id", how="left", validate="one_to_one")
    df["Seller_History_Group"] = _bin_history(df["seller_hist_completed_delivery_count"])
    df["Route_History_Group"] = _bin_history(df["route_hist_completed_delivery_count"])
    df["Mixed_Cold_Start"] = np.where(
        (df["seller_cold_start_flag"] == 1) | (df["route_cold_start_flag"] == 1),
        "Any_Cold_Start (Seller=0 or Route=0)",
        "Neither_Cold_Start (Both >=1)",
    )
    df["Joint_History_Group"] = df["Seller_History_Group"] + " | " + df["Route_History_Group"]

    # Seller segments
    seller_rows = [
        _segment_stats(df[df["Seller_History_Group"] == g], "Seller_History", g, thresholds)
        for g in ["Cold_Start (0)", "Thin_History (1-4)", "Sufficient_History (>=5)"]
    ]
    seller_rows.extend(
        [
            _segment_stats(df[df["Route_History_Group"] == g], "Route_History", g, thresholds)
            for g in ["Cold_Start (0)", "Thin_History (1-4)", "Sufficient_History (>=5)"]
        ]
    )
    seller_rows.extend(
        [
            _segment_stats(df[df["Mixed_Cold_Start"] == g], "Mixed_Cold_Start", g, thresholds)
            for g in ["Any_Cold_Start (Seller=0 or Route=0)", "Neither_Cold_Start (Both >=1)"]
        ]
    )
    cs_df = pd.DataFrame(seller_rows)

    # Exploratory subgroup day-cluster bootstrap CI (using existing seed=42 sampling plan, 2,000 reps)
    unique_days, day_counts = generate_day_cluster_sampling_plan(df["Prediction_Date"].to_numpy(), n_replicates=2000, seed=42)
    day_to_idx = {d: i for i, d in enumerate(unique_days)}
    all_day_idx = np.array([day_to_idx[d] for d in df["Prediction_Date"]], dtype="int32")

    ci_los, ci_his = [], []
    for _, r in cs_df.iterrows():
        dim, seg = r["Dimension"], r["Segment_Label"]
        if dim == "Seller_History":
            mask = df["Seller_History_Group"] == seg
        elif dim == "Route_History":
            mask = df["Route_History_Group"] == seg
        else:
            mask = df["Mixed_Cold_Start"] == seg
        sub = df[mask]
        yt_s = sub["y_true"].to_numpy(dtype="int64")
        sa = sub["score__random_forest_a_after_tuning"].to_numpy(dtype="float64")
        sb3 = sub["score__random_forest_b_after_tuning"].to_numpy(dtype="float64")
        sub_day_idx = all_day_idx[mask.to_numpy()]
        deltas = []
        for rep_i in range(2000):
            w = day_counts[rep_i][sub_day_idx].astype("int64")
            ap_a = weighted_average_precision(yt_s, sa, w)
            ap_b = weighted_average_precision(yt_s, sb3, w)
            if not (np.isnan(ap_a) or np.isnan(ap_b)):
                deltas.append(ap_b - ap_a)
        lo, hi = np.percentile(deltas, [2.5, 97.5]) if len(deltas) >= 100 else (np.nan, np.nan)
        ci_los.append(float(lo))
        ci_his.append(float(hi))
    cs_df["Exploratory_Delta_B3_A_CI95_Low"] = ci_los
    cs_df["Exploratory_Delta_B3_A_CI95_High"] = ci_his
    cs_df["Bootstrap_CI_Epistemic_Status"] = "POST_HOC_EXPLORATORY_UNADJUSTED_SUBGROUP_CI"

    cs_df.to_csv(out_dir / "cold_start_segment_metrics.csv", index=False, encoding="utf-8")
    cs_df[cs_df["Segment_Label"].str.contains("Thin")].to_csv(out_dir / "thin_history_segment_metrics.csv", index=False, encoding="utf-8")

    joint_rows = []
    for jg, g in df.groupby("Joint_History_Group"):
        joint_rows.append(_segment_stats(g, "Joint_Seller_Route_History", str(jg), thresholds))
    joint_df = pd.DataFrame(joint_rows).sort_values("N_Orders", ascending=False)
    joint_df.to_csv(out_dir / "joint_history_segment_metrics.csv", index=False, encoding="utf-8")
    return {"segments": cs_df, "joint": joint_df}
