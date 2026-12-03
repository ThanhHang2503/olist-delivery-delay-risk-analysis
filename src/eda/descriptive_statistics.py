"""Descriptive statistics, categorical summaries, missingness, and skewness checks (TASK 03.4)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.utils.paths import resolve_project_path


EXCLUDE_NUMERIC_PATTERN = (
    "id",
    "zip_code",
    "lat",
    "lng",
    "year",
    "month",
    "quarter",
    "hour",
    "day_of_week",
    "is_",
    "has_",
    "eligible_",
    "flag",
    "anomaly",
    "before_",
    "invalid_",
)


def select_continuous_eda_columns(df: pd.DataFrame) -> list[str]:
    """Select meaningful continuous/count numeric columns, strictly excluding IDs, flags, and ZIP codes."""
    cols = []
    for c in df.columns:
        if not pd.api.types.is_numeric_dtype(df[c]) or pd.api.types.is_bool_dtype(df[c]):
            continue
        cl = c.lower()
        if cl in {"purchase_year", "purchase_month", "purchase_quarter", "purchase_day_of_week", "purchase_hour"}:
            continue
        if any(cl == p or cl.endswith("_id") or cl.endswith("_flag") or "zip" in cl or cl in {"customer_lat", "customer_lng"} for p in EXCLUDE_NUMERIC_PATTERN):
            continue
        if cl.startswith(("is_", "has_", "eligible_", "approval_before", "carrier_before", "delivery_before", "estimated_before", "shipping_limit_anomaly", "invalid_")):
            continue
        cols.append(c)
    return cols


def run_descriptive_statistics(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Generate dataset_overview, descriptive_statistics, categorical_summary, missing_analysis, distribution_summary."""
    out_dir = resolve_project_path("artifacts/tables/eda")
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Dataset overview
    overview = pd.DataFrame([
        {
            "Metric": "Total Orders (clean_orders)",
            "Value": int(len(df)),
            "Notes": "Primary order_id grain (unique=True)",
        },
        {
            "Metric": "Total Columns",
            "Value": int(df.shape[1]),
            "Notes": "Schema from TASK 02 clean_orders.parquet",
        },
        {
            "Metric": "Date Range (Purchase Timestamp Min)",
            "Value": str(df["order_purchase_timestamp"].min()),
            "Notes": "Includes boundary months",
        },
        {
            "Metric": "Date Range (Purchase Timestamp Max)",
            "Value": str(df["order_purchase_timestamp"].max()),
            "Notes": "Includes boundary months",
        },
        {
            "Metric": "Stable Window Orders (2017-01..2018-08)",
            "Value": int(df["is_stable_analysis_period"].sum()),
            "Notes": "20 continuous full months per DEC-012",
        },
        {
            "Metric": "Delivered Orders (POP_DELIVERED)",
            "Value": int(df["is_delivered"].sum()),
            "Notes": "order_status == 'delivered'",
        },
        {
            "Metric": "Eligible Delivery KPI Orders (POP_DELIVERY_KPI)",
            "Value": int(df["eligible_for_delivery_kpi"].sum()),
            "Notes": "Excludes non-delivered & 29 delivered edge cases",
        },
        {
            "Metric": "Reviewed Orders (POP_HAS_REVIEW)",
            "Value": int(df["has_review"].sum()),
            "Notes": "Missing review on 768 orders",
        },
        {
            "Metric": "Eligible Delivery + Review (POP_DELIVERY_REVIEW)",
            "Value": int((df["eligible_for_delivery_kpi"] & df["has_review"]).sum()),
            "Notes": "Primary hypothesis population H01-H03",
        },
        {
            "Metric": "Unique Customers (customer_unique_id)",
            "Value": int(df["customer_unique_id"].nunique()),
            "Notes": "Repeat customer share measurable",
        },
        {
            "Metric": "Unique Primary Sellers",
            "Value": int(df["primary_seller_id"].nunique(dropna=True)),
            "Notes": "Full seller participation requires order_seller_bridge",
        },
        {
            "Metric": "Unique Primary Categories (English)",
            "Value": int(df["primary_category_english"].nunique(dropna=True)),
            "Notes": "Full category participation requires order_category_bridge",
        },
    ])
    overview.to_csv(out_dir / "dataset_overview.csv", index=False, encoding="utf-8")

    # 2. Descriptive statistics & distribution summary on meaningful numeric columns
    num_cols = select_continuous_eda_columns(df)
    desc_rows: list[dict[str, Any]] = []
    dist_rows: list[dict[str, Any]] = []
    for col in num_cols:
        s = df[col].dropna().astype(float)
        if s.empty:
            continue
        q1 = float(s.quantile(0.25))
        med = float(s.quantile(0.50))
        q3 = float(s.quantile(0.75))
        iqr = q3 - q1
        mean_v = float(s.mean())
        std_v = float(s.std(ddof=1)) if len(s) > 1 else 0.0
        skew_v = float(s.skew()) if len(s) > 2 else np.nan
        kurt_v = float(s.kurt()) if len(s) > 3 else np.nan
        upper_iqr = q3 + 1.5 * iqr
        lower_iqr = q1 - 1.5 * iqr
        n_out = int(((s > upper_iqr) | (s < lower_iqr)).sum())

        desc_rows.append({
            "Column": col,
            "Non_Null_Count": int(len(s)),
            "Missing_Count": int(len(df) - len(s)),
            "Missing_Rate": float((len(df) - len(s)) / len(df)),
            "Mean": mean_v,
            "Std": std_v,
            "Min": float(s.min()),
            "P05": float(s.quantile(0.05)),
            "Q1_P25": q1,
            "Median_P50": med,
            "Q3_P75": q3,
            "P90": float(s.quantile(0.90)),
            "P95": float(s.quantile(0.95)),
            "P99": float(s.quantile(0.99)),
            "Max": float(s.max()),
            "IQR": iqr,
        })
        dist_rows.append({
            "Column": col,
            "Non_Null_Count": int(len(s)),
            "Mean": mean_v,
            "Median": med,
            "Mean_Minus_Median": mean_v - med,
            "Skewness": skew_v,
            "Kurtosis": kurt_v,
            "IQR": iqr,
            "Outlier_Count_1_5xIQR": n_out,
            "Outlier_Rate_1_5xIQR": n_out / len(s),
            "Recommended_Scale": "Robust (Median/IQR & Log/Rank)" if (pd.notna(skew_v) and abs(skew_v) > 1.0) else "Symmetric/Mild Skew",
        })

    desc_df = pd.DataFrame(desc_rows)
    dist_df = pd.DataFrame(dist_rows)
    desc_df.to_csv(out_dir / "descriptive_statistics.csv", index=False, encoding="utf-8")
    dist_df.to_csv(out_dir / "distribution_summary.csv", index=False, encoding="utf-8")

    # 3. Categorical summary
    cat_cols = [
        "order_status",
        "customer_state_clean",
        "primary_seller_state",
        "primary_category_english",
        "primary_payment_type",
        "customer_geo_quality_flag",
        "purchase_year",
    ]
    cat_rows = []
    for c in cat_cols:
        if c not in df.columns:
            continue
        vc = df[c].fillna("MISSING").astype(str).value_counts()
        top_n = vc.head(15)
        for val, cnt in top_n.items():
            cat_rows.append({
                "Column": c,
                "Distinct_Values": int(df[c].nunique(dropna=True)),
                "Missing_Count": int(df[c].isna().sum()),
                "Category_Value": val,
                "Order_Count": int(cnt),
                "Share_of_Orders": int(cnt) / len(df),
            })
    cat_df = pd.DataFrame(cat_rows)
    cat_df.to_csv(out_dir / "categorical_summary.csv", index=False, encoding="utf-8")

    # 4. Missing analysis across all columns
    miss_rows = []
    for col in df.columns:
        n_miss = int(df[col].isna().sum())
        miss_rows.append({
            "Column": col,
            "Dtype": str(df[col].dtype),
            "Total_Rows": int(len(df)),
            "Missing_Count": n_miss,
            "Missing_Rate": n_miss / len(df),
            "Non_Null_Count": int(len(df) - n_miss),
        })
    miss_df = pd.DataFrame(miss_rows).sort_values("Missing_Rate", ascending=False)
    miss_df.to_csv(out_dir / "missing_analysis.csv", index=False, encoding="utf-8")

    return {
        "dataset_overview": overview,
        "descriptive_statistics": desc_df,
        "categorical_summary": cat_df,
        "missing_analysis": miss_df,
        "distribution_summary": dist_df,
    }
