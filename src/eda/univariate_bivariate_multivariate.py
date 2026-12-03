"""Univariate, bivariate, multivariate, and stratified EDA tables (TASK 03.5 & TASK 03.6)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.business_analysis.customer_experience import assign_delay_severity_group
from src.business_analysis.kpi import wilson_ci
from src.eda.descriptive_statistics import select_continuous_eda_columns
from src.utils.paths import resolve_project_path


def _quantile_row(group_dim: str, group_val: str, s: pd.Series) -> dict[str, Any]:
    s = s.dropna().astype(float)
    return {
        "Dimension": group_dim,
        "Group": group_val,
        "Count": int(len(s)),
        "Mean": float(s.mean()) if len(s) > 0 else np.nan,
        "Std": float(s.std(ddof=1)) if len(s) > 1 else np.nan,
        "P10": float(s.quantile(0.10)) if len(s) > 0 else np.nan,
        "Q1_P25": float(s.quantile(0.25)) if len(s) > 0 else np.nan,
        "Median_P50": float(s.median()) if len(s) > 0 else np.nan,
        "Q3_P75": float(s.quantile(0.75)) if len(s) > 0 else np.nan,
        "P90": float(s.quantile(0.90)) if len(s) > 0 else np.nan,
        "P95": float(s.quantile(0.95)) if len(s) > 0 else np.nan,
        "Max": float(s.max()) if len(s) > 0 else np.nan,
    }


def enrich_eda_working_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Create helper categorical columns in memory without mutating interim files on disk."""
    work = df.copy()
    work["delay_severity_group"] = assign_delay_severity_group(work["delivery_delay_days"])

    dist = work["primary_seller_distance_km"]
    work["distance_group"] = pd.Series("Không rõ khoảng cách", index=work.index, dtype="string")
    valid_d = dist.notna()
    work.loc[valid_d & (dist < 50), "distance_group"] = "< 50 km (Gần)"
    work.loc[valid_d & (dist >= 50) & (dist < 200), "distance_group"] = "50–200 km"
    work.loc[valid_d & (dist >= 200) & (dist < 500), "distance_group"] = "200–500 km"
    work.loc[valid_d & (dist >= 500) & (dist < 1000), "distance_group"] = "500–1,000 km"
    work.loc[valid_d & (dist >= 1000), "distance_group"] = "> 1,000 km (Rất xa)"

    n_it = work["n_items"].fillna(0)
    work["order_size_group"] = np.where(
        n_it <= 1, "1 sản phẩm", np.where(n_it <= 3, "2–3 sản phẩm", ">= 4 sản phẩm")
    )

    pr = work["total_price"]
    work["order_value_group"] = pd.Series("Không có item", index=work.index, dtype="string")
    vp = pr.notna()
    work.loc[vp & (pr <= 50), "order_value_group"] = "<= 50 BRL"
    work.loc[vp & (pr > 50) & (pr <= 150), "order_value_group"] = "50–150 BRL"
    work.loc[vp & (pr > 150) & (pr <= 500), "order_value_group"] = "150–500 BRL"
    work.loc[vp & (pr > 500), "order_value_group"] = "> 500 BRL"

    return work


