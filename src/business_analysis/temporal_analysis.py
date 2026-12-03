"""Temporal analysis across 26 calendar months, quarters, years, MoM/YoY, and anomaly candidates."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.business_analysis.kpi import compute_kpis
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def compute_monthly_kpis(
    df: pd.DataFrame,
    include_empty_months: bool = True,
    time_basis: str = "order_purchase_timestamp",
) -> pd.DataFrame:
    """Compute monthly KPIs preserving continuous calendar months and DEC-012 low-sample flags."""
    eda_cfg = load_yaml_config("configs/eda_config.yaml")
    full_start = eda_cfg["eda"]["full_period"]["start_month"]
    full_end = eda_cfg["eda"]["full_period"]["end_month"]
    stable_start = eda_cfg["eda"]["default_period"]["start_month"]
    stable_end = eda_cfg["eda"]["default_period"]["end_month"]
    low_thr = int(eda_cfg["eda"]["low_sample_rules"]["monthly_min_orders_or_kpi"])

    work = df.copy()
    if time_basis == "order_purchase_timestamp":
        work["_ym"] = work["purchase_year_month"]
    elif time_basis == "order_delivered_customer_date":
        work = work[work["order_delivered_customer_date"].notna()].copy()
        work["_ym"] = work["order_delivered_customer_date"].dt.to_period("M").astype("string")
    elif time_basis == "selected_review_creation_date":
        work = work[work["selected_review_creation_date"].notna()].copy()
        work["_ym"] = work["selected_review_creation_date"].dt.to_period("M").astype("string")
    else:
        raise ValueError(f"Unsupported time_basis: {time_basis}")

    if include_empty_months and time_basis == "order_purchase_timestamp":
        months = pd.period_range(full_start, full_end, freq="M").astype(str).tolist()
    else:
        months = sorted(work["_ym"].dropna().unique().tolist())

    rows = []
    for ym in months:
        sub = work[work["_ym"] == ym]
        k = compute_kpis(sub)
        tot = k["total_orders"]
        kpi_n = k["eligible_delivery_kpi_orders"]
        unique_cust = int(sub["customer_unique_id"].dropna().nunique()) if tot > 0 else 0
        rows.append(
            {
                "Year_Month": ym,
                "Time_Basis": time_basis,
                "Total_Orders": tot,
                "Delivered_Orders": k["delivered_orders"],
                "Canceled_Orders": k["canceled_orders"],
                "Canceled_Rate": k["canceled_rate"],
                "Total_Item_Price_BRL": k["total_item_price_brl"],
                "Total_Recorded_Payment_BRL": k["total_recorded_payment_brl"],
                "Total_Freight_BRL": k["total_freight_brl"],
                "Avg_Order_Value_BRL": k["avg_order_value_brl"],
                "Active_Primary_Sellers": k["active_primary_sellers"],
                "Unique_Customers": unique_cust,
                "Active_Primary_Categories": k["active_primary_categories"],
                "Eligible_Delivery_KPI_Orders": kpi_n,
                "Late_Orders": k["late_orders"],
                "Late_Rate": k["late_rate"],
                "Late_Rate_CI_Low": k["late_rate_ci_low"],
                "Late_Rate_CI_High": k["late_rate_ci_high"],
                "Avg_Late_Days": k["avg_late_days_among_late"],
                "Median_Late_Days": k["median_late_days_among_late"],
                "P90_Late_Days": k["p90_late_days_among_late"],
                "Median_Processing_Hours": k["median_processing_hours"],
                "Median_Transit_Hours": k["median_transit_hours"],
                "Median_Total_Delivery_Hours": k["median_total_delivery_hours"],
                "Median_Estimated_Window_Days": k["median_estimated_window_days"],
                "Reviewed_Orders": k["reviewed_orders"],
                "Review_Coverage_Rate": k["review_coverage_rate"],
                "Low_Review_Orders": k["low_review_orders"],
                "Low_Review_Rate": k["low_review_rate"],
                "Low_Review_Rate_Late": k["low_review_rate_late"],
                "Low_Review_Rate_Not_Late": k["low_review_rate_not_late"],
                "Low_Sample_Flag": (tot < low_thr) or (kpi_n < low_thr),
                "Stable_Period_Flag": (ym >= stable_start) and (ym <= stable_end),
            }
        )

    out = pd.DataFrame(rows)
    out["MoM_Late_Rate_PP"] = (out["Late_Rate"] - out["Late_Rate"].shift(1)) * 100.0
    out["MoM_Orders_Diff"] = out["Total_Orders"] - out["Total_Orders"].shift(1)
    prev_orders = out["Total_Orders"].shift(1)
    out["MoM_Orders_Pct"] = np.where(prev_orders > 0, (out["MoM_Orders_Diff"] / prev_orders) * 100.0, np.nan)
    out["Rolling3M_Late_Rate"] = out["Late_Rate"].rolling(3, min_periods=2).mean()

    # YoY comparison by calendar month (12-month lag on continuous monthly axis)
    if time_basis == "order_purchase_timestamp" and include_empty_months:
        out["YoY_Late_Rate_PP"] = (out["Late_Rate"] - out["Late_Rate"].shift(12)) * 100.0
    else:
        out["YoY_Late_Rate_PP"] = np.nan

    stable_sub = df[df["is_stable_analysis_period"]]
    stable_ref_rate = compute_kpis(stable_sub)["late_rate"]
    out["Diff_Vs_Stable_Ref_PP"] = (out["Late_Rate"] - stable_ref_rate) * 100.0
    return out


def compute_quarterly_and_yearly_kpis(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compute quarterly and yearly KPI summaries."""
    q_rows = []
    for q in sorted(df["purchase_quarter"].dropna().unique()):
        sub = df[df["purchase_quarter"] == q]
        k = compute_kpis(sub)
        q_rows.append(
            {
                "Year_Quarter": q,
                "Total_Orders": k["total_orders"],
                "Eligible_Delivery_KPI_Orders": k["eligible_delivery_kpi_orders"],
                "Late_Orders": k["late_orders"],
                "Late_Rate": k["late_rate"],
                "Median_Processing_Hours": k["median_processing_hours"],
                "Median_Transit_Hours": k["median_transit_hours"],
                "Low_Review_Rate": k["low_review_rate"],
                "Low_Sample_Flag": (k["total_orders"] < 1500) or (k["eligible_delivery_kpi_orders"] < 1500),
            }
        )
    q_df = pd.DataFrame(q_rows)
    q_df["QoQ_Late_Rate_PP"] = (q_df["Late_Rate"] - q_df["Late_Rate"].shift(1)) * 100.0

    y_rows = []
    for y in sorted(df["purchase_year"].dropna().unique()):
        sub = df[df["purchase_year"] == y]
        k = compute_kpis(sub)
        y_rows.append(
            {
                "Year": int(y),
                "Total_Orders": k["total_orders"],
                "Eligible_Delivery_KPI_Orders": k["eligible_delivery_kpi_orders"],
                "Late_Orders": k["late_orders"],
                "Late_Rate": k["late_rate"],
                "Median_Processing_Hours": k["median_processing_hours"],
                "Median_Transit_Hours": k["median_transit_hours"],
                "Low_Review_Rate": k["low_review_rate"],
            }
        )
    y_df = pd.DataFrame(y_rows)
    return q_df, y_df


