"""Deterministic Temporal Split (DEC-022) with Timestamp-Tie Group Preservation (W24)."""

from __future__ import annotations

import hashlib
from typing import Any

import numpy as np
import pandas as pd


def _choose_group_boundary(cum_counts: np.ndarray, target_idx: int) -> int:
    """Return end index in cum_counts closest to target_idx without splitting equal timestamps.

    Tie-break rule (W24 deterministic, target-agnostic):
    if two consecutive boundaries have equal distance |cum - target_idx|, prefer the earlier boundary.
    Returns number of groups belonging to the left partition (>= 1).
    """
    pos = int(np.searchsorted(cum_counts, target_idx, side="left"))
    candidates = []
    for idx in (pos - 1, pos, pos + 1):
        if 0 <= idx < len(cum_counts):
            candidates.append(idx)
    best_idx = min(candidates, key=lambda i: (abs(int(cum_counts[i]) - target_idx), i))
    return best_idx + 1


def compute_nominal_temporal_split(
    targets_df: pd.DataFrame,
    sort_col: str = "prediction_timestamp",
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
) -> dict[str, Any]:
    """Partition eligible orders into Nominal Train/Val/Test using T1 while keeping identical timestamps together."""
    work = targets_df[["order_id", "prediction_timestamp", "order_purchase_timestamp", "label_available_at", "target_low_review", "has_review_binary_conflict"]].copy()
    work = work.sort_values([sort_col, "order_id"]).reset_index(drop=True)

    n_total = len(work)
    nom_idx_70 = round(train_ratio * n_total)
    nom_idx_85 = round((train_ratio + val_ratio) * n_total)

    # Group by unique exact timestamp (never split equal timestamp across boundaries; W24)
    ts_groups = (
        work.groupby(sort_col, sort=True)
        .agg(group_size=("order_id", "size"))
        .reset_index()
    )
    ts_groups["cum_count"] = ts_groups["group_size"].cumsum().to_numpy()
    cum_arr = ts_groups["cum_count"].to_numpy()

    g_train_end = _choose_group_boundary(cum_arr, nom_idx_70)
    g_val_end = _choose_group_boundary(cum_arr, nom_idx_85)
    assert 0 < g_train_end < g_val_end < len(ts_groups), "Invalid group boundaries"

    train_max_ts = ts_groups.loc[g_train_end - 1, sort_col]
    val_min_ts = ts_groups.loc[g_train_end, sort_col]
    val_max_ts = ts_groups.loc[g_val_end - 1, sort_col]
    test_min_ts = ts_groups.loc[g_val_end, sort_col]

    # Strict inequality guaranteed by timestamp grouping
    assert train_max_ts < val_min_ts, "Timestamp overlap at Train/Val boundary"
    assert val_max_ts < test_min_ts, "Timestamp overlap at Val/Test boundary"

    nominal_split = np.where(
        work[sort_col] <= train_max_ts,
        "Train",
        np.where(work[sort_col] <= val_max_ts, "Validation", "Test"),
    )
    work["nominal_split"] = nominal_split

    tr_df = work[work["nominal_split"] == "Train"]
    va_df = work[work["nominal_split"] == "Validation"]
    te_df = work[work["nominal_split"] == "Test"]

    # Audit timestamp ties around nominal indices 70% & 85% and boundaries
    ts_at_nom_70 = work.loc[nom_idx_70 - 1, sort_col]
    ts_at_nom_85 = work.loc[nom_idx_85 - 1, sort_col]
    tie_at_nom_70 = int((work[sort_col] == ts_at_nom_70).sum())
    tie_at_nom_85 = int((work[sort_col] == ts_at_nom_85).sum())

    total_tied_timestamps = int((ts_groups["group_size"] > 1).sum())
    total_orders_in_ties = int(ts_groups.loc[ts_groups["group_size"] > 1, "group_size"].sum())

    summary_rows = [
        {
            "Split": "Train",
            "Nominal_Count": int(len(tr_df)),
            "Target_Ratio": train_ratio,
            "Actual_Ratio": round(len(tr_df) / n_total, 6),
            "Count_Diff_From_Nominal_Index": int(len(tr_df) - nom_idx_70),
            "Min_Timestamp": str(tr_df[sort_col].min()),
            "Max_Timestamp": str(tr_df[sort_col].max()),
            "Order_ID_List_SHA256": hashlib.sha256("\n".join(sorted(tr_df["order_id"].astype(str))).encode()).hexdigest(),
        },
        {
            "Split": "Validation",
            "Nominal_Count": int(len(va_df)),
            "Target_Ratio": val_ratio,
            "Actual_Ratio": round(len(va_df) / n_total, 6),
            "Count_Diff_From_Nominal_Index": int(len(va_df) - (nom_idx_85 - nom_idx_70)),
            "Min_Timestamp": str(va_df[sort_col].min()),
            "Max_Timestamp": str(va_df[sort_col].max()),
            "Order_ID_List_SHA256": hashlib.sha256("\n".join(sorted(va_df["order_id"].astype(str))).encode()).hexdigest(),
        },
        {
            "Split": "Test",
            "Nominal_Count": int(len(te_df)),
            "Target_Ratio": 1.0 - train_ratio - val_ratio,
            "Actual_Ratio": round(len(te_df) / n_total, 6),
            "Count_Diff_From_Nominal_Index": int(len(te_df) - (n_total - nom_idx_85)),
            "Min_Timestamp": str(te_df[sort_col].min()),
            "Max_Timestamp": str(te_df[sort_col].max()),
            "Order_ID_List_SHA256": hashlib.sha256("\n".join(sorted(te_df["order_id"].astype(str))).encode()).hexdigest(),
        },
    ]

    boundary_rows = [
        {
            "Boundary": "Train / Validation",
            "Nominal_Target_Index": nom_idx_70,
            "Actual_Split_Index": int(len(tr_df)),
            "Left_Max_Timestamp": str(train_max_ts),
            "Right_Min_Timestamp": str(val_min_ts),
            "Strict_Order_Satisfied": bool(train_max_ts < val_min_ts),
            "Gap_Seconds": float((val_min_ts - train_max_ts).total_seconds()),
            "Boundary_Timestamp_Tie_Group_Size_At_Nominal": tie_at_nom_70,
            "Tie_Break_Rule": "closest_cumulative_ratio_prefer_earlier_if_equidistant",
        },
        {
            "Boundary": "Validation / Test",
            "Nominal_Target_Index": nom_idx_85,
            "Actual_Split_Index": int(len(tr_df) + len(va_df)),
            "Left_Max_Timestamp": str(val_max_ts),
            "Right_Min_Timestamp": str(test_min_ts),
            "Strict_Order_Satisfied": bool(val_max_ts < test_min_ts),
            "Gap_Seconds": float((test_min_ts - val_max_ts).total_seconds()),
            "Boundary_Timestamp_Tie_Group_Size_At_Nominal": tie_at_nom_85,
            "Tie_Break_Rule": "closest_cumulative_ratio_prefer_earlier_if_equidistant",
        },
    ]

    tie_audit_rows = [
        {"Metric": "Total Unique T1 Timestamps", "Value": int(len(ts_groups)), "Notes": f"Across {n_total} eligible orders"},
        {"Metric": "Timestamps with >=2 Orders (Ties)", "Value": total_tied_timestamps, "Notes": "Same-second T1 approvals"},
        {"Metric": "Total Orders Sharing a Tied T1", "Value": total_orders_in_ties, "Notes": f"{total_orders_in_ties / n_total:.2%} of population"},
        {"Metric": "Max Orders Sharing Single T1", "Value": int(ts_groups["group_size"].max()), "Notes": "Largest simultaneous approval batch"},
        {"Metric": "Tie Group Size at Nominal 70% Timestamp", "Value": tie_at_nom_70, "Notes": f"Timestamp={ts_at_nom_70}"},
        {"Metric": "Tie Group Size at Nominal 85% Timestamp", "Value": tie_at_nom_85, "Notes": f"Timestamp={ts_at_nom_85}"},
        {"Metric": "Timestamps Split Across Boundaries", "Value": 0, "Notes": "Strictly 0 guaranteed by W24 group-boundary logic"},
    ]

    tr_ids, va_ids, te_ids = set(tr_df["order_id"]), set(va_df["order_id"]), set(te_df["order_id"])
    overlap_rows = [
        {"Check": "Train vs Validation order_id overlap", "Overlap_Count": len(tr_ids & va_ids), "Status": "PASS" if len(tr_ids & va_ids) == 0 else "FAIL"},
        {"Check": "Validation vs Test order_id overlap", "Overlap_Count": len(va_ids & te_ids), "Status": "PASS" if len(va_ids & te_ids) == 0 else "FAIL"},
        {"Check": "Train vs Test order_id overlap", "Overlap_Count": len(tr_ids & te_ids), "Status": "PASS" if len(tr_ids & te_ids) == 0 else "FAIL"},
        {"Check": "Train max T1 < Validation min T1", "Overlap_Count": int(not (train_max_ts < val_min_ts)), "Status": "PASS" if train_max_ts < val_min_ts else "FAIL"},
        {"Check": "Validation max T1 < Test min T1", "Overlap_Count": int(not (val_max_ts < test_min_ts)), "Status": "PASS" if val_max_ts < test_min_ts else "FAIL"},
        {"Check": "Union equals exact eligible population", "Overlap_Count": abs(n_total - len(tr_ids | va_ids | te_ids)), "Status": "PASS" if len(tr_ids | va_ids | te_ids) == n_total else "FAIL"},
    ]

    return {
        "assigned_df": work,
        "c_val": val_min_ts,
        "c_test": test_min_ts,
        "summary_df": pd.DataFrame(summary_rows),
        "boundary_df": pd.DataFrame(boundary_rows),
        "tie_audit_df": pd.DataFrame(tie_audit_rows),
        "overlap_df": pd.DataFrame(overlap_rows),
    }