def run_univariate_bivariate_multivariate(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Generate delivery, processing, transit, correlation, and stratified EDA tables."""
    out_dir = resolve_project_path("artifacts/tables/eda")
    out_dir.mkdir(parents=True, exist_ok=True)
    work = enrich_eda_working_columns(df)

    # 1. Delivery status summary
    status_rows = []
    for st, sub in work.groupby("order_status"):
        rev = sub[sub["has_review"]]
        n_rev = int(len(rev))
        n_low = int((rev["review_score"] <= 2).sum()) if n_rev > 0 else 0
        status_rows.append({
            "order_status": st,
            "Order_Count": int(len(sub)),
            "Share_of_Orders": len(sub) / len(work),
            "Eligible_Delivery_KPI_Count": int(sub["eligible_for_delivery_kpi"].sum()),
            "Reviewed_Count": n_rev,
            "Review_Coverage_Rate": n_rev / len(sub),
            "Low_Review_Count": n_low,
            "Low_Review_Rate": (n_low / n_rev) if n_rev > 0 else np.nan,
            "Median_Price_BRL": float(sub.loc[sub["has_items"], "total_price"].median()) if sub["has_items"].any() else np.nan,
        })
    status_df = pd.DataFrame(status_rows).sort_values("Order_Count", ascending=False)
    status_df.to_csv(out_dir / "delivery_status_summary.csv", index=False, encoding="utf-8")

    # 2. Delivery delay distribution (calendar days buckets + timestamp edge case check)
    kpi_df = work[work["eligible_for_delivery_kpi"]].copy()
    dd = kpi_df["delivery_delay_days"]
    delay_bins = [
        ("<= -15 ngày (Rất sớm)", dd <= -15),
        ("-14 đến -8 ngày", (dd >= -14) & (dd <= -8)),
        ("-7 đến -1 ngày (Sớm)", (dd >= -7) & (dd <= -1)),
        ("0 ngày (Đúng ngày hẹn)", dd == 0),
        ("1 đến 3 ngày (Trễ nhẹ)", (dd >= 1) & (dd <= 3)),
        ("4 đến 7 ngày (Trễ vừa)", (dd >= 4) & (dd <= 7)),
        ("8 đến 14 ngày (Trễ nặng)", (dd >= 8) & (dd <= 14)),
        ("15 đến 30 ngày", (dd >= 15) & (dd <= 30)),
        ("> 30 ngày (Cực trễ)", dd > 30),
    ]
    delay_rows = []
    for label, mask in delay_bins:
        sub = kpi_df[mask]
        rev = sub[sub["has_review"]]
        n_rev = int(len(rev))
        n_low = int((rev["review_score"] <= 2).sum()) if n_rev > 0 else 0
        ci = wilson_ci(n_low, n_rev)
        delay_rows.append({
            "Delay_Bucket": label,
            "Order_Count": int(len(sub)),
            "Share_of_KPI_Orders": len(sub) / len(kpi_df),
            "Reviewed_Orders": n_rev,
            "Low_Review_Count": n_low,
            "Low_Review_Rate": (n_low / n_rev) if n_rev > 0 else np.nan,
            "Low_Review_CI_Low": ci[0],
            "Low_Review_CI_High": ci[1],
            "Mean_Review_Score": float(rev["review_score"].mean()) if n_rev > 0 else np.nan,
        })
    delay_dist_df = pd.DataFrame(delay_rows)
    delay_dist_df.to_csv(out_dir / "delivery_delay_distribution.csv", index=False, encoding="utf-8")

    # 3. Processing time summary
    proc_df = work[work["eligible_for_processing_kpi"]].copy()
    proc_rows = [
        _quantile_row("Overall", "POP_PROCESSING_KPI", proc_df["processing_time_hours"]),
        _quantile_row("By_Late_Flag (KPI)", "Giao trễ (is_late=1)", proc_df.loc[proc_df["eligible_for_delivery_kpi"] & (proc_df["is_late"] == 1), "processing_time_hours"]),
        _quantile_row("By_Late_Flag (KPI)", "Không trễ (is_late=0)", proc_df.loc[proc_df["eligible_for_delivery_kpi"] & (proc_df["is_late"] == 0), "processing_time_hours"]),
    ]
    for st in proc_df["primary_seller_state"].value_counts().head(8).index:
        proc_rows.append(_quantile_row("Top_Seller_State", str(st), proc_df.loc[proc_df["primary_seller_state"] == st, "processing_time_hours"]))
    proc_sum_df = pd.DataFrame(proc_rows)
    proc_sum_df.to_csv(out_dir / "processing_time_summary.csv", index=False, encoding="utf-8")

    # 4. Transit & Total delivery time summary
    tr_df = work[work["eligible_for_transit_kpi"]].copy()
    tr_df["is_interstate"] = np.where(
        tr_df["customer_state_clean"] == tr_df["primary_seller_state"],
        "Nội bang (Intra-state)",
        "Liên bang (Inter-state)",
    )
    tr_rows = [
        _quantile_row("Transit_Hours_Overall", "POP_TRANSIT_KPI", tr_df["transit_time_hours"]),
        _quantile_row("Transit_Hours_By_Late", "Giao trễ (is_late=1)", tr_df.loc[tr_df["eligible_for_delivery_kpi"] & (tr_df["is_late"] == 1), "transit_time_hours"]),
        _quantile_row("Transit_Hours_By_Late", "Không trễ (is_late=0)", tr_df.loc[tr_df["eligible_for_delivery_kpi"] & (tr_df["is_late"] == 0), "transit_time_hours"]),
        _quantile_row("Total_Delivery_Hours_Overall", "POP_DELIVERY_KPI", kpi_df["total_delivery_time_hours"]),
        _quantile_row("Total_Delivery_Hours_By_Late", "Giao trễ (is_late=1)", kpi_df.loc[kpi_df["is_late"] == 1, "total_delivery_time_hours"]),
        _quantile_row("Total_Delivery_Hours_By_Late", "Không trễ (is_late=0)", kpi_df.loc[kpi_df["is_late"] == 0, "total_delivery_time_hours"]),
    ]
    for rt, sub in tr_df.groupby("is_interstate"):
        tr_rows.append(_quantile_row("Transit_Hours_By_Route", str(rt), sub["transit_time_hours"]))
    tr_sum_df = pd.DataFrame(tr_rows)
    tr_sum_df.to_csv(out_dir / "transit_time_summary.csv", index=False, encoding="utf-8")

    # 5. Delivery severity analysis
    sev_rows = []
    for grp, sub in kpi_df.groupby("delay_severity_group"):
        rev = sub[sub["has_review"]]
        n_rev = int(len(rev))
        n_low = int((rev["review_score"] <= 2).sum()) if n_rev > 0 else 0
        ci = wilson_ci(n_low, n_rev)
        sev_rows.append({
            "delay_severity_group": grp,
            "Order_Count": int(len(sub)),
            "Share_of_KPI_Orders": len(sub) / len(kpi_df),
            "Reviewed_Orders": n_rev,
            "Low_Review_Count": n_low,
            "Low_Review_Rate": (n_low / n_rev) if n_rev > 0 else np.nan,
            "Low_Review_CI_Low": ci[0],
            "Low_Review_CI_High": ci[1],
            "Mean_Review_Score": float(rev["review_score"].mean()) if n_rev > 0 else np.nan,
            "Median_Distance_km": float(sub["primary_seller_distance_km"].median()),
            "Median_Transit_Hours": float(sub["transit_time_hours"].median()),
            "Median_Processing_Hours": float(sub["processing_time_hours"].median()),
        })
    sev_df = pd.DataFrame(sev_rows)
    sev_df.to_csv(out_dir / "delivery_severity_analysis.csv", index=False, encoding="utf-8")

    # 6. Correlation matrix (Pearson & Spearman strictly on valid continuous columns — NO IDs!)
    corr_cols = [
        c for c in select_continuous_eda_columns(work)
        if c in {
            "delivery_delay_days",
            "processing_time_hours",
            "transit_time_hours",
            "total_delivery_time_hours",
            "estimated_delivery_window_days",
            "primary_seller_distance_km",
            "total_price",
            "total_freight",
            "total_product_weight_g",
            "total_product_volume_cm3",
            "n_items",
            "total_payment_value",
            "max_payment_installments",
            "review_score",
        }
    ]
    corr_df_base = work[corr_cols].astype(float)
    pearson_m = corr_df_base.corr(method="pearson")
    spearman_m = corr_df_base.corr(method="spearman")

    corr_rows = []
    for i, c1 in enumerate(corr_cols):
        for j, c2 in enumerate(corr_cols):
            if j <= i:
                continue
            valid_pair = corr_df_base[[c1, c2]].dropna()
            corr_rows.append({
                "Variable_1": c1,
                "Variable_2": c2,
                "Pairwise_n": int(len(valid_pair)),
                "Pearson_r": float(pearson_m.loc[c1, c2]),
                "Spearman_rho": float(spearman_m.loc[c1, c2]),
                "Abs_Spearman": abs(float(spearman_m.loc[c1, c2])),
            })
    corr_out = pd.DataFrame(corr_rows).sort_values("Abs_Spearman", ascending=False)
    corr_out.to_csv(out_dir / "correlation_matrix.csv", index=False, encoding="utf-8")

    # 7. Stratified analysis (checking confounding & Simpson's Paradox)
    strat_df_base = work[work["eligible_for_delivery_kpi"] & work["has_review"]].copy()
    strat_df_base["region_tier"] = np.where(
        strat_df_base["customer_state_clean"] == "SP",
        "SP (Hub)",
        np.where(strat_df_base["customer_state_clean"].isin(["RJ", "MG"]), "RJ/MG (Southeast Neighbors)", "Other States"),
    )
    strat_df_base["period_phase"] = np.select(
        [
            strat_df_base["purchase_year_month"].between("2017-01", "2017-06"),
            strat_df_base["purchase_year_month"].between("2017-07", "2017-12"),
            strat_df_base["purchase_year_month"].between("2018-01", "2018-03"),
            strat_df_base["purchase_year_month"].between("2018-04", "2018-08"),
        ],
        ["2017-H1", "2017-H2 (incl BF)", "2018-Q1 (Surge)", "2018-Apr..Aug"],
        default="Boundary",
    )
    top5_cats = strat_df_base["primary_category_english"].value_counts().head(5).index.tolist()
    strat_df_base["category_tier"] = np.where(
        strat_df_base["primary_category_english"].isin(top5_cats),
        strat_df_base["primary_category_english"],
        "Other Categories",
    )

    strat_rows = []
    for dim in ["region_tier", "distance_group", "order_size_group", "order_value_group", "period_phase", "category_tier"]:
        for val, sub in strat_df_base.groupby(dim):
            late_s = sub[sub["is_late"] == 1]
            ok_s = sub[sub["is_late"] == 0]
            r_late = float((late_s["review_score"] <= 2).mean()) if len(late_s) > 0 else np.nan
            r_ok = float((ok_s["review_score"] <= 2).mean()) if len(ok_s) > 0 else np.nan
            diff_pp = (r_late - r_ok) * 100.0 if (pd.notna(r_late) and pd.notna(r_ok)) else np.nan
            strat_rows.append({
                "Stratify_Dimension": dim,
                "Stratum": str(val),
                "Total_KPI_Reviewed_Orders": int(len(sub)),
                "Late_Orders": int(len(late_s)),
                "Not_Late_Orders": int(len(ok_s)),
                "Late_Rate": len(late_s) / len(sub) if len(sub) > 0 else np.nan,
                "Low_Review_Rate_Late": r_late,
                "Low_Review_Rate_Not_Late": r_ok,
                "Risk_Diff_pp": diff_pp,
                "Risk_Ratio": (r_late / r_ok) if (pd.notna(r_late) and pd.notna(r_ok) and r_ok > 0) else np.nan,
                "Direction_Consistent_With_Overall": bool(pd.notna(diff_pp) and diff_pp > 0),
                "Low_Sample_Warning": int(len(late_s)) < 30 or int(len(ok_s)) < 30,
            })
    strat_df = pd.DataFrame(strat_rows)
    strat_df.to_csv(out_dir / "stratified_analysis.csv", index=False, encoding="utf-8")

    return {
        "delivery_status_summary": status_df,
        "delivery_delay_distribution": delay_dist_df,
        "processing_time_summary": proc_sum_df,
        "transit_time_summary": tr_sum_df,
        "delivery_severity_analysis": sev_df,
        "correlation_matrix": corr_out,
        "stratified_analysis": strat_df,
    }
