"""Time-aware Expanding Window Cross-Validation inside Nominal Train with Label Purging (TASK 05.8)."""

from __future__ import annotations

import hashlib
from typing import Any

import numpy as np
import pandas as pd

from src.training.temporal_split import _choose_group_boundary
from src.utils.paths import resolve_project_path


def build_temporal_cv_folds(
    split_df: pd.DataFrame,
    c_val: pd.Timestamp,
    n_splits: int = 5,
    init_train_frac: float = 0.35,
    val_block_frac: float = 0.13,
) -> dict[str, Any]:
    """Build Expanding Window CV folds strictly inside Nominal Train with timestamp-tie & label-purging control."""
    splits_dir = resolve_project_path("data/processed/splits")
    tbl_dir = resolve_project_path("artifacts/tables/experimental_setup")
    splits_dir.mkdir(parents=True, exist_ok=True)
    tbl_dir.mkdir(parents=True, exist_ok=True)

    train_df = split_df[split_df["nominal_split"] == "Train"].sort_values(["prediction_timestamp", "order_id"]).reset_index(drop=True)
    n_tr = len(train_df)

    # Group by exact T1 timestamp so ties are never split across Fold_Train and Fold_Validation
    ts_groups = (
        train_df.groupby("prediction_timestamp", sort=True)
        .agg(group_size=("order_id", "size"))
        .reset_index()
    )
    cum_arr = ts_groups["group_size"].cumsum().to_numpy()
    ts_groups["cum_count"] = cum_arr

    assign_rows = []
    reg_rows = []
    purge_rows = []
    val_rows = []
    dist_rows = []
    cv_hashes = {}

    for k in range(1, n_splits + 1):
        tr_target = round((init_train_frac + (k - 1) * val_block_frac) * n_tr)
        va_target = round((init_train_frac + k * val_block_frac) * n_tr)

        g_tr_end = _choose_group_boundary(cum_arr, tr_target)
        g_va_end = len(ts_groups) if k == n_splits else _choose_group_boundary(cum_arr, min(va_target, n_tr - 1))
        assert 0 < g_tr_end < g_va_end <= len(ts_groups), f"Fold {k} invalid group bounds"

        fold_tr_max_ts = ts_groups.loc[g_tr_end - 1, "prediction_timestamp"]
        fold_va_min_ts = ts_groups.loc[g_tr_end, "prediction_timestamp"]
        fold_va_max_ts = ts_groups.loc[g_va_end - 1, "prediction_timestamp"]
        # Fold evaluation cutoff strictly <= c_val (never leaks Outer Validation labels!)
        fold_eval_cutoff = c_val if k == n_splits else ts_groups.loc[g_va_end, "prediction_timestamp"]

        fold_tr_mask = train_df["prediction_timestamp"] <= fold_tr_max_ts
        fold_va_mask = (train_df["prediction_timestamp"] >= fold_va_min_ts) & (train_df["prediction_timestamp"] <= fold_va_max_ts)

        # Label Availability Purging inside CV fold:
        # Fold Train labels must mature strictly BEFORE fold_va_min_ts
        # Fold Val labels used for hyperparameter comparison must mature strictly BEFORE c_val (Outer Val start)
        # Note: we also track strictly-within-window fold_eval_cutoff purge count for transparency
        lbl_ok = train_df["label_available_at"].notna()
        tr_eff_mask = fold_tr_mask & lbl_ok & (train_df["label_available_at"] < fold_va_min_ts)
        va_eff_mask = fold_va_mask & lbl_ok & (train_df["label_available_at"] < c_val)

        tr_nom = train_df[fold_tr_mask]
        tr_eff = train_df[tr_eff_mask]
        va_nom = train_df[fold_va_mask]
        va_eff = train_df[va_eff_mask]

        tr_pos = int((tr_eff["target_low_review"] == 1).sum())
        tr_neg = int(len(tr_eff) - tr_pos)
        va_pos = int((va_eff["target_low_review"] == 1).sum())
        va_neg = int(len(va_eff) - va_pos)

        tr_hash = hashlib.sha256("\n".join(sorted(tr_eff["order_id"].astype(str))).encode()).hexdigest()
        va_hash = hashlib.sha256("\n".join(sorted(va_eff["order_id"].astype(str))).encode()).hexdigest()
        cv_hashes[f"fold_{k}_train"] = tr_hash
        cv_hashes[f"fold_{k}_val"] = va_hash

        # Record per-order assignments
        for oid, ts_v, y_v in zip(tr_eff["order_id"], tr_eff["prediction_timestamp"], tr_eff["target_low_review"]):
            assign_rows.append({"fold_id": k, "role": "Fold_Train_Effective", "order_id": str(oid), "prediction_timestamp": ts_v})
        for oid, ts_v, y_v in zip(va_eff["order_id"], va_eff["prediction_timestamp"], va_eff["target_low_review"]):
            assign_rows.append({"fold_id": k, "role": "Fold_Val_Effective", "order_id": str(oid), "prediction_timestamp": ts_v})

        reg_rows.append(
            {
                "Fold_ID": k,
                "Train_Start": str(tr_eff["prediction_timestamp"].min()),
                "Train_End": str(tr_eff["prediction_timestamp"].max()),
                "Fold_Train_Cutoff": str(fold_va_min_ts),
                "Val_Start": str(va_eff["prediction_timestamp"].min()),
                "Val_End": str(va_eff["prediction_timestamp"].max()),
                "Fold_Eval_Label_Cutoff": str(c_val),
                "Train_Nominal_Count": int(len(tr_nom)),
                "Train_Effective_Count": int(len(tr_eff)),
                "Val_Nominal_Count": int(len(va_nom)),
                "Val_Effective_Count": int(len(va_eff)),
                "Train_Order_SHA256_16": tr_hash[:16],
                "Val_Order_SHA256_16": va_hash[:16],
            }
        )
        purge_rows.append(
            {
                "Fold_ID": k,
                "Train_Nominal": int(len(tr_nom)),
                "Train_Effective": int(len(tr_eff)),
                "Train_Purged": int(len(tr_nom) - len(tr_eff)),
                "Train_Purged_Rate": round((len(tr_nom) - len(tr_eff)) / len(tr_nom), 6),
                "Train_Label_Cutoff": str(fold_va_min_ts),
                "Val_Nominal": int(len(va_nom)),
                "Val_Effective": int(len(va_eff)),
                "Val_Purged": int(len(va_nom) - len(va_eff)),
                "Val_Purged_Rate": round((len(va_nom) - len(va_eff)) / len(va_nom), 6),
                "Val_Label_Cutoff": str(c_val),
            }
        )
        dist_rows.append(
            {
                "Fold_ID": k,
                "Train_Eff_Count": int(len(tr_eff)),
                "Train_Pos_Count": tr_pos,
                "Train_Neg_Count": tr_neg,
                "Train_Pos_Rate": round(tr_pos / len(tr_eff), 6),
                "Val_Eff_Count": int(len(va_eff)),
                "Val_Pos_Count": va_pos,
                "Val_Neg_Count": va_neg,
                "Val_Pos_Rate": round(va_pos / len(va_eff), 6),
            }
        )

        strict_ok = bool(tr_eff["prediction_timestamp"].max() < va_eff["prediction_timestamp"].min())
        no_id_overlap = len(set(tr_eff["order_id"]) & set(va_eff["order_id"])) == 0
        lbl_ok_tr = bool((tr_eff["label_available_at"] < fold_va_min_ts).all())
        lbl_ok_va = bool((va_eff["label_available_at"] < c_val).all())
        enough_classes = tr_pos >= 100 and tr_neg >= 100 and va_pos >= 100 and va_neg >= 100
        val_rows.append(
            {
                "Fold_ID": k,
                "Strict_Timestamp_Order": strict_ok,
                "Zero_Order_Overlap": no_id_overlap,
                "Train_Labels_Before_Val_Start": lbl_ok_tr,
                "Val_Labels_Before_Outer_Val_Start": lbl_ok_va,
                "Both_Classes_Sufficient": enough_classes,
                "AP_And_ROC_AUC_Defined": bool(tr_pos > 0 and va_pos > 0 and va_neg > 0),
                "Status": "PASS" if (strict_ok and no_id_overlap and lbl_ok_tr and lbl_ok_va and enough_classes) else "FAIL",
            }
        )

    assign_df = pd.DataFrame(assign_rows)
    assign_df.to_parquet(splits_dir / "cv_fold_assignments.parquet", index=False)

    reg_df = pd.DataFrame(reg_rows)
    purge_df = pd.DataFrame(purge_rows)
    dist_df = pd.DataFrame(dist_rows)
    val_df = pd.DataFrame(val_rows)

    reg_df.to_csv(tbl_dir / "cv_fold_registry.csv", index=False, encoding="utf-8")
    purge_df.to_csv(tbl_dir / "cv_label_purging_summary.csv", index=False, encoding="utf-8")
    dist_df.to_csv(tbl_dir / "cv_fold_distribution.csv", index=False, encoding="utf-8")
    val_df.to_csv(tbl_dir / "cv_fold_validation.csv", index=False, encoding="utf-8")

    return {
        "cv_fold_registry": reg_df,
        "cv_label_purging_summary": purge_df,
        "cv_fold_distribution": dist_df,
        "cv_fold_validation": val_df,
        "cv_hashes": cv_hashes,
    }
