"""Shared Threshold-Independent Probability Evaluation & Curve Builders (TASK 06.6 & 06.9)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    log_loss,
    precision_recall_curve,
    roc_auc_score,
    roc_curve,
)


def compute_probability_metrics(
    y_true: np.ndarray | pd.Series,
    y_score: np.ndarray | pd.Series,
    positive_label: int = 1,
) -> dict[str, Any]:
    """Compute threshold-independent metrics (AP, ROC-AUC, Brier, LogLoss) & calibration gap."""
    yt = np.asarray(y_true, dtype="int64")
    ys = np.asarray(y_score, dtype="float64")
    n_tot = int(len(yt))
    n_pos = int((yt == positive_label).sum())
    n_neg = n_tot - n_pos
    has_both = (n_pos > 0) and (n_neg > 0)

    if len(yt) != len(ys):
        raise ValueError("Alignment mismatch between y_true and y_score.")
    if np.isnan(ys).any() or np.isinf(ys).any():
        raise ValueError("y_score contains NaN or Inf.")
    if (ys < 0.0).any() or (ys > 1.0).any():
        raise ValueError("y_score contains probabilities outside [0, 1].")

    ap = float(average_precision_score(yt, ys, pos_label=positive_label)) if n_pos > 0 else np.nan
    roc = float(roc_auc_score(yt, ys)) if has_both else np.nan
    brier = float(brier_score_loss(yt, ys, pos_label=positive_label)) if n_tot > 0 else np.nan
    ll = float(log_loss(yt, np.clip(ys, 1e-15, 1 - 1e-15), labels=[0, 1])) if has_both else np.nan

    mean_p = float(np.mean(ys)) if n_tot > 0 else np.nan
    obs_prev = float(n_pos / n_tot) if n_tot > 0 else np.nan
    cal_gap = abs(mean_p - obs_prev) if (n_tot > 0) else np.nan

    return {
        "average_precision": ap,
        "roc_auc": roc,
        "brier_score": brier,
        "log_loss": ll,
        "mean_predicted_prob": mean_p,
        "observed_prevalence": obs_prev,
        "abs_calibration_gap": cal_gap,
        "is_constant_score": bool(np.ptp(ys) < 1e-12) if n_tot > 0 else False,
        "probability_status": "DEFINED" if has_both else "UNDEFINED_SINGLE_CLASS",
    }


def build_precision_recall_curve(
    y_true: np.ndarray | pd.Series,
    y_score: np.ndarray | pd.Series,
) -> pd.DataFrame:
    """Compute exact PR curve points using sklearn.metrics.precision_recall_curve."""
    prec, rec, thr = precision_recall_curve(y_true, y_score)
    thr_padded = np.append(thr, np.nan)
    return pd.DataFrame({"precision": prec, "recall": rec, "threshold": thr_padded})


def build_roc_curve(
    y_true: np.ndarray | pd.Series,
    y_score: np.ndarray | pd.Series,
) -> pd.DataFrame:
    """Compute exact ROC curve points using sklearn.metrics.roc_curve."""
    fpr, tpr, thr = roc_curve(y_true, y_score)
    return pd.DataFrame({"fpr": fpr, "tpr": tpr, "threshold": thr})


def build_calibration_data(
    y_true: np.ndarray | pd.Series,
    y_score: np.ndarray | pd.Series,
    n_bins: int = 10,
) -> pd.DataFrame:
    """Build observed calibration bins WITHOUT fabricating empty interpolated bins for constant scores."""
    yt = np.asarray(y_true, dtype="int64")
    ys = np.asarray(y_score, dtype="float64")
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    rows = []
    for b_idx in range(n_bins):
        lo, hi = float(edges[b_idx]), float(edges[b_idx + 1])
        if b_idx == n_bins - 1:
            mask = (ys >= lo) & (ys <= hi)
        else:
            mask = (ys >= lo) & (ys < hi)
        cnt = int(mask.sum())
        if cnt > 0:
            rows.append(
                {
                    "Bin_Index": b_idx,
                    "Bin_Range": f"[{lo:.1f}, {hi:.1f}{']' if b_idx == n_bins - 1 else ')'}",
                    "Sample_Count": cnt,
                    "Positive_Count": int(yt[mask].sum()),
                    "Mean_Predicted_Prob": float(np.mean(ys[mask])),
                    "Observed_Positive_Fraction": float(np.mean(yt[mask])),
                    "Abs_Gap": abs(float(np.mean(ys[mask])) - float(np.mean(yt[mask]))),
                }
            )
    return pd.DataFrame(rows)
