"""Main Model Test Error Population Analysis (TASK 09.3 & 09.18)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.evaluation.frozen_prediction_loader import load_verified_error_population
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def build_enriched_error_frame() -> pd.DataFrame:
    """Join verified frozen error population with read-only Set A features & clean_orders metadata."""
    err = load_verified_error_population()
    fa = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet"))
    co = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))

    fa_extra = [
        "order_id",
        "total_price",
        "total_freight",
        "n_items",
        "n_distinct_sellers",
        "n_distinct_categories",
        "is_multi_category",
        "primary_seller_distance_km",
        "mean_seller_customer_distance_km",
        "remaining_promised_delivery_time_at_t1_days",
        "approval_time_hours",
        "max_payment_installments",
        "purchase_month",
        "purchase_day_of_week",
        "is_purchase_weekend",
        "missing_weight_flag",
        "missing_distance_flag",
        "route_pair",
    ]
    fa_cols = [c for c in fa_extra if c not in err.columns and c in fa.columns]
    co_extra = [
        "order_id",
        "processing_time_hours",
        "transit_time_hours",
        "total_delivery_time_hours",
        "has_delivery_date_pair",
        "delay_severity_group",
        "customer_city_clean",
    ]
    co_cols = [c for c in co_extra if c not in err.columns and c in co.columns]

    df = err.merge(fa[["order_id", *fa_cols]], on="order_id", how="left", validate="one_to_one").merge(
        co[["order_id", *co_cols]], on="order_id", how="left", validate="one_to_one"
    )
    if len(df) != 14_171:
        raise RuntimeError(f"Duplicate rows introduced during error enrichment: {len(df)}")

    thr = float(load_yaml_config("configs/advanced_analysis_config.yaml")["advanced_analysis"]["locked_threshold"])
    df["Margin_From_Threshold"] = df["Y_Score_Main"].astype("float64") - thr
    df["Abs_Margin_From_Threshold"] = df["Margin_From_Threshold"].abs()
    df["Year_Month_T1"] = pd.to_datetime(df["prediction_timestamp"]).dt.strftime("%Y-%m")
    df["Day_Of_Week_T1"] = pd.to_datetime(df["prediction_timestamp"]).dt.day_name()
    return df


def run_error_analysis() -> dict[str, pd.DataFrame]:
    """Generate TASK 09.3 & 09.18 error population, score margin, and delay-relationship tables."""
    adv_cfg = load_yaml_config("configs/advanced_analysis_config.yaml")["advanced_analysis"]
    err_cfg = load_yaml_config("configs/error_analysis_config.yaml")["error_analysis"]
    thr = float(adv_cfg["locked_threshold"])
    near_abs = float(err_cfg["margin_bands_post_hoc"]["near_threshold_abs"])
    high_abs = float(err_cfg["margin_bands_post_hoc"]["high_gap_abs"])

    df = build_enriched_error_frame()
    out_dir = resolve_project_path("artifacts/error_analysis/advanced")
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Error population summary (TP/TN/FP/FN)
    total_n = len(df)
    pop_rows = []
    for et in ["TP", "FP", "FN", "TN"]:
        sub = df[df["Error_Type_OptF1"] == et]
        s = sub["Y_Score_Main"].to_numpy(dtype="float64")
        pop_rows.append(
            {
                "Error_Type": et,
                "Actual_Class": 1 if et in ("TP", "FN") else 0,
                "Predicted_Alert": 1 if et in ("TP", "FP") else 0,
                "Sample_Size": len(sub),
                "Share_Of_Test": len(sub) / total_n,
                "Score_Mean": float(np.mean(s)),
                "Score_Std": float(np.std(s, ddof=1)),
                "Score_P10": float(np.quantile(s, 0.10)),
                "Score_P25": float(np.quantile(s, 0.25)),
                "Score_Median": float(np.quantile(s, 0.50)),
                "Score_P75": float(np.quantile(s, 0.75)),
                "Score_P90": float(np.quantile(s, 0.90)),
                "Locked_Threshold": thr,
            }
        )
    pop_df = pd.DataFrame(pop_rows)
    pop_df.to_csv(out_dir / "error_population_summary.csv", index=False, encoding="utf-8")
    pop_df.to_csv(out_dir / "error_type_profiles.csv", index=False, encoding="utf-8")

    # 2. Numeric profiles across TP/FP/FN/TN (T1 inputs + post-outcome delay metrics cleanly separated)
    num_features = [
        ("Y_Score_Main", "MODEL_SCORE_T1"),
        ("total_price", "T1_ORDER_INPUT"),
        ("total_freight", "T1_ORDER_INPUT"),
        ("freight_ratio", "T1_ORDER_INPUT"),
        ("n_items", "T1_ORDER_INPUT"),
        ("n_distinct_sellers", "T1_ORDER_INPUT"),
        ("n_distinct_categories", "T1_ORDER_INPUT"),
        ("primary_seller_distance_km", "T1_GEO_PROXY"),
        ("remaining_promised_delivery_time_at_t1_days", "T1_PROMISED_LEAD_TIME"),
        ("approval_time_hours", "T1_APPROVAL_DURATION"),
        ("max_payment_installments", "T1_PAYMENT_INPUT"),
        ("delivery_delay_days", "POST_OUTCOME_ANALYSIS_ONLY"),
        ("processing_time_hours", "POST_OUTCOME_ANALYSIS_ONLY"),
        ("transit_time_hours", "POST_OUTCOME_ANALYSIS_ONLY"),
    ]
    num_rows = []
    for col, availability_group in num_features:
        if col not in df.columns:
            continue
        for et in ["TP", "FP", "FN", "TN"]:
            sub = df[df["Error_Type_OptF1"] == et]
            vals = pd.to_numeric(sub[col], errors="coerce")
            miss_rate = float(vals.isna().mean())
            valid = vals.dropna().to_numpy(dtype="float64")
            if len(valid) == 0:
                continue
            q25, q50, q75 = np.quantile(valid, [0.25, 0.50, 0.75])
            num_rows.append(
                {
                    "Feature": col,
                    "Availability_Group": availability_group,
                    "Error_Type": et,
                    "Valid_N": int(len(valid)),
                    "Missing_Rate": miss_rate,
                    "Mean": float(np.mean(valid)),
                    "Std": float(np.std(valid, ddof=1)) if len(valid) > 1 else 0.0,
                    "Median": float(q50),
                    "Q25": float(q25),
                    "Q75": float(q75),
                    "IQR": float(q75 - q25),
                }
            )
    num_df = pd.DataFrame(num_rows)
    num_df.to_csv(out_dir / "error_numeric_profiles.csv", index=False, encoding="utf-8")

    # 3. Categorical profiles across TP/FP/FN/TN
    cat_cols = [
        ("customer_state_clean", 10),
        ("primary_seller_state", 8),
        ("primary_category_english", 10),
        ("primary_payment_type", 6),
        ("is_multi_seller", 2),
        ("is_multi_category", 2),
        ("missing_distance_flag", 2),
        ("missing_weight_flag", 2),
    ]
    cat_rows = []
    for col, top_k in cat_cols:
        if col not in df.columns:
            continue
        top_vals = df[col].astype("string").fillna("__MISSING__").value_counts().head(top_k).index.tolist()
        for val in top_vals:
            sub = df[df[col].astype("string").fillna("__MISSING__") == str(val)]
            n_sub = len(sub)
            for et in ["TP", "FP", "FN", "TN"]:
                cnt = int((sub["Error_Type_OptF1"] == et).sum())
                et_total = int((df["Error_Type_OptF1"] == et).sum())
                cat_rows.append(
                    {
                        "Feature": col,
                        "Category": str(val),
                        "Segment_N": n_sub,
                        "Segment_Positive_Prevalence": float(sub["y_true"].mean()),
                        "Error_Type": et,
                        "Count": cnt,
                        "Share_Within_Category": cnt / max(n_sub, 1),
                        "Share_Within_Error_Type": cnt / max(et_total, 1),
                    }
                )
    cat_df = pd.DataFrame(cat_rows)
    cat_df.to_csv(out_dir / "error_categorical_profiles.csv", index=False, encoding="utf-8")

    # 4. Margin severity analysis (Post-hoc descriptive)
    df["Margin_Band"] = np.where(
        df["Abs_Margin_From_Threshold"] <= near_abs,
        f"Near_Threshold (|diff|<={near_abs:.2f})",
        np.where(
            df["Abs_Margin_From_Threshold"] >= high_abs,
            f"Large_Gap (|diff|>={high_abs:.2f})",
            f"Moderate_Gap ({near_abs:.2f}<|diff|<{high_abs:.2f})",
        ),
    )
    margin_df = (
        df.groupby(["Error_Type_OptF1", "Margin_Band"], as_index=False)
        .agg(
            Count=("order_id", "count"),
            Mean_Score=("Y_Score_Main", "mean"),
            Median_Abs_Margin=("Abs_Margin_From_Threshold", "median"),
            Max_Abs_Margin=("Abs_Margin_From_Threshold", "max"),
        )
    )
    et_totals = df["Error_Type_OptF1"].value_counts().to_dict()
    margin_df["Share_Within_Error_Type"] = margin_df.apply(lambda r: r["Count"] / et_totals[r["Error_Type_OptF1"]], axis=1)
    margin_df["Analysis_Status"] = "POST_HOC_EXPLORATORY"
    margin_df.to_csv(out_dir / "error_margin_analysis.csv", index=False, encoding="utf-8")

    # 5. Post-outcome delivery delay & error relationship (separates eligible delivery vs missing delivery)
    has_del_b = pd.to_numeric(df["has_delivery_date_pair"], errors="coerce").fillna(0) > 0
    is_late_b = pd.to_numeric(df["is_late"], errors="coerce").fillna(0) > 0
    df["Delivery_Outcome_Group"] = np.where(
        ~has_del_b,
        "MISSING_OR_UNDELIVERED",
        np.where(is_late_b, "DELIVERED_LATE", "DELIVERED_ON_TIME_OR_EARLY"),
    )
    delay_rel = (
        df.groupby(["Error_Type_OptF1", "Delivery_Outcome_Group"], as_index=False)
        .agg(
            Count=("order_id", "count"),
            Median_Delay_Days=("delivery_delay_days", "median"),
            Mean_Delay_Days=("delivery_delay_days", "mean"),
            Median_Processing_Hours=("processing_time_hours", "median"),
            Median_Transit_Hours=("transit_time_hours", "median"),
        )
    )
    delay_rel["Share_Within_Error_Type"] = delay_rel.apply(lambda r: r["Count"] / et_totals[r["Error_Type_OptF1"]], axis=1)
    delay_rel["Usage_Boundary"] = "POST_OUTCOME_RETROSPECTIVE_ONLY_NOT_AT_T1"
    delay_rel.to_csv(out_dir / "error_delay_relationship.csv", index=False, encoding="utf-8")

    # 6. Temporal error analysis by T1 Month & Day-of-Week
    temp_rows = []
    for ym, g in df.groupby("Year_Month_T1"):
        tp = int((g["Error_Type_OptF1"] == "TP").sum())
        fp = int((g["Error_Type_OptF1"] == "FP").sum())
        fn = int((g["Error_Type_OptF1"] == "FN").sum())
        tn = int((g["Error_Type_OptF1"] == "TN").sum())
        temp_rows.append(
            {
                "Time_Granularity": "Year_Month_T1",
                "Period": ym,
                "N_Orders": len(g),
                "N_Positive": tp + fn,
                "Prevalence": float(g["y_true"].mean()),
                "TP": tp,
                "FP": fp,
                "FN": fn,
                "TN": tn,
                "FPR": fp / max(fp + tn, 1),
                "FNR": fn / max(fn + tp, 1),
                "Error_Rate": (fp + fn) / len(g),
                "Mean_Score": float(g["Y_Score_Main"].mean()),
            }
        )
    for dow, g in df.groupby("Day_Of_Week_T1"):
        tp = int((g["Error_Type_OptF1"] == "TP").sum())
        fp = int((g["Error_Type_OptF1"] == "FP").sum())
        fn = int((g["Error_Type_OptF1"] == "FN").sum())
        tn = int((g["Error_Type_OptF1"] == "TN").sum())
        temp_rows.append(
            {
                "Time_Granularity": "Day_Of_Week_T1",
                "Period": dow,
                "N_Orders": len(g),
                "N_Positive": tp + fn,
                "Prevalence": float(g["y_true"].mean()),
                "TP": tp,
                "FP": fp,
                "FN": fn,
                "TN": tn,
                "FPR": fp / max(fp + tn, 1),
                "FNR": fn / max(fn + tp, 1),
                "Error_Rate": (fp + fn) / len(g),
                "Mean_Score": float(g["Y_Score_Main"].mean()),
            }
        )
    temp_df = pd.DataFrame(temp_rows)
    temp_df.to_csv(out_dir / "error_temporal_analysis.csv", index=False, encoding="utf-8")

    return {
        "population": pop_df,
        "numeric": num_df,
        "categorical": cat_df,
        "margin": margin_df,
        "delay": delay_rel,
        "temporal": temp_df,
    }
