"""Explainability Stability Analysis (Val vs Test, Monthly, Segments, Alt-Seed) & EXP-PROP-02 Reconciliation (TASK 10.15-10.16)."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from src.explainability.explainability_config import load_task10_configs
from src.explainability.feature_mapping import build_feature_mapping_registries
from src.explainability.shap_aggregation import aggregate_shap_matrices
from src.utils.paths import resolve_project_path


def run_explainability_stability_analysis() -> dict[str, pd.DataFrame]:
    """Compare SHAP rankings across Val vs Test, Test months, key business segments & alt seed 123."""
    cfgs = load_task10_configs()
    glob_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["global_dir"])
    stab_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["stability_dir"])
    stab_dir.mkdir(parents=True, exist_ok=True)

    raw_imp = pd.read_csv(glob_dir / "global_shap_raw_importance.csv")
    shap_df = pd.read_parquet(glob_dir / "shap_dependence_data.parquet")
    sr = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    shap_df = shap_df.merge(sr[["order_id", "prediction_timestamp"]], on="order_id", how="left", validate="one_to_one")
    shap_df["Month_T1"] = pd.to_datetime(shap_df["prediction_timestamp"]).dt.to_period("M").astype(str)

    # 1. Validation vs Test Raw Importance Comparison
    v_sub = raw_imp[raw_imp["Population"] == "Effective_Validation"][
        ["Raw_Feature_Name", "Feature_Group", "Net_Raw_Mean_Abs_SHAP", "Mean_Signed_SHAP", "Rank_Net_Raw_SHAP"]
    ].rename(columns={"Net_Raw_Mean_Abs_SHAP": "Val_Mean_Abs_SHAP", "Mean_Signed_SHAP": "Val_Signed_SHAP", "Rank_Net_Raw_SHAP": "Val_Rank"})
    t_sub = raw_imp[raw_imp["Population"] == "Nominal_Test"][
        ["Raw_Feature_Name", "Net_Raw_Mean_Abs_SHAP", "Mean_Signed_SHAP", "Rank_Net_Raw_SHAP"]
    ].rename(columns={"Net_Raw_Mean_Abs_SHAP": "Test_Mean_Abs_SHAP", "Mean_Signed_SHAP": "Test_Signed_SHAP", "Rank_Net_Raw_SHAP": "Test_Rank"})

    vt_df = v_sub.merge(t_sub, on="Raw_Feature_Name", validate="one_to_one")
    vt_df["Delta_Mean_Abs_SHAP_Test_Minus_Val"] = vt_df["Test_Mean_Abs_SHAP"] - vt_df["Val_Mean_Abs_SHAP"]
    vt_df["Rank_Shift_Val_Minus_Test"] = vt_df["Val_Rank"] - vt_df["Test_Rank"]
    vt_df["Spearman_Rank_Agreement_Val_vs_Test"] = float(spearmanr(vt_df["Val_Mean_Abs_SHAP"], vt_df["Test_Mean_Abs_SHAP"]).statistic)
    top10_v = set(vt_df.sort_values("Val_Rank").head(10)["Raw_Feature_Name"])
    top10_t = set(vt_df.sort_values("Test_Rank").head(10)["Raw_Feature_Name"])
    vt_df["Top10_Overlap_Count"] = len(top10_v & top10_t)
    vt_df = vt_df.sort_values("Val_Rank").reset_index(drop=True)

    # 2. Monthly Stability inside Nominal Test (2018-06, 2018-07 low-AP month, 2018-08)
    test_shap = shap_df[shap_df["Population"] == "Nominal_Test"].copy()
    raw_cols = list(cfgs["feature_schema"]["input_features"])
    m_rows = []
    for ym in ["2018-06", "2018-07", "2018-08"]:
        sub = test_shap[test_shap["Month_T1"] == ym]
        n_m = len(sub)
        if n_m == 0:
            continue
        means = {c: float(np.mean(np.abs(sub[f"shap__{c}"].to_numpy()))) for c in raw_cols}
        ranks = pd.Series(means).rank(ascending=False, method="min")
        for c in raw_cols:
            m_rows.append(
                {
                    "Month_T1": ym,
                    "Sample_Size": n_m,
                    "Mean_Prob_Class1": float(sub["Prob_Class1"].mean()),
                    "Raw_Feature_Name": c,
                    "Mean_Abs_SHAP": means[c],
                    "Mean_Signed_SHAP": float(np.mean(sub[f"shap__{c}"].to_numpy())),
                    "Month_Rank": int(ranks[c]),
                    "Epistemic_Status": "POST_HOC_EXPLORATORY (SHAP difference != proven concept drift)",
                }
            )
    monthly_df = pd.DataFrame(m_rows)

    # 3. Segment Stability on Nominal Test sample
    test_shap["Segment_Seller"] = np.where(test_shap["val__is_multi_seller"] == 1, "Multi-Seller", "Single-Seller")
    test_shap["Segment_Distance"] = np.where(
        pd.to_numeric(test_shap["val__primary_seller_distance_km"], errors="coerce").fillna(-1) > 1000,
        "Long_Distance (>1000km)",
        "Short_Or_Mid (<=1000km)",
    )
    test_shap["Segment_Geo_SP"] = np.where(test_shap["val__customer_state_clean"] == "SP", "Customer_SP", "Customer_NonSP")
    seg_rows = []
    for dim_col in ["Segment_Seller", "Segment_Distance", "Segment_Geo_SP"]:
        for seg_val, grp in test_shap.groupby(dim_col):
            means = {c: float(np.mean(np.abs(grp[f"shap__{c}"].to_numpy()))) for c in raw_cols}
            ranks = pd.Series(means).rank(ascending=False, method="min")
            top10 = sorted(means.items(), key=lambda kv: kv[1], reverse=True)[:15]
            for c, val in top10:
                seg_rows.append(
                    {
                        "Segment_Dimension": dim_col,
                        "Segment_Label": str(seg_val),
                        "Sample_Size": int(len(grp)),
                        "Mean_Score": float(grp["Prob_Class1"].mean()),
                        "Raw_Feature_Name": c,
                        "Mean_Abs_SHAP": val,
                        "Mean_Signed_SHAP": float(np.mean(grp[f"shap__{c}"].to_numpy())),
                        "Segment_Rank": int(ranks[c]),
                        "Epistemic_Status": "POST_HOC_EXPLORATORY",
                    }
                )
    seg_df = pd.DataFrame(seg_rows)

    # 4. Sampling Sensitivity: Test seed=42 (1,000) vs Test alt-seed=123 (500)
    a_sub = raw_imp[raw_imp["Population"] == "Nominal_Test_AltSeed123"][
        ["Raw_Feature_Name", "Net_Raw_Mean_Abs_SHAP", "Rank_Net_Raw_SHAP"]
    ].rename(columns={"Net_Raw_Mean_Abs_SHAP": "AltSeed123_Mean_Abs_SHAP", "Rank_Net_Raw_SHAP": "AltSeed123_Rank"})
    sens_merge = t_sub.merge(a_sub, on="Raw_Feature_Name", validate="one_to_one")
    rho_seed = float(spearmanr(sens_merge["Test_Mean_Abs_SHAP"], sens_merge["AltSeed123_Mean_Abs_SHAP"]).statistic)
    ov10 = len(set(sens_merge.sort_values("Test_Rank").head(10)["Raw_Feature_Name"]) & set(sens_merge.sort_values("AltSeed123_Rank").head(10)["Raw_Feature_Name"]))
    ov20 = len(set(sens_merge.sort_values("Test_Rank").head(20)["Raw_Feature_Name"]) & set(sens_merge.sort_values("AltSeed123_Rank").head(20)["Raw_Feature_Name"]))
    sens_df = pd.DataFrame(
        [
            {
                "Comparison": "Nominal_Test_Seed42_1000 vs Nominal_Test_Seed123_500",
                "Spearman_Rank_Rho": rho_seed,
                "Top10_Overlap": ov10,
                "Top20_Overlap": ov20,
                "Max_Abs_Importance_Diff": float((sens_merge["Test_Mean_Abs_SHAP"] - sens_merge["AltSeed123_Mean_Abs_SHAP"]).abs().max()),
                "Epistemic_Status": "POST_HOC_EXPLORATORY",
            }
        ]
    )

    vt_df.to_csv(stab_dir / "validation_test_shap_comparison.csv", index=False, encoding="utf-8")
    monthly_df.to_csv(stab_dir / "monthly_shap_stability.csv", index=False, encoding="utf-8")
    seg_df.to_csv(stab_dir / "segment_shap_comparison.csv", index=False, encoding="utf-8")
    sens_df.to_csv(stab_dir / "sampling_sensitivity_summary.csv", index=False, encoding="utf-8")
    return {"val_test": vt_df, "monthly": monthly_df, "segments": seg_df, "sampling_sensitivity": sens_df}