def run_temporal_analysis(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Run full temporal analysis and save CSV tables in artifacts/tables/eda/."""
    out_dir = resolve_project_path("artifacts/tables/eda")
    out_dir.mkdir(parents=True, exist_ok=True)

    monthly_df = compute_monthly_kpis(df, include_empty_months=True, time_basis="order_purchase_timestamp")
    monthly_del_df = compute_monthly_kpis(df, include_empty_months=False, time_basis="order_delivered_customer_date")
    monthly_rev_df = compute_monthly_kpis(df, include_empty_months=False, time_basis="selected_review_creation_date")
    quarterly_df, yearly_df = compute_quarterly_and_yearly_kpis(df)

    monthly_df.to_csv(out_dir / "monthly_kpis.csv", index=False, encoding="utf-8")
    monthly_del_df.to_csv(out_dir / "monthly_kpis_by_delivery_month.csv", index=False, encoding="utf-8")
    monthly_rev_df.to_csv(out_dir / "monthly_kpis_by_review_month.csv", index=False, encoding="utf-8")
    quarterly_df.to_csv(out_dir / "quarterly_kpis.csv", index=False, encoding="utf-8")
    yearly_df.to_csv(out_dir / "yearly_kpis.csv", index=False, encoding="utf-8")

    # Change summary & anomaly detection on stable months (2017-01..2018-08)
    stable_m = monthly_df[monthly_df["Stable_Period_Flag"] & (~monthly_df["Low_Sample_Flag"])].copy()
    q1 = float(stable_m["Late_Rate"].quantile(0.25))
    q3 = float(stable_m["Late_Rate"].quantile(0.75))
    iqr = q3 - q1
    med = float(stable_m["Late_Rate"].median())
    mad = float((stable_m["Late_Rate"] - med).abs().median())
    upper_iqr = q3 + 1.5 * iqr
    lower_iqr = q1 - 1.5 * iqr
    stable_m["Robust_Z_MAD"] = np.where(
        mad > 0,
        0.6745 * (stable_m["Late_Rate"] - med) / mad,
        0.0,
    )
    stable_m["Is_IQR_Anomaly"] = (stable_m["Late_Rate"] > upper_iqr) | (stable_m["Late_Rate"] < lower_iqr)
    stable_m["Is_MAD_Anomaly_Abs_Gt_2_5"] = stable_m["Robust_Z_MAD"].abs() > 2.5

    change_summary = stable_m[
        [
            "Year_Month",
            "Total_Orders",
            "Eligible_Delivery_KPI_Orders",
            "Late_Orders",
            "Late_Rate",
            "MoM_Late_Rate_PP",
            "MoM_Orders_Diff",
            "MoM_Orders_Pct",
            "YoY_Late_Rate_PP",
            "Diff_Vs_Stable_Ref_PP",
            "Median_Processing_Hours",
            "Median_Transit_Hours",
            "Low_Review_Rate",
        ]
    ].copy()
    change_summary.to_csv(out_dir / "monthly_change_summary.csv", index=False, encoding="utf-8")

    anomalies = stable_m[
        [
            "Year_Month",
            "Eligible_Delivery_KPI_Orders",
            "Late_Rate",
            "MoM_Late_Rate_PP",
            "Robust_Z_MAD",
            "Is_IQR_Anomaly",
            "Is_MAD_Anomaly_Abs_Gt_2_5",
        ]
    ].copy()
    anomalies["IQR_Lower_Bound"] = lower_iqr
    anomalies["IQR_Upper_Bound"] = upper_iqr
    anomalies.to_csv(out_dir / "monthly_anomaly_candidates.csv", index=False, encoding="utf-8")

    return {
        "monthly_kpis": monthly_df,
        "quarterly_kpis": quarterly_df,
        "yearly_kpis": yearly_df,
        "monthly_change_summary": change_summary,
        "monthly_anomaly_candidates": anomalies,
    }
