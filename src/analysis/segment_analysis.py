"""Business & Post-Outcome Segment Error Analysis with Sample-Size Controls (TASK 09.4)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

from src.analysis.error_analysis import build_enriched_error_frame
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def _wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        return (np.nan, np.nan)
    p = k / n
    denom = 1.0 + z**2 / n
    center = (p + z**2 / (2.0 * n)) / denom
    half = (z * np.sqrt((p * (1.0 - p) + z**2 / (4.0 * n)) / n)) / denom
    return (max(0.0, float(center - half)), min(1.0, float(center + half)))


def _compute_segment_row(
    df_seg: pd.DataFrame,
    seg_type: str,
    seg_label: str,
    total_fn: int,
    total_fp: int,
    min_sample: int = 30,
) -> dict[str, Any]:
    yt = df_seg["y_true"].to_numpy(dtype="int64")
    yp = df_seg["Y_Pred_Main_OptF1"].to_numpy(dtype="int64")
    ys = df_seg["Y_Score_Main"].to_numpy(dtype="float64")
    n = int(len(df_seg))
    n_pos = int(yt.sum())
    n_neg = n - n_pos
    tp = int(np.sum((yt == 1) & (yp == 1)))
    fp = int(np.sum((yt == 0) & (yp == 1)))
    fn = int(np.sum((yt == 1) & (yp == 0)))
    tn = int(np.sum((yt == 0) & (yp == 0)))
    pred_pos = tp + fp

    prec = tp / pred_pos if pred_pos > 0 else np.nan
    rec = tp / n_pos if n_pos > 0 else np.nan
    f1 = (2 * tp) / (2 * tp + fp + fn) if (2 * tp + fp + fn) > 0 else (0.0 if (n_pos > 0 or pred_pos > 0) else np.nan)
    fpr = fp / n_neg if n_neg > 0 else np.nan
    fnr = fn / n_pos if n_pos > 0 else np.nan
    ap = float(average_precision_score(yt, ys)) if n_pos > 0 else np.nan
    roc = float(roc_auc_score(yt, ys)) if (n_pos > 0 and n_neg > 0) else np.nan
    brier = float(np.mean((ys - yt) ** 2))
    fnr_lo, fnr_hi = _wilson_ci(fn, n_pos)
    fpr_lo, fpr_hi = _wilson_ci(fp, n_neg)

    flags = []
    if n < min_sample:
        flags.append(f"LOW_TOTAL_N<{min_sample}")
    if n_pos < 10:
        flags.append("LOW_POS_DENOM<10")
    if pred_pos < 10:
        flags.append("LOW_PRED_POS<10")

    return {
        "Segment_Type": seg_type,
        "Segment_Label": str(seg_label),
        "N_Orders": n,
        "N_Positive": n_pos,
        "N_Negative": n_neg,
        "Positive_Prevalence": n_pos / max(n, 1),
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "TP": tp,
        "Alert_Rate": pred_pos / max(n, 1),
        "Precision_Pos": prec,
        "Recall_Pos": rec,
        "F1_Pos": f1,
        "FPR": fpr,
        "FPR_Wilson_CI95_Low": fpr_lo,
        "FPR_Wilson_CI95_High": fpr_hi,
        "FNR": fnr,
        "FNR_Wilson_CI95_Low": fnr_lo,
        "FNR_Wilson_CI95_High": fnr_hi,
        "AP": ap,
        "ROC_AUC": roc,
        "Brier_Score": brier,
        "Mean_Score": float(np.mean(ys)),
        "Error_Rate": (fp + fn) / max(n, 1),
        "FN_Contribution": fn / max(total_fn, 1),
        "FP_Contribution": fp / max(total_fp, 1),
        "Meets_Min_N30": n >= 30,
        "Meets_N50": n >= 50,
        "Meets_N100": n >= 100,
        "Denominator_Reliability_Flag": "|".join(flags) if flags else "OK",
    }


def run_segment_error_analysis() -> dict[str, pd.DataFrame]:
    """Generate granular business & post-outcome segment error metrics and cumulative contributions."""
    err_cfg = load_yaml_config("configs/error_analysis_config.yaml")["error_analysis"]
    min_n = int(err_cfg["minimum_sample_size"])
    df = build_enriched_error_frame()

    # Exact non-overlapping Haversine distance bands from registry
    dist = pd.to_numeric(df["primary_seller_distance_km"], errors="coerce").to_numpy(dtype="float64")
    df["Distance_Band"] = np.where(
        np.isnan(dist),
        "Missing_Distance",
        np.where(
            dist < 50.0,
            "0-50 km",
            np.where(
                dist < 200.0,
                "50-200 km",
                np.where(dist < 500.0, "200-500 km", np.where(dist <= 1000.0, "500-1000 km", ">1000 km")),
            ),
        ),
    )

    lead = pd.to_numeric(df["remaining_promised_delivery_time_at_t1_days"], errors="coerce").to_numpy(dtype="float64")
    df["Promised_Lead_Band"] = np.where(
        lead < 7, "<7 days", np.where(lead < 14, "7-14 days", np.where(lead <= 21, "14-21 days", ">21 days"))
    )
    df["Items_Group"] = np.where(df["n_items"] == 1, "1 item", np.where(df["n_items"] == 2, "2 items", "3+ items"))
    df["Multi_Seller_Label"] = np.where(df["is_multi_seller"] == 1, "Multi-Seller", "Single-Seller")
    df["Multi_Category_Label"] = np.where(df["is_multi_category"] == 1, "Multi-Category", "Single-Category")
    df["Weekend_Label"] = np.where(df["is_purchase_weekend"] == 1, "Weekend_Purchase", "Weekday_Purchase")

    # Map calendar-day delay into standard 7 groups + explicit missing delivery outcome
    d_days = pd.to_numeric(df["delivery_delay_days"], errors="coerce").to_numpy(dtype="float64")
    has_del = (pd.to_numeric(df["has_delivery_date_pair"], errors="coerce").fillna(0).to_numpy() > 0) & (~np.isnan(d_days))
    df["Delay_Severity_Segment"] = np.where(
        ~has_del,
        "Missing_Delivery_Outcome",
        np.where(
            d_days < -7,
            "Giao sớm >7 ngày",
            np.where(
                d_days < 0,
                "Giao sớm 1-7 ngày",
                np.where(
                    d_days == 0,
                    "Giao đúng ngày (0d)",
                    np.where(
                        d_days <= 3,
                        "Giao trễ 1-3 ngày",
                        np.where(
                            d_days <= 7,
                            "Giao trễ 4-7 ngày",
                            np.where(d_days <= 14, "Giao trễ 8-14 ngày", "Giao trễ >14 ngày"),
                        ),
                    ),
                ),
            ),
        ),
    )

    total_fn = int((df["Error_Type_OptF1"] == "FN").sum())
    total_fp = int((df["Error_Type_OptF1"] == "FP").sum())

    dimensions: list[tuple[str, str, int | None]] = [
        ("Time_Month_T1", "Year_Month_T1", None),
        ("Time_Weekend", "Weekend_Label", None),
        ("Geography_Customer_State", "customer_state_clean", None),
        ("Geography_Seller_State", "primary_seller_state", None),
        ("Geography_Route_Top20", "route_pair", 20),
        ("Distance_Band_Haversine_Proxy", "Distance_Band", None),
        ("Category_Top20", "primary_category_english", 20),
        ("Order_Items_Count", "Items_Group", None),
        ("Order_Multi_Seller", "Multi_Seller_Label", None),
        ("Order_Multi_Category", "Multi_Category_Label", None),
        ("Payment_Type", "primary_payment_type", None),
        ("Promised_Lead_Time_T1", "Promised_Lead_Band", None),
        ("Post_Outcome_Delay_Severity_Retrospective", "Delay_Severity_Segment", None),
    ]

    rows = []
    for seg_type, col, top_n in dimensions:
        if col not in df.columns:
            continue
        series = df[col].astype("string").fillna("__MISSING__")
        vals = series.value_counts().head(top_n).index.tolist() if top_n else series.value_counts().index.tolist()
        for val in vals:
            sub = df[series == str(val)]
            rows.append(_compute_segment_row(sub, seg_type, str(val), total_fn, total_fp, min_sample=min_n))

    seg_df = pd.DataFrame(rows)
    out_dir = resolve_project_path("artifacts/error_analysis/advanced")
    out_dir.mkdir(parents=True, exist_ok=True)
    seg_df.to_csv(out_dir / "segment_error_metrics.csv", index=False, encoding="utf-8")

    # Contribution & cumulative Pareto summary (within reliable dimensions)
    contrib_frames = []
    for st in seg_df["Segment_Type"].unique():
        sub_c = seg_df[seg_df["Segment_Type"] == st].sort_values("FN", ascending=False).copy()
        sub_c["Cumulative_FN_Contribution"] = sub_c["FN_Contribution"].cumsum()
        sub_c = sub_c.sort_values("FP", ascending=False)
        sub_c["Cumulative_FP_Contribution"] = sub_c["FP_Contribution"].cumsum()
        contrib_frames.append(sub_c.sort_values("FN", ascending=False))
    contrib_df = pd.concat(contrib_frames, ignore_index=True)[
        [
            "Segment_Type", "Segment_Label", "N_Orders", "FN", "FN_Contribution",
            "Cumulative_FN_Contribution", "FP", "FP_Contribution",
            "Cumulative_FP_Contribution", "FNR", "FPR", "Denominator_Reliability_Flag",
        ]
    ]
    contrib_df.to_csv(out_dir / "segment_error_contributions.csv", index=False, encoding="utf-8")
    return {"segment_metrics": seg_df, "contributions": contrib_df}
