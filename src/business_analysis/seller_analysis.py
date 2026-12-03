"""Seller performance, volume segmentation, W11 sample quality sensitivity, and multi-seller analysis."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.business_analysis.kpi import wilson_ci
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def run_seller_analysis(
    df: pd.DataFrame,
    seller_bridge: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Analyze seller performance via bridge table, volume segments, W11 thresholds (30/50/100), and multi-seller orders."""
    eda_cfg = load_yaml_config("configs/eda_config.yaml")
    out_dir = resolve_project_path("artifacts/tables/eda")
    out_dir.mkdir(parents=True, exist_ok=True)
    min_sell = int(eda_cfg["eda"]["low_sample_rules"]["proposed_seller_min_eligible_orders"])

    order_meta = df[
        [
            "order_id",
            "purchase_year_month",
            "is_delivered",
            "eligible_for_delivery_kpi",
            "is_late",
            "processing_time_hours",
            "eligible_for_processing_kpi",
            "total_delivery_time_hours",
            "has_review",
            "review_score",
            "is_multi_seller",
        ]
    ]
    b = seller_bridge.merge(order_meta, on="order_id", how="left", validate="many_to_one")

    rows = []
    for seller_id, sub in b.groupby("seller_id"):
        n_part = int(sub["order_id"].nunique())
        n_items = int(sub["item_count_for_seller"].sum())
        n_deliv = int(sub.loc[sub["is_delivered"], "order_id"].nunique())
        kpi_sub = sub[sub["eligible_for_delivery_kpi"]]
        n_kpi = int(len(kpi_sub))
        n_late = int((kpi_sub["is_late"] == 1).sum())
        late_rate = (n_late / n_kpi) if n_kpi > 0 else np.nan
        ci_l, ci_h = wilson_ci(n_late, n_kpi)

        proc = sub[sub["eligible_for_processing_kpi"]]["processing_time_hours"].dropna()
        tot_h = kpi_sub["total_delivery_time_hours"].dropna()
        dist = sub["seller_customer_distance_km"].dropna()

        rev_sub = sub[sub["has_review"]]
        n_rev = int(len(rev_sub))
        n_low = int((rev_sub["review_score"] <= 2).sum())

        rows.append(
            {
                "seller_id": seller_id,
                "seller_state": str(sub["seller_state_clean"].iloc[0]),
                "seller_city": str(sub["seller_city_clean"].iloc[0]),
                "Population": "POP_DELIVERY_KPI (Seller Participation Bridge)",
                "Participating_Orders": n_part,
                "Total_Items": n_items,
                "Delivered_Orders": n_deliv,
                "Numerator": n_late,
                "Denominator": n_kpi,
                "Rate": late_rate,
                "CI_Low": ci_l,
                "CI_High": ci_h,
                "Sample_Size": n_kpi,
                "Coverage": round(n_kpi / n_part, 6) if n_part > 0 else np.nan,
                "Low_Sample_Flag": n_kpi < min_sell,
                "Active_Months": int(sub["purchase_year_month"].nunique()),
                "Median_Processing_Hours": float(proc.median()) if len(proc) > 0 else np.nan,
                "Median_Total_Delivery_Hours": float(tot_h.median()) if len(tot_h) > 0 else np.nan,
                "Median_Distance_Km": float(dist.median()) if len(dist) > 0 else np.nan,
                "Mean_Freight_Per_Order_BRL": round(float(sub["freight_sum_for_seller"].mean()), 2),
                "Total_Price_BRL": round(float(sub["price_sum_for_seller"].sum()), 2),
                "Reviewed_Orders": n_rev,
                "Low_Review_Orders": n_low,
                "Low_Review_Rate": (n_low / n_rev) if n_rev > 0 else np.nan,
            }
        )

    perf_df = pd.DataFrame(rows).sort_values(["Denominator", "Numerator"], ascending=[False, False]).reset_index(drop=True)
    perf_df["Priority_Quadrant"] = np.where(
        perf_df["Low_Sample_Flag"],
        "Thiếu bằng chứng (n < 30)",
        np.where(
            (perf_df["Denominator"] >= 100) & (perf_df["Rate"] >= 0.08),
            "Quy mô lớn & Tỷ lệ trễ cao",
            np.where(
                perf_df["Denominator"] >= 100,
                "Quy mô lớn & Tỷ lệ trễ trung bình/thấp",
                np.where(perf_df["Rate"] >= 0.08, "Quy mô vừa & Tỷ lệ trễ cao", "Quy mô vừa & Tỷ lệ trễ thấp"),
            ),
        ),
    )
    perf_df.to_csv(out_dir / "seller_performance.csv", index=False, encoding="utf-8")

    # Seller volume segments
    vol_edges = eda_cfg["bins"]["seller_volume_edges"]
    vol_labels = eda_cfg["bins"]["seller_volume_labels"]
    perf_df["volume_segment"] = pd.cut(
        perf_df["Denominator"], bins=vol_edges, labels=vol_labels, include_lowest=True
    )
    seg_rows = []
    for seg, grp in perf_df.groupby("volume_segment", observed=False):
        n_sellers = int(len(grp))
        sum_kpi = int(grp["Denominator"].sum())
        sum_late = int(grp["Numerator"].sum())
        ci_l, ci_h = wilson_ci(sum_late, sum_kpi)
        seg_rows.append(
            {
                "Volume_Segment": str(seg),
                "Seller_Count": n_sellers,
                "Seller_Share": round(n_sellers / len(perf_df), 6),
                "Numerator": sum_late,
                "Denominator": sum_kpi,
                "Pooled_Late_Rate": (sum_late / sum_kpi) if sum_kpi > 0 else np.nan,
                "CI_Low": ci_l,
                "CI_High": ci_h,
                "Median_Seller_Late_Rate": float(grp["Rate"].dropna().median()) if grp["Rate"].notna().any() else np.nan,
            }
        )
    seg_df = pd.DataFrame(seg_rows)
    seg_df.to_csv(out_dir / "seller_volume_segments.csv", index=False, encoding="utf-8")

    # W11: Threshold sensitivity for seller ranking (n >= 30, 50, 100)
    qual_rows = []
    tot_kpi_part = int(perf_df["Denominator"].sum())
    tot_late_part = int(perf_df["Numerator"].sum())
    for thr in [1, 10] + eda_cfg["eda"]["low_sample_rules"]["seller_sensitivity_thresholds"]:
        sub = perf_df[perf_df["Denominator"] >= thr]
        s_cnt = int(len(sub))
        k_sum = int(sub["Denominator"].sum())
        l_sum = int(sub["Numerator"].sum())
        top_seller = sub.sort_values(["Rate", "Denominator"], ascending=[False, False]).iloc[0] if s_cnt > 0 else None
        qual_rows.append(
            {
                "Min_Eligible_Orders_Threshold": thr,
                "Qualified_Sellers": s_cnt,
                "Seller_Coverage": round(s_cnt / len(perf_df), 6),
                "Order_Participation_Coverage": round(k_sum / tot_kpi_part, 6) if tot_kpi_part > 0 else np.nan,
                "Late_Participation_Coverage": round(l_sum / tot_late_part, 6) if tot_late_part > 0 else np.nan,
                "Max_Late_Rate_Among_Qualified": float(top_seller["Rate"]) if top_seller is not None else np.nan,
                "Top_Seller_Sample_Size": int(top_seller["Denominator"]) if top_seller is not None else 0,
            }
        )
    qual_df = pd.DataFrame(qual_rows)
    qual_df.to_csv(out_dir / "seller_sample_quality.csv", index=False, encoding="utf-8")

    # Multi-seller vs single-seller comparison (Order-level)
    ord_items = df[df["has_items"]].copy()
    ord_items["seller_mode"] = np.where(ord_items["is_multi_seller"], "Đơn nhiều người bán (>1)", "Đơn một người bán (1)")
    multi_rows = []
    for mode, sub in ord_items.groupby("seller_mode"):
        n_all = int(len(sub))
        kpi_sub = sub[sub["eligible_for_delivery_kpi"]]
        n_kpi = int(len(kpi_sub))
        n_late = int((kpi_sub["is_late"] == 1).sum())
        ci_l, ci_h = wilson_ci(n_late, n_kpi)
        rev_sub = sub[sub["has_review"]]
        n_rev = int(len(rev_sub))
        n_low = int((rev_sub["review_score"] <= 2).sum())
        multi_rows.append(
            {
                "Population": "POP_DELIVERY_KPI (Order-level)",
                "Group": mode,
                "Total_Orders": n_all,
                "Numerator": n_late,
                "Denominator": n_kpi,
                "Rate": (n_late / n_kpi) if n_kpi > 0 else np.nan,
                "CI_Low": ci_l,
                "CI_High": ci_h,
                "Sample_Size": n_kpi,
                "Coverage": round(n_kpi / n_all, 6),
                "Low_Sample_Flag": n_kpi < 30,
                "Mean_Items": round(float(sub["n_items"].mean()), 3),
                "Mean_Price_BRL": round(float(sub["total_price"].mean()), 2),
                "Low_Review_Rate": (n_low / n_rev) if n_rev > 0 else np.nan,
            }
        )
    multi_df = pd.DataFrame(multi_rows)
    multi_df.to_csv(out_dir / "multi_seller_analysis.csv", index=False, encoding="utf-8")

    return {
        "seller_performance": perf_df,
        "seller_volume_segments": seg_df,
        "seller_sample_quality": qual_df,
        "multi_seller_analysis": multi_df,
    }
