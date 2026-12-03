"""Feature quality validation, cold-start analysis, and Feature Set A vs B comparison (TASK 04.14)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.utils.paths import resolve_project_path


def validate_features_and_coverage(
    eligible_orders: pd.DataFrame,
    feat_a: pd.DataFrame,
    feat_b: pd.DataFrame,
    seller_hist: pd.DataFrame,
    route_hist: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Audit numeric/categorical quality, historical coverage, cold-start patterns, and Set A vs B alignment."""
    tbl_dir = resolve_project_path("artifacts/tables/feature_engineering")
    tbl_dir.mkdir(parents=True, exist_ok=True)

    # 1. Base & Full Feature Profile, Missingness, Cardinality, Quality Checks
    prof_rows = []
    miss_rows = []
    card_rows = []
    qual_rows = []

    b_only_cols = [c for c in feat_b.columns if c not in feat_a.columns]
    for col in feat_b.columns:
        if col == "order_id":
            continue
        fset = "Feature_Set_A_and_B" if col in feat_a.columns else "Feature_Set_B_Historical"
        s = feat_b[col]
        n_tot = len(s)
        n_miss = int(s.isna().sum())
        miss_rate = n_miss / n_tot

        miss_rows.append({"Feature_Name": col, "Feature_Set": fset, "Missing_Count": n_miss, "Missing_Rate": miss_rate, "Non_Null_Count": n_tot - n_miss})

        if pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s):
            sv = s.dropna().astype(float)
            n_inf = int(np.isinf(sv).sum())
            n_neg = int((sv < 0).sum())
            n_zero = int((sv == 0).sum())
            n_uniq = int(sv.nunique())
            is_const = n_uniq <= 1
            top_share = float(sv.value_counts(normalize=True).iloc[0]) if len(sv) > 0 else 1.0
            near_const = top_share >= 0.995

            prof_rows.append({
                "Feature_Name": col, "Feature_Set": fset, "Dtype": str(s.dtype),
                "Non_Null_Count": int(len(sv)), "Missing_Rate": miss_rate,
                "Mean": float(sv.mean()) if len(sv) > 0 else np.nan,
                "Std": float(sv.std(ddof=1)) if len(sv) > 1 else 0.0,
                "Min": float(sv.min()) if len(sv) > 0 else np.nan,
                "Median": float(sv.median()) if len(sv) > 0 else np.nan,
                "Max": float(sv.max()) if len(sv) > 0 else np.nan,
            })
            qual_rows.append({
                "Feature_Name": col, "Feature_Set": fset, "Kind": "Numeric",
                "Inf_Count": n_inf, "Negative_Count": n_neg, "Zero_Count": n_zero,
                "Unique_Values": n_uniq, "Is_Constant": is_const, "Near_Constant_99_5pct": near_const,
                "Quality_Status": "PASS" if (n_inf == 0 and not is_const) else "WARN",
            })
        else:
            vc = s.fillna("MISSING").astype(str).value_counts()
            card_rows.append({
                "Feature_Name": col, "Feature_Set": fset, "Unique_Categories": int(len(vc)),
                "Top_Category": str(vc.index[0]), "Top_Category_Share": float(vc.iloc[0] / n_tot),
                "High_Cardinality_Flag_Gt_50": len(vc) > 50,
            })
            qual_rows.append({
                "Feature_Name": col, "Feature_Set": fset, "Kind": "Categorical",
                "Inf_Count": 0, "Negative_Count": 0, "Zero_Count": 0,
                "Unique_Values": int(len(vc)), "Is_Constant": len(vc) <= 1,
                "Near_Constant_99_5pct": float(vc.iloc[0] / n_tot) >= 0.995,
                "Quality_Status": "PASS" if len(vc) > 1 else "WARN",
            })

    pd.DataFrame(prof_rows).to_csv(tbl_dir / "base_feature_profile.csv", index=False, encoding="utf-8")
    pd.DataFrame(miss_rows).sort_values("Missing_Rate", ascending=False).to_csv(tbl_dir / "feature_missing_profile.csv", index=False, encoding="utf-8")
    pd.DataFrame(card_rows).sort_values("Unique_Categories", ascending=False).to_csv(tbl_dir / "feature_cardinality_profile.csv", index=False, encoding="utf-8")
    qual_df = pd.DataFrame(qual_rows)
    qual_df.to_csv(tbl_dir / "feature_quality_report.csv", index=False, encoding="utf-8")

    # 2. Seller & Route historical coverage & cold-start analysis by month
    el_m = eligible_orders[["order_id", "purchase_year_month", "customer_state_clean", "target_low_review"]].merge(
        seller_hist[["order_id", "seller_has_history", "seller_cold_start_flag", "seller_low_history_sample_flag", "seller_hist_completed_delivery_count"]],
        on="order_id", validate="one_to_one",
    ).merge(
        route_hist[["order_id", "route_has_history", "route_cold_start_flag", "route_low_history_sample_flag", "route_hist_completed_delivery_count"]],
        on="order_id", validate="one_to_one",
    )

    s_cov = pd.DataFrame([
        {"Metric": "Total Model-Eligible Orders", "Count": int(len(el_m)), "Rate": 1.0},
        {"Metric": "Seller Has Delivery History (>=1 completed before T1)", "Count": int(el_m["seller_has_history"].sum()), "Rate": float(el_m["seller_has_history"].mean())},
        {"Metric": "Seller Cold-Start (0 completed deliveries before T1)", "Count": int(el_m["seller_cold_start_flag"].sum()), "Rate": float(el_m["seller_cold_start_flag"].mean())},
        {"Metric": "Seller Low History (<5 completed deliveries before T1)", "Count": int(el_m["seller_low_history_sample_flag"].sum()), "Rate": float(el_m["seller_low_history_sample_flag"].mean())},
    ])
    s_cov.to_csv(tbl_dir / "seller_history_coverage.csv", index=False, encoding="utf-8")

    r_cov = pd.DataFrame([
        {"Metric": "Total Model-Eligible Orders", "Count": int(len(el_m)), "Rate": 1.0},
        {"Metric": "Route Has Delivery History (>=1 completed before T1)", "Count": int(el_m["route_has_history"].sum()), "Rate": float(el_m["route_has_history"].mean())},
        {"Metric": "Route Cold-Start (0 completed deliveries before T1)", "Count": int(el_m["route_cold_start_flag"].sum()), "Rate": float(el_m["route_cold_start_flag"].mean())},
        {"Metric": "Route Low History (<5 completed deliveries before T1)", "Count": int(el_m["route_low_history_sample_flag"].sum()), "Rate": float(el_m["route_low_history_sample_flag"].mean())},
    ])
    r_cov.to_csv(tbl_dir / "route_history_coverage.csv", index=False, encoding="utf-8")

    s_cold_m = el_m.groupby("purchase_year_month").agg(
        Order_Count=("order_id", "size"),
        Seller_Cold_Start_Count=("seller_cold_start_flag", "sum"),
        Seller_Cold_Start_Rate=("seller_cold_start_flag", "mean"),
        Seller_Low_History_Rate=("seller_low_history_sample_flag", "mean"),
        Median_Seller_History_Count=("seller_hist_completed_delivery_count", "median"),
    ).reset_index()
    s_cold_m.to_csv(tbl_dir / "seller_cold_start_analysis.csv", index=False, encoding="utf-8")

    r_cold_m = el_m.groupby("purchase_year_month").agg(
        Order_Count=("order_id", "size"),
        Route_Cold_Start_Count=("route_cold_start_flag", "sum"),
        Route_Cold_Start_Rate=("route_cold_start_flag", "mean"),
        Route_Low_History_Rate=("route_low_history_sample_flag", "mean"),
        Median_Route_History_Count=("route_hist_completed_delivery_count", "median"),
    ).reset_index()
    r_cold_m.to_csv(tbl_dir / "route_cold_start_analysis.csv", index=False, encoding="utf-8")

    # 3. Feature Set A vs B Alignment & Comparison table
    shared_identical = feat_a["order_id"].equals(feat_b["order_id"]) and all(
        feat_a[c].equals(feat_b[c]) for c in feat_a.columns
    )
    comp_df = pd.DataFrame([
        {
            "Property": "Row Count",
            "Feature_Set_A": int(len(feat_a)),
            "Feature_Set_B": int(len(feat_b)),
            "Match_Verified": len(feat_a) == len(feat_b),
        },
        {
            "Property": "Total Feature Columns (excl. order_id)",
            "Feature_Set_A": len(feat_a.columns) - 1,
            "Feature_Set_B": len(feat_b.columns) - 1,
            "Match_Verified": len(feat_b.columns) - len(feat_a.columns) == len(b_only_cols),
        },
        {
            "Property": "Order_ID Exact Sequence & Identity Match",
            "Feature_Set_A": int(feat_a["order_id"].nunique()),
            "Feature_Set_B": int(feat_b["order_id"].nunique()),
            "Match_Verified": feat_a["order_id"].equals(feat_b["order_id"]),
        },
        {
            "Property": "All Shared Base Features Identical",
            "Feature_Set_A": len(feat_a.columns) - 1,
            "Feature_Set_B": len(feat_a.columns) - 1,
            "Match_Verified": shared_identical,
        },
        {
            "Property": "Historical Features Added (Seller + Route)",
            "Feature_Set_A": 0,
            "Feature_Set_B": len(b_only_cols),
            "Match_Verified": len(b_only_cols) > 0,
        },
    ])
    comp_df.to_csv(tbl_dir / "feature_set_comparison.csv", index=False, encoding="utf-8")

    return {
        "feature_quality": qual_df,
        "seller_coverage": s_cov,
        "route_coverage": r_cov,
        "seller_cold_monthly": s_cold_m,
        "route_cold_monthly": r_cold_m,
        "feature_set_comparison": comp_df,
    }
