"""Signed SHAP Aggregation: 563 Transformed -> 66 Raw Features -> 8 Feature Groups (TASK 10.5)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.explainability.explainability_config import load_task10_configs
from src.utils.paths import resolve_project_path


def aggregate_shap_matrices(shap_563: np.ndarray, tmap_df: pd.DataFrame, raw_cols: list[str]) -> dict[str, Any]:
    """Sum signed SHAP contributions cleanly across one-hot/numeric components -> 66 raw -> 8 groups."""
    n = shap_563.shape[0]
    if shap_563.shape[1] != 563:
        raise ValueError(f"Expected 563 transformed cols, got {shap_563.shape[1]}")

    tmap_sorted = tmap_df.sort_values("Transformed_Feature_Index")
    raw_names = list(raw_cols)
    raw_idx_map = {c: i for i, c in enumerate(raw_names)}

    shap_66 = np.zeros((n, len(raw_names)), dtype="float64")
    gross_66 = np.zeros(len(raw_names), dtype="float64")
    for raw_name, grp in tmap_sorted.groupby("Raw_Feature_Name"):
        idxs = grp["Transformed_Feature_Index"].to_numpy(dtype="int64")
        col_slice = shap_563[:, idxs]
        shap_66[:, raw_idx_map[str(raw_name)]] = col_slice.sum(axis=1)
        gross_66[raw_idx_map[str(raw_name)]] = float(np.mean(np.abs(col_slice), axis=0).sum())

    # 8 Feature Groups
    group_map = tmap_sorted[["Raw_Feature_Name", "Feature_Group_ID", "Feature_Group"]].drop_duplicates().set_index("Raw_Feature_Name")
    group_ids = list(group_map["Feature_Group_ID"].unique())
    shap_8 = np.zeros((n, len(group_ids)), dtype="float64")
    gross_8_from_563 = np.zeros(len(group_ids), dtype="float64")
    gross_8_from_66 = np.zeros(len(group_ids), dtype="float64")
    group_names = []

    for gi, gid in enumerate(group_ids):
        raw_in_g = [c for c in raw_names if group_map.loc[c, "Feature_Group_ID"] == gid]
        group_names.append(str(group_map.loc[raw_in_g[0], "Feature_Group"]))
        r_idxs = [raw_idx_map[c] for c in raw_in_g]
        t_idxs = tmap_sorted[tmap_sorted["Feature_Group_ID"] == gid]["Transformed_Feature_Index"].to_numpy(dtype="int64")
        shap_8[:, gi] = shap_66[:, r_idxs].sum(axis=1)
        gross_8_from_563[gi] = float(np.mean(np.abs(shap_563[:, t_idxs]), axis=0).sum())
        gross_8_from_66[gi] = float(np.mean(np.abs(shap_66[:, r_idxs]), axis=0).sum())

    return {
        "shap_66": shap_66,
        "gross_66": gross_66,
        "raw_names": raw_names,
        "shap_8": shap_8,
        "group_ids": group_ids,
        "group_names": group_names,
        "gross_8_from_563": gross_8_from_563,
        "gross_8_from_66": gross_8_from_66,
    }
