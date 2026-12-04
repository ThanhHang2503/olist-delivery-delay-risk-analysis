"""Random Forest Native Impurity Importance Extraction & Aggregation (TASK 10.9)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.explainability.explainability_config import load_locked_main_pipeline, load_task10_configs
from src.explainability.feature_mapping import build_feature_mapping_registries
from src.utils.paths import resolve_project_path


def extract_rf_native_importance() -> dict[str, pd.DataFrame]:
    """Extract clf.feature_importances_ (MDI) across 563 cols -> 66 raw -> 8 groups without refit."""
    cfgs = load_task10_configs()
    out_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["comparison_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    maps = build_feature_mapping_registries()
    tmap_df, raw_map_df, vi_df = maps["transformed"], maps["raw"], maps["vietnamese"]
    vi_idx = vi_df.set_index("Raw_Feature_Name")

    pipe = load_locked_main_pipeline()
    clf = pipe.named_steps["classifier"]
    imp = np.asarray(clf.feature_importances_, dtype="float64")
    if len(imp) != 563 or np.any(imp < 0) or abs(float(imp.sum()) - 1.0) > 1e-6:
        raise RuntimeError(f"Unexpected RF native importance vector: len={len(imp)}, sum={float(imp.sum())}")

    t_df = tmap_df.sort_values("Transformed_Feature_Index").copy()
    t_df["RF_Native_MDI_Importance"] = imp
    t_df["Rank_Native_Transformed"] = t_df["RF_Native_MDI_Importance"].rank(ascending=False, method="min").astype("int64")
    t_df["Epistemic_Status"] = "POST_HOC_EXPLORATORY"
    t_df["Limitation_Note"] = "MDI biased toward high-cardinality/continuous splits; correlative only."
    t_df = t_df.sort_values("Rank_Native_Transformed").reset_index(drop=True)

    raw_agg = (
        t_df.groupby(["Raw_Feature_Name", "Feature_Group_ID", "Feature_Group"], as_index=False)["RF_Native_MDI_Importance"]
        .sum()
        .merge(raw_map_df[["Raw_Feature_Name", "Transformed_Column_Count"]], on="Raw_Feature_Name", how="left")
    )
    raw_agg["Vietnamese_Label"] = raw_agg["Raw_Feature_Name"].map(vi_idx["Vietnamese_Label"])
    raw_agg["Rank_Native_Raw"] = raw_agg["RF_Native_MDI_Importance"].rank(ascending=False, method="min").astype("int64")
    raw_agg["Epistemic_Status"] = "POST_HOC_EXPLORATORY"
    raw_agg = raw_agg.sort_values("Rank_Native_Raw").reset_index(drop=True)

    grp_agg = (
        raw_agg.groupby(["Feature_Group_ID", "Feature_Group"], as_index=False)
        .agg(
            N_Raw_Features=("Raw_Feature_Name", "count"),
            N_Transformed_Features=("Transformed_Column_Count", "sum"),
            RF_Native_MDI_Importance=("RF_Native_MDI_Importance", "sum"),
        )
    )
    grp_agg["Rank_Native_Group"] = grp_agg["RF_Native_MDI_Importance"].rank(ascending=False, method="min").astype("int64")
    grp_agg["Epistemic_Status"] = "POST_HOC_EXPLORATORY"
    grp_agg = grp_agg.sort_values("Rank_Native_Group").reset_index(drop=True)

    t_df.to_csv(out_dir / "rf_native_transformed_importance.csv", index=False, encoding="utf-8")
    raw_agg.to_csv(out_dir / "rf_native_raw_importance.csv", index=False, encoding="utf-8")
    grp_agg.to_csv(out_dir / "rf_native_group_importance.csv", index=False, encoding="utf-8")
    return {"transformed": t_df, "raw": raw_agg, "group": grp_agg}
