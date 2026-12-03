"""Product, category (primary vs participation), physical characteristics, and Pareto analysis (TASK 03.10 & W12)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.business_analysis.kpi import wilson_ci
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def run_product_analysis(
    df: pd.DataFrame,
    items_enriched: pd.DataFrame,
    category_bridge: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Analyze primary categories, category participation (bridge), product attributes, and Pareto shares."""
    eda_cfg = load_yaml_config("configs/eda_config.yaml")
    out_dir = resolve_project_path("artifacts/tables/eda")
    out_dir.mkdir(parents=True, exist_ok=True)
    min_cat = int(eda_cfg["eda"]["low_sample_rules"]["proposed_category_min_orders"])

    orders_items = df[df["has_items"]].copy()
    tot_orders = len(orders_items)

    # 1. Primary Category Analysis (additive across unique order_ids)
    prim_rows = []
    for cat, sub in orders_items.groupby("primary_category_english", dropna=False):
        n_all = int(len(sub))
        kpi_sub = sub[sub["eligible_for_delivery_kpi"]]
        n_kpi = int(len(kpi_sub))
        n_late = int((kpi_sub["is_late"] == 1).sum())
        ci_l, ci_h = wilson_ci(n_late, n_kpi)
        rev_sub = sub[sub["has_review"]]
        n_rev = int(len(rev_sub))
        n_low_rev = int((rev_sub["review_score"] <= 2).sum())

        prim_rows.append(
            {
                "Population": "POP_DELIVERY_KPI (Primary Category — Additive)",
                "Group": str(cat),
                "Total_Orders": n_all,
                "Total_Items_In_Orders": int(sub["n_items"].sum()),
                "Total_Price_BRL": round(float(sub["total_price"].sum()), 2),
                "Mean_Order_Value_BRL": round(float(sub["total_price"].mean()), 2),
                "Mean_Freight_BRL": round(float(sub["total_freight"].mean()), 2),
                "Median_Weight_g": float(sub["total_product_weight_g"].dropna().median()) if sub["total_product_weight_g"].notna().any() else np.nan,
                "Median_Volume_cm3": float(sub["total_product_volume_cm3"].dropna().median()) if sub["total_product_volume_cm3"].notna().any() else np.nan,
                "Median_Distance_Km": float(sub["primary_seller_distance_km"].dropna().median()) if sub["primary_seller_distance_km"].notna().any() else np.nan,
                "Numerator": n_late,
                "Denominator": n_kpi,
                "Rate": (n_late / n_kpi) if n_kpi > 0 else np.nan,
                "CI_Low": ci_l,
                "CI_High": ci_h,
                "Sample_Size": n_kpi,
                "Coverage": round(n_kpi / n_all, 6) if n_all > 0 else np.nan,
                "Order_Share": round(n_all / tot_orders, 6),
                "Low_Sample_Flag": n_kpi < min_cat,
                "Median_Late_Days": float(kpi_sub.loc[kpi_sub["is_late"] == 1, "late_days"].median()) if n_late > 0 else np.nan,
                "Reviewed_Orders": n_rev,
                "Low_Review_Orders": n_low_rev,
                "Low_Review_Rate": (n_low_rev / n_rev) if n_rev > 0 else np.nan,
            }
        )
    prim_df = pd.DataFrame(prim_rows).sort_values(["Total_Orders", "Group"], ascending=[False, True]).reset_index(drop=True)
    prim_df.to_csv(out_dir / "primary_category_analysis.csv", index=False, encoding="utf-8")

    # 2. Category Participation Analysis (via order_category_bridge — non-additive across orders!)
    bridge_m = category_bridge.merge(
        df[
            [
                "order_id",
                "eligible_for_delivery_kpi",
                "is_late",
                "has_review",
                "review_score",
            ]
        ],
        on="order_id",
        how="left",
        validate="many_to_one",
    )
    part_rows = []
    for cat, sub in bridge_m.groupby("product_category_clean_en", dropna=False):
        n_part = int(sub["order_id"].nunique())
        kpi_sub = sub[sub["eligible_for_delivery_kpi"]]
        n_kpi = int(kpi_sub["order_id"].nunique())
        n_late = int(kpi_sub.loc[kpi_sub["is_late"] == 1, "order_id"].nunique())
        ci_l, ci_h = wilson_ci(n_late, n_kpi)
        rev_sub = sub[sub["has_review"]]
        n_rev = int(rev_sub["order_id"].nunique())
        n_low_rev = int(rev_sub.loc[rev_sub["review_score"] <= 2, "order_id"].nunique())
        part_rows.append(
            {
                "Population": "POP_DELIVERY_KPI (Category Participation — Non-Additive)",
                "Group": str(cat),
                "Participating_Orders": n_part,
                "Item_Count_In_Category": int(sub["item_count_for_category"].sum()),
                "Item_Price_Sum_BRL": round(float(sub["price_sum_for_category"].sum()), 2),
                "Item_Freight_Sum_BRL": round(float(sub["freight_sum_for_category"].sum()), 2),
                "Numerator": n_late,
                "Denominator": n_kpi,
                "Rate": (n_late / n_kpi) if n_kpi > 0 else np.nan,
                "CI_Low": ci_l,
                "CI_High": ci_h,
                "Sample_Size": n_kpi,
                "Coverage": round(n_kpi / n_part, 6) if n_part > 0 else np.nan,
                "Low_Sample_Flag": n_kpi < min_cat,
                "Low_Review_Orders": n_low_rev,
                "Reviewed_Orders": n_rev,
                "Low_Review_Rate": (n_low_rev / n_rev) if n_rev > 0 else np.nan,
                "Warning": "Tổng Participating_Orders các danh mục > số đơn duy nhất do đơn đa danh mục (W12)",
            }
        )
    part_df = pd.DataFrame(part_rows).sort_values(["Participating_Orders", "Group"], ascending=[False, True]).reset_index(drop=True)
    part_df.to_csv(out_dir / "category_participation_analysis.csv", index=False, encoding="utf-8")

    # 3. Multi-category & Physical Characteristics Analysis (including 100% weight/volume coverage sensitivity)
    char_rows = []
    # Multi-category breakdown
    orders_items["category_complexity"] = np.where(
        orders_items["is_multi_raw_category"],
        "Đa danh mục (gốc >1)",
        np.where(orders_items["is_multi_category"], "1 danh mục xác định + unknown", "Đơn danh mục (hoặc chỉ unknown)"),
    )
    for grp_name, sub in orders_items.groupby("category_complexity"):
        char_rows.append(_char_row("Category_Complexity", grp_name, sub))

    # Weight bins on 100% weight-covered orders vs all observed
    for cov_label, base_sub in [
        ("Weight_Bins_Complete_Coverage_100pct", orders_items[orders_items["has_complete_weight"] & orders_items["total_product_weight_g"].notna()].copy()),
        ("Weight_Bins_All_Observed", orders_items[orders_items["total_product_weight_g"].notna()].copy()),
    ]:
        base_sub["w_bin"] = pd.cut(
            base_sub["total_product_weight_g"],
            bins=[-1, 500, 2000, 5000, 10000, 1e9],
            labels=["<= 500 g", "500 g – 2 kg", "2 – 5 kg", "5 – 10 kg", "> 10 kg"],
        )
        for b, sub in base_sub.groupby("w_bin", observed=False):
            char_rows.append(_char_row(cov_label, str(b), sub))

    # Volume bins on 100% volume coverage
    vol_sub = orders_items[orders_items["has_complete_volume"] & orders_items["total_product_volume_cm3"].notna()].copy()
    vol_sub["v_bin"] = pd.cut(
        vol_sub["total_product_volume_cm3"],
        bins=[-1, 2000, 10000, 30000, 1e12],
        labels=["<= 2,000 cm3", "2,000 – 10,000 cm3", "10,000 – 30,000 cm3", "> 30,000 cm3"],
    )
    for b, sub in vol_sub.groupby("v_bin", observed=False):
        char_rows.append(_char_row("Volume_Bins_Complete_Coverage_100pct", str(b), sub))

    char_df = pd.DataFrame(char_rows)
    char_df.to_csv(out_dir / "product_characteristic_analysis.csv", index=False, encoding="utf-8")

    # 4. Pareto Analysis on Primary Categories (real cumulative share, no forced 80/20 claim)
    pareto = prim_df[["Group", "Total_Orders", "Denominator", "Numerator", "Rate", "Low_Review_Orders", "Reviewed_Orders", "Low_Review_Rate"]].copy()
    pareto = pareto.sort_values("Numerator", ascending=False).reset_index(drop=True)
    tot_late = int(pareto["Numerator"].sum())
    tot_low_rev = int(pareto["Low_Review_Orders"].sum())
    pareto["Share_Of_Total_Late_Orders"] = pareto["Numerator"] / tot_late if tot_late > 0 else np.nan
    pareto["Cumulative_Late_Orders_Share"] = pareto["Share_Of_Total_Late_Orders"].cumsum()
    pareto["Share_Of_Low_Review_Orders"] = pareto["Low_Review_Orders"] / tot_low_rev if tot_low_rev > 0 else np.nan
    pareto["Category_Rank_By_Late_Count"] = np.arange(1, len(pareto) + 1)
    pareto["Category_Share_Pct"] = pareto["Category_Rank_By_Late_Count"] / len(pareto)
    pareto.to_csv(out_dir / "category_pareto_analysis.csv", index=False, encoding="utf-8")

    return {
        "primary_category": prim_df,
        "category_participation": part_df,
        "product_characteristics": char_df,
        "category_pareto": pareto,
    }


