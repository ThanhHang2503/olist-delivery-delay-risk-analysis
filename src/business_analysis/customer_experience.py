"""Customer experience, delivery delay severity vs low review, and segment analysis (TASK 03.12)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.business_analysis.kpi import wilson_ci
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def assign_delay_severity_group(delay_days: pd.Series) -> pd.Series:
    """Map calendar delivery_delay_days into interpretable delay severity groups."""
    out = pd.Series("Không xác định", index=delay_days.index, dtype="string")
    valid = delay_days.notna()
    d = delay_days[valid].astype(int)
    labels = pd.Series("Đúng ngày (0 ngày)", index=d.index, dtype="string")
    labels.loc[d <= -8] = "Sớm (> 7 ngày)"
    labels.loc[(d >= -7) & (d <= -1)] = "Sớm (1–7 ngày)"
    labels.loc[(d >= 1) & (d <= 3)] = "Trễ nhẹ (1–3 ngày)"
    labels.loc[(d >= 4) & (d <= 7)] = "Trễ vừa (4–7 ngày)"
    labels.loc[(d >= 8) & (d <= 14)] = "Trễ nặng (8–14 ngày)"
    labels.loc[d >= 15] = "Trễ nghiêm trọng (> 14 ngày)"
    out.loc[valid] = labels
    return out


def run_customer_experience_analysis(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Analyze review distribution, delay vs low review, severity curve, and customer segments."""
    eda_cfg = load_yaml_config("configs/eda_config.yaml")
    out_dir = resolve_project_path("artifacts/tables/eda")
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Review distribution overall and by order_status
    rev_rows = []
    reviewed = df[df["has_review"]]
    for sc in [1, 2, 3, 4, 5]:
        cnt = int((reviewed["review_score"] == sc).sum())
        rev_rows.append(
            {
                "Scope": "All Reviewed Orders (POP_HAS_REVIEW)",
                "review_score": sc,
                "Order_Count": cnt,
                "Rate": round(cnt / len(reviewed), 6),
                "Target_Proxy_Group": "Positive (<=2)" if sc <= 2 else "Negative (>2)",
            }
        )
    for st, sub in df.groupby("order_status"):
        n_all = int(len(sub))
        sub_r = sub[sub["has_review"]]
        n_r = int(len(sub_r))
        n_low = int((sub_r["review_score"] <= 2).sum())
        rev_rows.append(
            {
                "Scope": f"Order Status: {st}",
                "review_score": "ALL_1_TO_5",
                "Order_Count": n_r,
                "Rate": (n_low / n_r) if n_r > 0 else np.nan,
                "Target_Proxy_Group": f"Low review rate among reviewed ({n_low}/{n_r}); Missing review={n_all - n_r}",
            }
        )
    rev_dist_df = pd.DataFrame(rev_rows)
    rev_dist_df.to_csv(out_dir / "review_distribution.csv", index=False, encoding="utf-8")

    # 2. Delay status (Early vs On-time vs Late) vs review_score
    kpi_df = df[df["eligible_for_delivery_kpi"]].copy()
    kpi_df["delivery_timing_group"] = np.where(
        kpi_df["delivery_delay_days"] > 0,
        "Giao trễ (Late)",
        np.where(kpi_df["delivery_delay_days"] == 0, "Giao đúng ngày (On-time)", "Giao sớm (Early)"),
    )
    kpi_df["is_late_group"] = np.where(kpi_df["is_late"] == 1, "Giao trễ (is_late=1)", "Không trễ (is_late=0)")

    dvr_rows = []
    for dim_name, col in [("Three_Way_Timing", "delivery_timing_group"), ("Binary_Late_Flag", "is_late_group")]:
        for grp, sub in kpi_df.groupby(col):
            dvr_rows.append(_review_summary_row(dim_name, grp, sub))
    dvr_df = pd.DataFrame(dvr_rows)
    dvr_df.to_csv(out_dir / "delay_vs_review.csv", index=False, encoding="utf-8")

    # 3. Delay severity bins vs low review
    kpi_df["delay_severity_group"] = assign_delay_severity_group(kpi_df["delivery_delay_days"])
    ordered_labels = [b["label"] for b in eda_cfg["bins"]["delay_severity_days"]]
    sev_rows = []
    for lbl in ordered_labels:
        sub = kpi_df[kpi_df["delay_severity_group"] == lbl]
        if not sub.empty:
            sev_rows.append(_review_summary_row("Delay_Severity_Bins", lbl, sub))
    sev_df = pd.DataFrame(sev_rows)
    sev_df.to_csv(out_dir / "delay_severity_vs_low_review.csv", index=False, encoding="utf-8")

    # 4. Customer experience segments (repeat customer_unique_id, order value, payment type, on-time yet low review)
    cust_freq = df["customer_unique_id"].value_counts()
    work = df.copy()
    work["customer_repeat_group"] = np.where(
        work["customer_unique_id"].map(cust_freq) > 1,
        "Khách mua >=2 đơn (trong dataset)",
        "Khách mua 1 đơn (trong dataset)",
    )
    val_edges = eda_cfg["bins"]["order_value_brl_edges"]
    val_labels = eda_cfg["bins"]["order_value_brl_labels"]
    work["order_value_group"] = pd.cut(
        work["total_price"], bins=val_edges, labels=val_labels, include_lowest=True
    ).astype("string").fillna("Không có item")

    # W22: Explicitly separate Single-seller, Multi-seller, and No-item/Unknown-seller
    has_it = work["has_items"].fillna(False)
    n_sel = work["n_distinct_sellers"].fillna(0)
    work["seller_structure_group"] = np.where(
        (~has_it) | (n_sel == 0),
        "No-item/Unknown-seller",
        np.where(n_sel >= 2, "Multi-seller (>=2)", "Single-seller (1)"),
    )

    seg_rows = []
    for dim_name, col in [
        ("Repeat_Customer_Observed", "customer_repeat_group"),
        ("Order_Value_Tier", "order_value_group"),
        ("Primary_Payment_Type", "primary_payment_type"),
        ("Seller_Structure_Group", "seller_structure_group"),
    ]:
        for grp, sub in work.groupby(col, dropna=False):
            seg_rows.append(_review_summary_row(dim_name, str(grp), sub))

    # Special analysis: On-time/Early (is_late==0) yet low review (review_score <= 2) vs On-time high review
    ontime_rev = work[work["eligible_for_delivery_kpi"] & (work["is_late"] == 0) & work["has_review"]].copy()
    ontime_rev["ontime_review_profile"] = np.where(
        ontime_rev["review_score"] <= 2,
        "Không trễ nhưng đánh giá thấp (<=2)",
        "Không trễ & đánh giá >2",
    )
    for grp, sub in ontime_rev.groupby("ontime_review_profile"):
        r = _review_summary_row("OnTime_Low_Review_Profile", grp, sub)
        r["Extra_Multi_Seller_Rate"] = round(float(sub["is_multi_seller"].mean()), 6)
        r["Extra_Multi_Item_Rate"] = round(float((sub["n_items"] > 1).mean()), 6)
        r["Extra_Mean_Price_BRL"] = round(float(sub["total_price"].mean()), 2)
        r["Extra_Mean_Freight_BRL"] = round(float(sub["total_freight"].mean()), 2)
        seg_rows.append(r)

    seg_df = pd.DataFrame(seg_rows)
    seg_df.to_csv(out_dir / "customer_experience_segments.csv", index=False, encoding="utf-8")

    return {
        "review_distribution": rev_dist_df,
        "delay_vs_review": dvr_df,
        "delay_severity_vs_low_review": sev_df,
        "customer_experience_segments": seg_df,
    }


