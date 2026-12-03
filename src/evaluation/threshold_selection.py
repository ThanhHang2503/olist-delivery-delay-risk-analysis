"""Exact O(N log N) Threshold Search & Deterministic Tie-Break per DEC-030 (TASK 06.7)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.evaluation.classification_metrics import compute_threshold_metrics


def search_optimal_threshold_f1(
    y_true: np.ndarray | pd.Series,
    y_score: np.ndarray | pd.Series,
    reference_threshold: float = 0.50,
    extra_grid_points: int = 99,
) -> dict[str, Any]:
    """Find threshold maximizing positive-class F1 using exact cumulative counts & DEC-030 tie-break.

    Evaluates all transition points (unique scores in y_score, above max score for all-negative,
    at/below min score for all-positive) plus reference 0.50 without rounding scores prematurely.
    Tie-break order (DEC-030):
      1. Highest f1_positive
      2. Highest recall_positive
      3. Highest precision_positive (if defined)
      4. Highest threshold among remaining tied candidates
    """
    yt = np.asarray(y_true, dtype="int64")
    ys = np.asarray(y_score, dtype="float64")
    if len(yt) == 0 or len(yt) != len(ys):
        raise ValueError("y_true and y_score must be non-empty and equal length.")
    if np.isnan(ys).any() or np.isinf(ys).any():
        raise ValueError("y_score contains NaN or Inf, which is invalid for threshold selection.")

    n_tot = len(yt)
    n_pos = int(yt.sum())
    n_neg = n_tot - n_pos

    # Candidate threshold set: unique exact scores + reference 0.50 + optional uniform grid (all within [0, 1])
    uniq_desc = np.unique(ys)[::-1]
    all_neg_cand = float(min(1.0, float(np.max(ys)) + 1e-9)) if float(np.max(ys)) < 1.0 else 1.0
    cand_thrs = np.unique(
        np.clip(
            np.concatenate(
                [
                    uniq_desc,
                    np.array([float(reference_threshold), float(np.min(ys)), all_neg_cand]),
                    np.linspace(0.0, 1.0, extra_grid_points + 2)[1:-1],
                ]
            ),
            0.0,
            1.0,
        )
    )

    # Sort arrays descending ONCE for O((N + K) log N) exact cumulative count evaluation
    order = np.argsort(-ys, kind="mergesort")
    ys_sorted = ys[order]
    yt_sorted = yt[order]
    tp_cum = np.cumsum(yt_sorted, dtype="int64")
    fp_cum = np.cumsum(1 - yt_sorted, dtype="int64")

    # Convert descending scores to ascending negated for searchsorted
    neg_ys = -ys_sorted
    records = []
    for thr in cand_thrs:
        # Count elements where ys_sorted >= thr  <=>  -ys_sorted <= -thr (side='right')
        k = int(np.searchsorted(neg_ys, -float(thr), side="right"))
        tp = int(tp_cum[k - 1]) if k > 0 else 0
        fp = int(fp_cum[k - 1]) if k > 0 else 0
        fn = n_pos - tp
        tn = n_neg - fp

        prec = float(tp / (tp + fp)) if (tp + fp) > 0 else np.nan
        rec = float(tp / (tp + fn)) if (tp + fn) > 0 else np.nan
        f1 = float((2 * tp) / (2 * tp + fp + fn)) if (2 * tp + fp + fn) > 0 else 0.0
        acc = float((tp + tn) / n_tot) if n_tot > 0 else np.nan
        spec = float(tn / (tn + fp)) if (tn + fp) > 0 else np.nan
        fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else np.nan

        records.append(
            {
                "Threshold": float(thr),
                "Predicted_Positive_Count": tp + fp,
                "Predicted_Negative_Count": tn + fn,
                "TN": tn,
                "FP": fp,
                "FN": fn,
                "TP": tp,
                "Accuracy": acc,
                "Precision_Positive": prec,
                "Recall_Positive": rec,
                "F1_Positive": f1,
                "Specificity": spec,
                "FPR": fpr,
            }
        )

    sweep_df = pd.DataFrame(records).sort_values("Threshold").reset_index(drop=True)

    # Exact DEC-030 deterministic tie-break
    def _tie_key(row: dict[str, Any]) -> tuple[float, float, float, float]:
        f1_v = float(row["F1_Positive"]) if not np.isnan(row["F1_Positive"]) else -1.0
        rec_v = float(row["Recall_Positive"]) if not np.isnan(row["Recall_Positive"]) else -1.0
        prec_v = float(row["Precision_Positive"]) if not np.isnan(row["Precision_Positive"]) else -1.0
        return (f1_v, rec_v, prec_v, float(row["Threshold"]))

    best_rec = max(records, key=_tie_key)
    # Recompute via shared compute_threshold_metrics at exact selected threshold to guarantee 100% parity
    best_full = compute_threshold_metrics(yt, ys, threshold=best_rec["Threshold"])

    return {
        "best_threshold": float(best_rec["Threshold"]),
        "best_metrics": best_full,
        "sweep_df": sweep_df,
        "tie_break_rule": "DEC-030: (1) highest F1+, (2) highest Recall+, (3) highest Precision+ if defined, (4) highest threshold",
    }