def _char_row(dimension: str, group: str, sub: pd.DataFrame) -> dict[str, object]:
    n_all = int(len(sub))
    kpi_sub = sub[sub["eligible_for_delivery_kpi"]]
    n_kpi = int(len(kpi_sub))
    n_late = int((kpi_sub["is_late"] == 1).sum())
    ci_l, ci_h = wilson_ci(n_late, n_kpi)
    rev_sub = sub[sub["has_review"]]
    n_rev = int(len(rev_sub))
    n_low = int((rev_sub["review_score"] <= 2).sum())
    return {
        "Dimension": dimension,
        "Population": "POP_DELIVERY_KPI",
        "Group": group,
        "Total_Orders": n_all,
        "Numerator": n_late,
        "Denominator": n_kpi,
        "Rate": (n_late / n_kpi) if n_kpi > 0 else np.nan,
        "CI_Low": ci_l,
        "CI_High": ci_h,
        "Sample_Size": n_kpi,
        "Coverage": round(n_kpi / n_all, 6) if n_all > 0 else np.nan,
        "Low_Sample_Flag": n_kpi < 30,
        "Mean_Freight_BRL": round(float(sub["total_freight"].mean()), 2) if n_all > 0 else np.nan,
        "Median_Distance_Km": float(sub["primary_seller_distance_km"].dropna().median()) if sub["primary_seller_distance_km"].notna().any() else np.nan,
        "Low_Review_Rate": (n_low / n_rev) if n_rev > 0 else np.nan,
    }