def _review_summary_row(dimension: str, group: str, sub: pd.DataFrame) -> dict[str, object]:
    n_tot = int(len(sub))
    rev = sub[sub["has_review"]]
    n_rev = int(len(rev))
    n_low = int((rev["review_score"] <= 2).sum())
    low_rate = (n_low / n_rev) if n_rev > 0 else np.nan
    ci_l, ci_h = wilson_ci(n_low, n_rev)
    scores = rev["review_score"]
    return {
        "Dimension": dimension,
        "Population": "POP_DELIVERY_REVIEW / POP_HAS_REVIEW",
        "Group": group,
        "Total_Orders": n_tot,
        "Reviewed_Orders": n_rev,
        "Review_Coverage": round(n_rev / n_tot, 6) if n_tot > 0 else np.nan,
        "Numerator": n_low,
        "Denominator": n_rev,
        "Rate": low_rate,
        "CI_Low": ci_l,
        "CI_High": ci_h,
        "Sample_Size": n_rev,
        "Coverage": round(n_rev / n_tot, 6) if n_tot > 0 else np.nan,
        "Low_Sample_Flag": n_rev < 30,
        "Mean_Review_Score": round(float(scores.mean()), 4) if n_rev > 0 else np.nan,
        "Median_Review_Score": float(scores.median()) if n_rev > 0 else np.nan,
        "Score_1_Pct": round(float((scores == 1).mean() * 100.0), 2) if n_rev > 0 else np.nan,
        "Score_2_Pct": round(float((scores == 2).mean() * 100.0), 2) if n_rev > 0 else np.nan,
        "Score_3_Pct": round(float((scores == 3).mean() * 100.0), 2) if n_rev > 0 else np.nan,
        "Score_4_Pct": round(float((scores == 4).mean() * 100.0), 2) if n_rev > 0 else np.nan,
        "Score_5_Pct": round(float((scores == 5).mean() * 100.0), 2) if n_rev > 0 else np.nan,
    }
