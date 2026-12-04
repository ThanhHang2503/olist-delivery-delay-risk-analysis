"""Triangulated Comparison: Global SHAP vs Permutation AP vs RF Native Importance (TASK 10.11)."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import kendalltau, spearmanr

from src.explainability.explainability_config import load_task10_configs
from src.utils.paths import resolve_project_path


def run_importance_method_comparison() -> dict[str, pd.DataFrame]:
    """Compare Global SHAP, Permutation AP, and RF Native MDI across 66 raw features."""
    cfgs = load_task10_configs()
    glob_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["global_dir"])
    perm_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["permutation_dir"])
    comp_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["comparison_dir"])
    comp_dir.mkdir(parents=True, exist_ok=True)

    shap_raw = pd.read_csv(glob_dir / "global_shap_raw_importance.csv")
    perm_raw = pd.read_csv(perm_dir / "permutation_raw_importance.csv")
    nat_raw = pd.read_csv(comp_dir / "rf_native_raw_importance.csv")

    merged_parts = []
    agree_rows = []
    for pop_lbl, ep_st in [("Effective_Validation", "PRE_REGISTERED_DESCRIPTIVE"), ("Nominal_Test", "POST_HOC_EXPLORATORY")]:
        s_sub = shap_raw[shap_raw["Population"] == pop_lbl][
            ["Raw_Feature_Name", "Vietnamese_Label", "Feature_Group_ID", "Feature_Group", "Net_Raw_Mean_Abs_SHAP", "Gross_Component_Mean_Abs_SHAP", "Mean_Signed_SHAP", "Rank_Net_Raw_SHAP"]
        ].rename(columns={"Rank_Net_Raw_SHAP": "Rank_SHAP"})
        p_sub = perm_raw[perm_raw["Population"] == pop_lbl][
            ["Raw_Feature_Name", "Mean_Delta_AP", "Std_Delta_AP", "Rank_Permutation_AP"]
        ].rename(columns={"Mean_Delta_AP": "Permutation_Mean_Delta_AP", "Std_Delta_AP": "Permutation_Std_Delta_AP", "Rank_Permutation_AP": "Rank_Permutation"})
        n_sub = nat_raw[["Raw_Feature_Name", "RF_Native_MDI_Importance", "Rank_Native_Raw"]].rename(columns={"Rank_Native_Raw": "Rank_Native"})

        m = s_sub.merge(p_sub, on="Raw_Feature_Name", validate="one_to_one").merge(n_sub, on="Raw_Feature_Name", validate="one_to_one")
        m["Population"] = pop_lbl
        m["Epistemic_Status"] = ep_st
        m["Mean_Rank_3Methods"] = (m["Rank_SHAP"] + m["Rank_Permutation"] + m["Rank_Native"]) / 3.0
        m = m.sort_values("Rank_SHAP").reset_index(drop=True)
        merged_parts.append(m)

        pairs = [
            ("SHAP_vs_Permutation_AP", "Net_Raw_Mean_Abs_SHAP", "Permutation_Mean_Delta_AP"),
            ("SHAP_vs_RF_Native_MDI", "Net_Raw_Mean_Abs_SHAP", "RF_Native_MDI_Importance"),
            ("Permutation_AP_vs_RF_Native_MDI", "Permutation_Mean_Delta_AP", "RF_Native_MDI_Importance"),
        ]
        for pname, c1, c2 in pairs:
            rho = float(spearmanr(m[c1], m[c2]).statistic)
            tau = float(kendalltau(m[c1], m[c2]).statistic)
            row: dict[str, object] = {
                "Population": pop_lbl,
                "Method_Pair": pname,
                "Spearman_Rank_Rho": rho,
                "Kendall_Tau": tau,
                "Tie_Handling": "average_rank (scipy default)",
            }
            for k in (5, 10, 20):
                s1 = set(m.sort_values(c1, ascending=False).head(k)["Raw_Feature_Name"])
                s2 = set(m.sort_values(c2, ascending=False).head(k)["Raw_Feature_Name"])
                inter = len(s1 & s2)
                union = len(s1 | s2)
                row[f"Top{k}_Overlap"] = inter
                row[f"Top{k}_Jaccard"] = inter / max(union, 1)
            agree_rows.append(row)

    comp_df = pd.concat(merged_parts, ignore_index=True)
    agree_df = pd.DataFrame(agree_rows)

    # Correlated / Redundant Feature Group Diagnostics on Effective Validation
    val_df = comp_df[comp_df["Population"] == "Effective_Validation"].set_index("Raw_Feature_Name")
    redundancy_clusters = {
        "Value_vs_Payment": ["total_price", "mean_item_price", "primary_item_price", "value_per_item", "total_payment_value"],
        "Freight_Derived": ["total_freight", "freight_ratio", "freight_per_item", "freight_per_kg", "distance_x_freight"],
        "Distance_Aggregates": ["primary_seller_distance_km", "mean_seller_customer_distance_km", "min_seller_customer_distance_km", "max_seller_customer_distance_km"],
        "Cyclical_Time_Month": ["purchase_month", "purchase_month_sin", "purchase_month_cos"],
        "Order_Complexity": ["n_items", "n_distinct_products", "n_distinct_sellers", "n_distinct_categories", "is_multi_seller", "is_multi_category"],
        "Product_Weight_Volume": ["total_product_weight_g", "max_product_weight_g", "weight_per_item", "total_product_volume_cm3", "max_product_volume_cm3", "volume_per_item"],
    }
    red_rows = []
    for clus, cols in redundancy_clusters.items():
        present = [c for c in cols if c in val_df.index]
        sub = val_df.loc[present]
        red_rows.append(
            {
                "Redundancy_Cluster": clus,
                "Features": ", ".join(present),
                "N_Features": len(present),
                "Sum_SHAP_Net_Val": float(sub["Net_Raw_Mean_Abs_SHAP"].sum()),
                "Top_Feature_By_SHAP": str(sub["Net_Raw_Mean_Abs_SHAP"].idxmax()),
                "Sum_Permutation_AP_Val": float(sub["Permutation_Mean_Delta_AP"].sum()),
                "Top_Feature_By_PermAP": str(sub["Permutation_Mean_Delta_AP"].idxmax()),
                "Sum_RF_Native_MDI": float(sub["RF_Native_MDI_Importance"].sum()),
                "Interpretation_Note": "Correlated features can share attribution in SHAP/MDI while single-feature permutation shows smaller drop due to remaining collinear proxies.",
            }
        )
    red_df = pd.DataFrame(red_rows)

    comp_df.to_csv(comp_dir / "importance_method_comparison.csv", index=False, encoding="utf-8")
    agree_df.to_csv(comp_dir / "importance_rank_agreement.csv", index=False, encoding="utf-8")
    red_df.to_csv(comp_dir / "importance_redundancy_diagnostics.csv", index=False, encoding="utf-8")
    return {"comparison": comp_df, "agreement": agree_df, "redundancy": red_df}
