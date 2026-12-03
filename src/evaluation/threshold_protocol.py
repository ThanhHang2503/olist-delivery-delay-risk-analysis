"""Threshold Selection Protocol definitions for TASK 06–09 (NO threshold selected in TASK 05)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.evaluation.metric_definitions import compute_binary_classification_metrics


def evaluate_candidate_thresholds_protocol(
    y_val: np.ndarray | pd.Series,
    y_score: np.ndarray | pd.Series,
    min_recall_target: float = 0.50,
    hypothetical_cost_grid: list[tuple[float, float]] | None = None,
) -> pd.DataFrame:
    """Reusable TASK 08 helper implementing candidate Validation threshold rules (never applied on Test)."""
    yt = np.asarray(y_val, dtype="int64")
    ys = np.asarray(y_score, dtype="float64")
    grid = np.round(np.linspace(0.05, 0.90, 86), 4)

    records = []
    for thr in grid:
        m = compute_binary_classification_metrics(yt, ys, threshold=float(thr))
        records.append(m)
    df = pd.DataFrame(records)

    # Identify candidate thresholds strictly for TASK 08 inspection
    ref_row = df.iloc[(df["threshold"] - 0.50).abs().argmin()].to_dict()
    ref_row["Strategy"] = "Reference_0.50"

    f1_idx = df["f1_positive"].idxmax()
    f1_row = df.loc[f1_idx].to_dict() if pd.notna(f1_idx) else dict(ref_row)
    f1_row["Strategy"] = "Max_Validation_F1_Positive"

    rec_sub = df[df["recall_positive"] >= min_recall_target]
    if len(rec_sub) > 0:
        r_row = rec_sub.sort_values(["precision_positive", "f1_positive"], ascending=False).iloc[0].to_dict()
    else:
        r_row = df.sort_values("recall_positive", ascending=False).iloc[0].to_dict()
    r_row["Strategy"] = f"Min_Recall_GE_{min_recall_target:.2f}"

    out_rows = [ref_row, f1_row, r_row]
    for cost_fp, cost_fn in (hypothetical_cost_grid or [(1.0, 3.0), (1.0, 5.0)]):
        costs = df["fp"] * cost_fp + df["fn"] * cost_fn
        c_row = df.loc[costs.idxmin()].to_dict()
        c_row["Strategy"] = f"Hypothetical_Cost_FP{cost_fp}_FN{cost_fn}"
        c_row["Hypothetical_Total_Cost"] = float(costs.min())
        out_rows.append(c_row)

    return pd.DataFrame(out_rows)
