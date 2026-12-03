"""Geographic, route, intra/inter-state, distance, and geolocation sensitivity analysis (TASK 03.9 & W10)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from src.business_analysis.kpi import wilson_ci
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def _summarize_geo_group(
    df: pd.DataFrame,
    group_col: str | list[str],
    population_id: str,
    min_sample: int = 30,
) -> pd.DataFrame:
    """Summarize order volume, delivery KPIs, transit/processing times, and review rates by geographic group."""
    tot_all = len(df)
    grp_cols = [group_col] if isinstance(group_col, str) else list(group_col)
    work = df.copy()
    for c in grp_cols:
        work[c] = work[c].astype("string").fillna("unknown")

    rows = []
    for keys, sub in work.groupby(grp_cols, dropna=False):
        key_tuple = keys if isinstance(keys, tuple) else (keys,)
        n_all = int(len(sub))
        kpi_sub = sub[sub["eligible_for_delivery_kpi"]]
        n_kpi = int(len(kpi_sub))
        n_late = int((kpi_sub["is_late"] == 1).sum())
        late_rate = (n_late / n_kpi) if n_kpi > 0 else np.nan
        ci_l, ci_h = wilson_ci(n_late, n_kpi)

        rev_sub = sub[sub["has_review"]]
        n_rev = int(len(rev_sub))
        n_low_rev = int((rev_sub["review_score"] <= 2).sum())
        low_rev_rate = (n_low_rev / n_rev) if n_rev > 0 else np.nan

        proc = sub[sub["eligible_for_processing_kpi"]]["processing_time_hours"].dropna()
        tran = sub[sub["eligible_for_transit_kpi"]]["transit_time_hours"].dropna()
        tot_h = kpi_sub["total_delivery_time_hours"].dropna()
        dist = sub["primary_seller_distance_km"].dropna()

        rec: dict[str, Any] = {
            "Population": population_id,
        }
        if len(grp_cols) == 1:
            rec["Group"] = str(key_tuple[0])
        else:
            for c, val in zip(grp_cols, key_tuple):
                rec[c] = str(val)
            rec["Group"] = f"{key_tuple[0]} | {key_tuple[1]}"

        rec.update(
            {
                "Total_Orders": n_all,
                "Numerator": n_late,
                "Denominator": n_kpi,
                "Rate": late_rate,
                "CI_Low": ci_l,
                "CI_High": ci_h,
                "Sample_Size": n_kpi,
                "Coverage": round(n_kpi / n_all, 6) if n_all > 0 else np.nan,
                "Order_Share": round(n_all / tot_all, 6) if tot_all > 0 else np.nan,
                "Low_Sample_Flag": n_kpi < min_sample,
                "Median_Total_Delivery_Hours": float(tot_h.median()) if len(tot_h) > 0 else np.nan,
                "Median_Processing_Hours": float(proc.median()) if len(proc) > 0 else np.nan,
                "Median_Transit_Hours": float(tran.median()) if len(tran) > 0 else np.nan,
                "Median_Distance_Km": float(dist.median()) if len(dist) > 0 else np.nan,
                "Mean_Freight_BRL": float(sub.loc[sub["has_items"], "total_freight"].mean()) if sub["has_items"].any() else np.nan,
                "Reviewed_Orders": n_rev,
                "Low_Review_Orders": n_low_rev,
                "Low_Review_Rate": low_rev_rate,
            }
        )
        rows.append(rec)

    out = pd.DataFrame(rows).sort_values(["Total_Orders", "Group"], ascending=[False, True]).reset_index(drop=True)
    return out


def run_geographic_analysis(
    df: pd.DataFrame,
    items_enriched: pd.DataFrame,
    seller_bridge: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Run state, city (state+city per DEC-013), seller-state, route, intra/inter-state, distance, and W10 sensitivity."""
    eda_cfg = load_yaml_config("configs/eda_config.yaml")
    out_dir = resolve_project_path("artifacts/tables/eda")
    out_dir.mkdir(parents=True, exist_ok=True)
    min_city = int(eda_cfg["eda"]["low_sample_rules"]["proposed_city_min_orders"])
    min_route = int(eda_cfg["eda"]["low_sample_rules"]["proposed_route_min_orders"])

    cust_state_df = _summarize_geo_group(df, "customer_state_clean", "POP_DELIVERY_KPI", min_sample=30)
    cust_city_df = _summarize_geo_group(
        df, ["customer_state_clean", "customer_city_clean"], "POP_DELIVERY_KPI", min_sample=min_city
    )

    # Seller state: primary seller state vs seller participation (bridge)
    sell_primary_df = _summarize_geo_group(
        df[df["has_items"]], "primary_seller_state", "POP_DELIVERY_KPI (Primary Seller)", min_sample=30
    )
    sell_primary_df["Analysis_Method"] = "Primary_Seller_State"

    bridge_orders = seller_bridge.merge(
        df[
            [
                "order_id",
                "eligible_for_delivery_kpi",
                "is_late",
                "has_review",
                "review_score",
                "customer_state_clean",
                "is_multi_seller",
            ]
        ],
        on="order_id",
        how="left",
        validate="many_to_one",
    )
    part_rows = []
    for st, sub in bridge_orders.groupby("seller_state_clean", dropna=False):
        n_orders_part = int(sub["order_id"].nunique())
        kpi_sub = sub[sub["eligible_for_delivery_kpi"]]
        n_kpi = int(kpi_sub["order_id"].nunique())
        n_late = int(kpi_sub.loc[kpi_sub["is_late"] == 1, "order_id"].nunique())
        ci_l, ci_h = wilson_ci(n_late, n_kpi)
        part_rows.append(
            {
                "Population": "POP_DELIVERY_KPI (Seller Participation Bridge)",
                "Group": str(st),
                "Analysis_Method": "Participation_Seller_State",
                "Total_Orders": n_orders_part,
                "Numerator": n_late,
                "Denominator": n_kpi,
                "Rate": (n_late / n_kpi) if n_kpi > 0 else np.nan,
                "CI_Low": ci_l,
                "CI_High": ci_h,
                "Sample_Size": n_kpi,
                "Coverage": round(n_kpi / n_orders_part, 6) if n_orders_part > 0 else np.nan,
                "Low_Sample_Flag": n_kpi < 30,
                "Note": "Một đơn đa seller thuộc nhiều bang có thể xuất hiện ở nhiều nhóm tham gia (W12)",
            }
        )
    seller_state_df = pd.concat([sell_primary_df, pd.DataFrame(part_rows)], ignore_index=True)

    # Delivery routes (Primary route + intra/inter-state + mixed multi-seller)
    orders_with_items = df[df["has_items"]].copy()
    orders_with_items["route_state_pair"] = (
        orders_with_items["primary_seller_state"].astype(str)
        + " -> "
        + orders_with_items["customer_state_clean"].astype(str)
    )
    route_df = _summarize_geo_group(
        orders_with_items, "route_state_pair", "POP_DELIVERY_KPI (Primary Route)", min_sample=min_route
    )

    # Intra-state vs Inter-state vs Mixed multi-seller
    seller_states_per_order = (
        bridge_orders.groupby("order_id")
        .agg(
            n_seller_states=("seller_state_clean", "nunique"),
            any_same=("seller_state_clean", lambda s: False),
        )
    )
    bridge_orders["same_state_item"] = bridge_orders["seller_state_clean"] == bridge_orders["customer_state_clean"]
    route_type_map = (
        bridge_orders.groupby("order_id")
        .agg(
            all_same=("same_state_item", "all"),
            any_same=("same_state_item", "any"),
        )
    )
    route_type_map["route_scope"] = np.where(
        route_type_map["all_same"],
        "Nội bang (Intra-state)",
        np.where(~route_type_map["any_same"], "Liên bang (Inter-state)", "Hỗn hợp đa người bán (Mixed)"),
    )
    orders_with_items["route_scope"] = orders_with_items["order_id"].map(route_type_map["route_scope"])
    intra_inter_df = _summarize_geo_group(
        orders_with_items, "route_scope", "POP_DELIVERY_KPI (Intra vs Inter)", min_sample=30
    )
    route_df_combined = pd.concat(
        [route_df.assign(Route_Level="State_Pair"), intra_inter_df.assign(Route_Level="Intra_vs_Inter")],
        ignore_index=True,
    )

    # Distance analysis (Order-level using primary_seller_distance_km) & W10 Sensitivity
    dist_edges = eda_cfg["bins"]["distance_km_edges"]
    dist_labels = eda_cfg["bins"]["distance_km_labels"]
    valid_dist_orders = df[df["primary_seller_distance_km"].notna()].copy()
    valid_dist_orders["distance_bin"] = pd.cut(
        valid_dist_orders["primary_seller_distance_km"],
        bins=dist_edges,
        labels=dist_labels,
        include_lowest=True,
    )
    dist_df = _summarize_geo_group(
        valid_dist_orders, "distance_bin", "POP_VALID_DISTANCE & POP_DELIVERY_KPI", min_sample=30
    )

    # W10: Geolocation sensitivity (Scope A: all valid distance items vs Scope B: excluding high-dispersion ZIPs)
    orders_kpi_cols = df[
        [
            "order_id",
            "eligible_for_delivery_kpi",
            "is_late",
            "eligible_for_transit_kpi",
            "transit_time_hours",
            "has_review",
            "review_score",
        ]
    ]
    items_geo = items_enriched.merge(orders_kpi_cols, on="order_id", how="left", validate="many_to_one")
    scope_a = items_geo[items_geo["has_valid_distance"]].copy()
    scope_b = items_geo[items_geo["has_valid_distance"] & (~items_geo["distance_high_dispersion_flag"])].copy()

    sens_rows = []
    for scope_name, sub in [
        ("Scope A: All items with valid distance", scope_a),
        ("Scope B: Excluding high-dispersion ZIPs (>0.5 deg, W10)", scope_b),
    ]:
        d = sub["seller_customer_distance_km"]
        sub_kpi = sub[sub["eligible_for_delivery_kpi"] & sub["transit_time_hours"].notna()]
        rho_freight, p_freight = stats.spearmanr(sub["seller_customer_distance_km"], sub["freight_value"], nan_policy="omit")
        rho_transit, p_transit = stats.spearmanr(sub_kpi["seller_customer_distance_km"], sub_kpi["transit_time_hours"], nan_policy="omit")
        sub_del = sub[sub["eligible_for_delivery_kpi"]]
        late_d = sub_del[sub_del["is_late"] == 1]["seller_customer_distance_km"].median()
        ontime_d = sub_del[sub_del["is_late"] == 0]["seller_customer_distance_km"].median()
        sens_rows.append(
            {
                "Scope": scope_name,
                "Item_Count": int(len(sub)),
                "Mean_Distance_Km": round(float(d.mean()), 4),
                "Median_Distance_Km": round(float(d.median()), 4),
                "P90_Distance_Km": round(float(d.quantile(0.90)), 4),
                "P95_Distance_Km": round(float(d.quantile(0.95)), 4),
                "Spearman_Distance_vs_Freight": round(float(rho_freight), 6),
                "P_Freight": float(p_freight),
                "Spearman_Distance_vs_Transit_Hours": round(float(rho_transit), 6),
                "P_Transit": float(p_transit),
                "Median_Distance_Late_Items_Km": round(float(late_d), 4),
                "Median_Distance_OnTime_Items_Km": round(float(ontime_d), 4),
            }
        )
    geo_sens_df = pd.DataFrame(sens_rows)

    cust_state_df.to_csv(out_dir / "customer_state_analysis.csv", index=False, encoding="utf-8")
    cust_city_df.to_csv(out_dir / "customer_city_analysis.csv", index=False, encoding="utf-8")
    seller_state_df.to_csv(out_dir / "seller_state_analysis.csv", index=False, encoding="utf-8")
    route_df_combined.to_csv(out_dir / "delivery_route_analysis.csv", index=False, encoding="utf-8")
    dist_df.to_csv(out_dir / "distance_analysis.csv", index=False, encoding="utf-8")
    geo_sens_df.to_csv(out_dir / "geolocation_sensitivity.csv", index=False, encoding="utf-8")

    return {
        "customer_state": cust_state_df,
        "customer_city": cust_city_df,
        "seller_state": seller_state_df,
        "delivery_route": route_df_combined,
        "distance": dist_df,
        "geolocation_sensitivity": geo_sens_df,
    }
