"""Core order-level integration, delivery metric calculation, and reconciliation for TASK 02."""

from __future__ import annotations

import logging
import time
from typing import Any

import numpy as np
import pandas as pd

from src.preprocessing.normalizers import add_cleaning_log, normalize_text_category
from src.utils.paths import resolve_project_path

LOGGER = logging.getLogger(__name__)


def _audit_join_step(
    join_logs: list[dict[str, Any]],
    step_id: str,
    left_name: str,
    right_name: str,
    join_key: str,
    left_df: pd.DataFrame,
    right_df: pd.DataFrame,
    merged_df: pd.DataFrame,
    matched_mask: pd.Series,
    expected_cardinality: str,
    runtime_sec: float,
    notes: str,
) -> None:
    left_rows = len(left_df)
    right_rows = len(right_df)
    out_rows = len(merged_df)
    dup_orders = int(merged_df["order_id"].duplicated().sum())
    matched_cnt = int(matched_mask.sum())
    unmatched_cnt = int(out_rows - matched_cnt)
    ok = (out_rows == left_rows) and (dup_orders == 0) and (merged_df["order_id"].nunique() == left_df["order_id"].nunique())

    join_logs.append(
        {
            "Step_ID": step_id,
            "Left_Table": left_name,
            "Right_Table": right_name,
            "Join_Key": join_key,
            "Join_Type": "left",
            "Expected_Cardinality": expected_cardinality,
            "Left_Rows": left_rows,
            "Right_Rows": right_rows,
            "Output_Rows": out_rows,
            "Left_Unique_Orders": int(left_df["order_id"].nunique()),
            "Output_Unique_Orders": int(merged_df["order_id"].nunique()),
            "Matched_Orders": matched_cnt,
            "Unmatched_Orders": unmatched_cnt,
            "Duplicate_Order_IDs": dup_orders,
            "Validation_Status": "PASS" if ok else "FAIL",
            "Runtime_Seconds": round(runtime_sec, 4),
            "Notes": notes,
        }
    )
    if not ok:
        raise ValueError(f"Join audit failed at {step_id}: out_rows={out_rows}, left_rows={left_rows}, dup_orders={dup_orders}")


def integrate_orders_dataset(
    cfg: dict[str, Any],
    customers_df: pd.DataFrame,
    items_agg_df: pd.DataFrame,
    payments_agg_df: pd.DataFrame,
    reviews_sel_df: pd.DataFrame,
    items_enriched_df: pd.DataFrame,
    cleaning_logs: list[dict[str, Any]],
) -> pd.DataFrame:
    """Integrate all normalized/aggregated tables onto orders at order_id grain and compute KPIs."""
    raw_dir = resolve_project_path(cfg["paths"]["raw_data_dir"])
    out_tables_dir = resolve_project_path(cfg["paths"]["integration_tables_dir"])
    out_tables_dir.mkdir(parents=True, exist_ok=True)

    orders = pd.read_csv(raw_dir / "olist_orders_dataset.csv")
    assert orders["order_id"].is_unique, "order_id must be unique in olist_orders_dataset"
    assert orders["order_id"].isna().sum() == 0, "order_id must not contain nulls"

    orders["order_status_raw"] = orders["order_status"].astype("string")
    orders["order_status"] = normalize_text_category(orders["order_status"], case="lower")

    order_ts_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for col in order_ts_cols:
        orders[col] = pd.to_datetime(orders[col], errors="coerce")

    join_logs: list[dict[str, Any]] = []

    # Step 1: Orders LEFT JOIN Customers
    t0 = time.perf_counter()
    cust_cols = [
        "customer_id",
        "customer_unique_id",
        "customer_zip_code_prefix",
        "customer_city",
        "customer_state",
        "customer_city_clean",
        "customer_state_clean",
        "customer_lat",
        "customer_lng",
        "customer_has_valid_geo",
        "customer_geo_high_dispersion",
        "customer_geo_quality_flag",
    ]
    df = orders.merge(customers_df[cust_cols], on="customer_id", how="left", validate="one_to_one")
    _audit_join_step(
        join_logs,
        "JOIN_01",
        "olist_orders_dataset",
        "customers_enriched",
        "customer_id",
        orders,
        customers_df,
        df,
        df["customer_unique_id"].notna(),
        "1:1",
        time.perf_counter() - t0,
        "Gắn thông tin khách hàng và tọa độ đại diện từ ZIP",
    )

    # Step 2: LEFT JOIN Order Items Aggregated
    t0 = time.perf_counter()
    df_prev = df
    df = df_prev.merge(items_agg_df, on="order_id", how="left", validate="one_to_one")
    _audit_join_step(
        join_logs,
        "JOIN_02",
        "orders_customers",
        "order_items_aggregated",
        "order_id",
        df_prev,
        items_agg_df,
        df,
        df["n_items"].notna(),
        "1:1 (sau tổng hợp)",
        time.perf_counter() - t0,
        "775 đơn không có mặt hàng (chủ yếu canceled/unavailable) giữ has_items=False",
    )

    # Step 3: LEFT JOIN Payments Aggregated
    t0 = time.perf_counter()
    df_prev = df
    df = df_prev.merge(payments_agg_df, on="order_id", how="left", validate="one_to_one")
    _audit_join_step(
        join_logs,
        "JOIN_03",
        "orders_cust_items",
        "order_payments_aggregated",
        "order_id",
        df_prev,
        payments_agg_df,
        df,
        df["payment_count"].notna(),
        "1:1 (sau tổng hợp)",
        time.perf_counter() - t0,
        "1 đơn không có bản ghi thanh toán giữ has_payment_record=False và total_payment_value=NaN",
    )

    # Step 4: LEFT JOIN Reviews Selected
    t0 = time.perf_counter()
    df_prev = df
    df = df_prev.merge(reviews_sel_df, on="order_id", how="left", validate="one_to_one")
    _audit_join_step(
        join_logs,
        "JOIN_04",
        "orders_cust_items_pay",
        "order_reviews_selected",
        "order_id",
        df_prev,
        reviews_sel_df,
        df,
        df["selected_review_id"].notna(),
        "1:1 (sau chọn review mới nhất)",
        time.perf_counter() - t0,
        "768 đơn không có review giữ has_review=False và review_score=NaN",
    )

    pd.DataFrame(join_logs).to_csv(out_tables_dir / "join_audit.csv", index=False, encoding="utf-8")

    # Missing-link flags & safe count normalization
    df["has_items"] = df["n_items"].notna() & (df["n_items"] > 0)
    df["has_payment_record"] = df["payment_count"].notna() & (df["payment_count"] > 0)
    df["has_review"] = df["selected_review_id"].notna()

    for int_col in [
        "n_items",
        "n_distinct_products",
        "n_distinct_sellers",
        "n_distinct_categories",
        "n_distinct_raw_categories",
        "valid_weight_item_count",
        "missing_weight_item_count",
        "zero_weight_item_count",
        "valid_volume_item_count",
        "missing_volume_item_count",
        "valid_distance_item_count",
        "missing_distance_item_count",
        "payment_count",
        "n_distinct_payment_types",
        "zero_payment_value_count",
        "zero_installment_count",
        "review_count",
    ]:
        df[int_col] = df[int_col].fillna(0).astype("int64")

    for bool_col in [
        "is_multi_seller",
        "is_multi_category",
        "is_multi_raw_category",
        "has_complete_weight",
        "has_complete_volume",
        "is_multi_payment_type",
        "has_voucher",
        "has_multi_review",
        "has_review_score_conflict",
        "has_review_binary_conflict",
        "review_time_tie_or_missing_flag",
        "has_review_comment",
    ]:
        df[bool_col] = df[bool_col].fillna(False).astype(bool)

    df["has_review_comment"] = df["has_review"] & df["has_review_comment"]

    # Order value vs payment discrepancy (audit only, never overwrite)
    df["order_items_total_amount"] = df["total_price"] + df["total_freight"]
    df["payment_vs_order_value_diff"] = np.where(
        df["has_items"] & df["has_payment_record"],
        df["total_payment_value"] - df["order_items_total_amount"],
        np.nan,
    )

    # Delivery metrics (Calendar Day) — TASK 02.12 & W03
    df["is_delivered"] = df["order_status"] == "delivered"
    df["is_canceled"] = df["order_status"] == "canceled"
    df["has_actual_delivery_date"] = df["order_delivered_customer_date"].notna()
    df["has_estimated_delivery_date"] = df["order_estimated_delivery_date"].notna()
    df["has_delivery_date_pair"] = df["has_actual_delivery_date"] & df["has_estimated_delivery_date"]

    delay_days = (
        df["order_delivered_customer_date"].dt.normalize()
        - df["order_estimated_delivery_date"].dt.normalize()
    ).dt.days
    df["delivery_delay_days"] = delay_days.astype("Int64")

    is_late_series = pd.Series(pd.NA, index=df.index, dtype="Int64")
    valid_delay_mask = df["delivery_delay_days"].notna()
    is_late_series.loc[valid_delay_mask] = (df.loc[valid_delay_mask, "delivery_delay_days"] > 0).astype("Int64")
    df["is_late"] = is_late_series

    df["late_days"] = pd.Series(pd.NA, index=df.index, dtype="Int64")
    df.loc[valid_delay_mask, "late_days"] = df.loc[valid_delay_mask, "delivery_delay_days"].clip(lower=0)

    df["early_days"] = pd.Series(pd.NA, index=df.index, dtype="Int64")
    df.loc[valid_delay_mask, "early_days"] = (-df.loc[valid_delay_mask, "delivery_delay_days"]).clip(lower=0)

    # Timestamp anomalies & Durations — TASK 02.13 & W02
    p = df["order_purchase_timestamp"]
    ap = df["order_approved_at"]
    ca = df["order_delivered_carrier_date"]
    cu = df["order_delivered_customer_date"]
    es = df["order_estimated_delivery_date"]

    df["approval_before_purchase"] = (ap.notna() & p.notna() & (ap < p)).astype(bool)
    df["carrier_before_approval"] = (ca.notna() & ap.notna() & (ca < ap)).astype(bool)
    df["carrier_before_purchase"] = (ca.notna() & p.notna() & (ca < p)).astype(bool)
    df["delivery_before_carrier"] = (cu.notna() & ca.notna() & (cu < ca)).astype(bool)
    df["delivery_before_purchase"] = (cu.notna() & p.notna() & (cu < p)).astype(bool)
    df["estimated_before_purchase"] = (es.notna() & p.notna() & (es < p)).astype(bool)
    df["shipping_limit_anomaly"] = (
        (df["min_shipping_limit_date"].notna() & (df["min_shipping_limit_date"] < p))
        | (df["max_shipping_limit_date"].notna() & (df["max_shipping_limit_date"] > pd.Timestamp("2019-12-31")))
    ).astype(bool)

    raw_approval_h = (ap - p).dt.total_seconds() / 3600.0
    raw_processing_h = (ca - p).dt.total_seconds() / 3600.0
    raw_transit_h = (cu - ca).dt.total_seconds() / 3600.0
    raw_total_h = (cu - p).dt.total_seconds() / 3600.0

    df["invalid_approval_duration"] = (raw_approval_h < 0).fillna(False).astype(bool)
    df["invalid_processing_duration"] = (raw_processing_h < 0).fillna(False).astype(bool)
    df["invalid_transit_duration"] = (raw_transit_h < 0).fillna(False).astype(bool)
    df["invalid_total_delivery_duration"] = (raw_total_h < 0).fillna(False).astype(bool)

    # Set negative durations to NaN in valid analysis columns (W02)
    df["approval_time_hours"] = np.where(df["invalid_approval_duration"], np.nan, raw_approval_h)
    df["processing_time_hours"] = np.where(df["invalid_processing_duration"], np.nan, raw_processing_h)
    df["transit_time_hours"] = np.where(df["invalid_transit_duration"], np.nan, raw_transit_h)
    df["total_delivery_time_hours"] = np.where(df["invalid_total_delivery_duration"], np.nan, raw_total_h)
    df["estimated_delivery_window_days"] = (es.dt.normalize() - p.dt.normalize()).dt.days.astype("Int64")

    # KPI Eligibility scopes
    df["eligible_for_delivery_kpi"] = (
        df["is_delivered"]
        & df["has_delivery_date_pair"]
        & (~df["delivery_before_purchase"])
        & (~df["delivery_before_carrier"])
    ).astype(bool)
    df["eligible_for_processing_kpi"] = (
        df["processing_time_hours"].notna() & (~df["carrier_before_purchase"])
    ).astype(bool)
    df["eligible_for_transit_kpi"] = (
        df["is_delivered"] & df["transit_time_hours"].notna() & (~df["delivery_before_carrier"])
    ).astype(bool)
    df["eligible_for_post_delivery_review_analysis"] = (
        df["eligible_for_delivery_kpi"] & df["has_review"]
    ).astype(bool)

    # Time coverage fields — TASK 02.15 & DECISION 04
    df["purchase_year"] = p.dt.year.astype("int64")
    df["purchase_month"] = p.dt.month.astype("int64")
    df["purchase_year_month"] = p.dt.to_period("M").astype("string")
    df["purchase_quarter"] = p.dt.to_period("Q").astype("string")
    df["purchase_day_of_week"] = p.dt.dayofweek.astype("int64")
    df["purchase_hour"] = p.dt.hour.astype("int64")

    tc_cfg = cfg["time_coverage"]
    stable_start = tc_cfg["dashboard_default_start_month"]
    stable_end = tc_cfg["dashboard_default_end_month"]
    boundary_months = set(tc_cfg["boundary_months"])
    low_thr = int(tc_cfg["low_sample_order_threshold"])

    month_counts = df.groupby("purchase_year_month").agg(
        tot=("order_id", "size"),
        kpi=("eligible_for_delivery_kpi", "sum"),
    )
    low_sample_months = set(
        month_counts[(month_counts["tot"] < low_thr) | (month_counts["kpi"] < low_thr)].index
    )

    df["is_stable_analysis_period"] = (
        (df["purchase_year_month"] >= stable_start) & (df["purchase_year_month"] <= stable_end)
    ).astype(bool)
    df["boundary_period_flag"] = df["purchase_year_month"].isin(boundary_months).astype(bool)
    df["low_sample_period_flag"] = df["purchase_year_month"].isin(low_sample_months).astype(bool)

    # Deterministic sort before saving
    df = df.sort_values(["order_purchase_timestamp", "order_id"]).reset_index(drop=True)
    assert len(df) == len(orders), "Final integrated dataset must match orders row count"
    assert df["order_id"].is_unique, "order_id must be unique in final integrated dataset"

    # Save primary interim dataset (Parquet + CSV)
    parquet_path = resolve_project_path(cfg["paths"]["clean_orders_parquet"])
    csv_path = resolve_project_path(cfg["paths"]["clean_orders_csv"])
    df.to_parquet(parquet_path, index=False)
    df.to_csv(csv_path, index=False, encoding="utf-8")

    # Generate supporting audit/reconciliation tables
    _write_delivery_and_anomaly_tables(df, raw_processing_h, raw_transit_h, out_tables_dir)
    _write_monthly_coverage_table(df, tc_cfg, out_tables_dir)
    _write_reconciliation_tables(
        orders, df, items_enriched_df, payments_agg_df, reviews_sel_df, raw_dir, out_tables_dir, cfg
    )

    add_cleaning_log(
        cleaning_logs,
        "CLN-DEL-01",
        "clean_orders",
        "delivery_delay_days, is_late, durations",
        "CALENDAR_DAY_DELAY & NEGATIVE_DURATION_NULLING",
        int(df["invalid_processing_duration"].sum() + df["invalid_transit_duration"].sum()),
        "Tính giao trễ theo ngày lịch (.dt.normalize()), giữ is_late=NaN khi thiếu ngày giao, đặt NaN cho thời lượng âm (W02, W03)",
        "Timestamp gốc có 166 processing âm, 23 transit âm, 1,292 edge-case cùng ngày",
        f"KPI đủ điều kiện: {int(df['eligible_for_delivery_kpi'].sum()):,} đơn; processing/transit âm đặt NaN",
        "Bảo toàn timestamp gốc, chống méo tỷ lệ trễ và chống âm thời lượng",
    )
    pd.DataFrame(cleaning_logs).to_csv(out_tables_dir / "cleaning_log.csv", index=False, encoding="utf-8")

    return df


def _write_delivery_and_anomaly_tables(
    df: pd.DataFrame,
    raw_processing_h: pd.Series,
    raw_transit_h: pd.Series,
    out_tables_dir: Any,
) -> None:
    # Delivery calendar day validation
    grp_a = df[df["has_delivery_date_pair"]]
    raw_ts_late_a = int((grp_a["order_delivered_customer_date"] > grp_a["order_estimated_delivery_date"]).sum())
    cal_late_a = int((grp_a["is_late"] == 1).sum())

    grp_b = df[df["eligible_for_delivery_kpi"]]
    raw_ts_late_b = int((grp_b["order_delivered_customer_date"] > grp_b["order_estimated_delivery_date"]).sum())
    cal_late_b = int((grp_b["is_late"] == 1).sum())

    grp_c = df[(~df["is_delivered"]) & df["has_actual_delivery_date"]]
    delivered_missing_date = int((df["is_delivered"] & (~df["has_actual_delivery_date"])).sum())

    cal_rows = [
        {
            "Population_Scope": "Group A: All orders with actual & estimated delivery dates",
            "Order_Count": len(grp_a),
            "Late_By_Raw_Timestamp": raw_ts_late_a,
            "Late_By_Calendar_Day": cal_late_a,
            "Same_Day_Diff_Hour_Edge_Cases": raw_ts_late_a - cal_late_a,
            "Calendar_Late_Rate": round(cal_late_a / len(grp_a), 6),
            "Notes": "Khớp kiểm chứng lại phát hiện TASK 01 (7,827 vs 6,535, chênh 1,292 đơn)",
        },
        {
            "Population_Scope": "Group B: Official KPI eligible (delivered + valid dates & timestamp order)",
            "Order_Count": len(grp_b),
            "Late_By_Raw_Timestamp": raw_ts_late_b,
            "Late_By_Calendar_Day": cal_late_b,
            "Same_Day_Diff_Hour_Edge_Cases": raw_ts_late_b - cal_late_b,
            "Calendar_Late_Rate": round(cal_late_b / len(grp_b), 6),
            "Notes": "Phạm vi khuyến nghị cho KPI giao trễ chính thức",
        },
        {
            "Population_Scope": "Group C: Non-delivered status with actual delivery date (e.g. canceled)",
            "Order_Count": len(grp_c),
            "Late_By_Raw_Timestamp": int((grp_c["order_delivered_customer_date"] > grp_c["order_estimated_delivery_date"]).sum()),
            "Late_By_Calendar_Day": int((grp_c["is_late"] == 1).sum()),
            "Same_Day_Diff_Hour_Edge_Cases": 0,
            "Calendar_Late_Rate": round(float((grp_c["is_late"] == 1).mean()), 6) if len(grp_c) > 0 else 0.0,
            "Notes": f"Gồm 6 đơn canceled có ngày giao; ngoài ra có {delivered_missing_date} đơn delivered thiếu ngày giao",
        },
    ]
    pd.DataFrame(cal_rows).to_csv(out_tables_dir / "delivery_calendar_day_validation.csv", index=False, encoding="utf-8")

    # Datetime anomaly summary
    anom_rows = [
        {"Anomaly_Flag": "approval_before_purchase", "Count": int(df["approval_before_purchase"].sum()), "Action": "Giữ timestamp gốc, đặt NaN ở approval_time_hours nếu < 0"},
        {"Anomaly_Flag": "carrier_before_approval", "Count": int(df["carrier_before_approval"].sum()), "Action": "Gắn cờ carrier_before_approval (lưu ý không tự xóa)"},
        {"Anomaly_Flag": "carrier_before_purchase", "Count": int(df["carrier_before_purchase"].sum()), "Action": f"Gắn cờ & đặt NaN processing_time_hours (min raw={round(float(raw_processing_h.min()), 2)}h)"},
        {"Anomaly_Flag": "delivery_before_carrier", "Count": int(df["delivery_before_carrier"].sum()), "Action": f"Gắn cờ & đặt NaN transit_time_hours (min raw={round(float(raw_transit_h.min()), 2)}h)"},
        {"Anomaly_Flag": "delivery_before_purchase", "Count": int(df["delivery_before_purchase"].sum()), "Action": "Gắn cờ & loại khỏi eligible_for_delivery_kpi"},
        {"Anomaly_Flag": "estimated_before_purchase", "Count": int(df["estimated_before_purchase"].sum()), "Action": "Gắn cờ"},
        {"Anomaly_Flag": "shipping_limit_anomaly", "Count": int(df["shipping_limit_anomaly"].sum()), "Action": "Gắn cờ các đơn có shipping_limit_date < purchase hoặc > 2019-12-31"},
    ]
    pd.DataFrame(anom_rows).to_csv(out_tables_dir / "datetime_anomaly_summary.csv", index=False, encoding="utf-8")


def _write_monthly_coverage_table(
    df: pd.DataFrame,
    tc_cfg: dict[str, Any],
    out_tables_dir: Any,
) -> None:
    all_months = pd.period_range(tc_cfg["full_start_month"], tc_cfg["full_end_month"], freq="M").astype(str)
    boundary_set = set(tc_cfg["boundary_months"])
    low_thr = int(tc_cfg["low_sample_order_threshold"])
    stable_start = tc_cfg["dashboard_default_start_month"]
    stable_end = tc_cfg["dashboard_default_end_month"]

    grp = df.groupby("purchase_year_month").agg(
        Total_Orders=("order_id", "size"),
        Delivered_Orders=("is_delivered", "sum"),
        Canceled_Orders=("is_canceled", "sum"),
        Orders_With_Review=("has_review", "sum"),
        Orders_With_Delivery_Date_Pair=("has_delivery_date_pair", "sum"),
        Eligible_Delivery_KPI_Orders=("eligible_for_delivery_kpi", "sum"),
    )

    rows = []
    for ym in all_months:
        if ym in grp.index:
            r = grp.loc[ym]
            tot = int(r["Total_Orders"])
            deliv = int(r["Delivered_Orders"])
            canc = int(r["Canceled_Orders"])
            rev = int(r["Orders_With_Review"])
            pair = int(r["Orders_With_Delivery_Date_Pair"])
            kpi = int(r["Eligible_Delivery_KPI_Orders"])
            del_cov = round(kpi / tot, 6) if tot > 0 else np.nan
            rev_cov = round(rev / tot, 6) if tot > 0 else np.nan
        else:
            tot = deliv = canc = rev = pair = kpi = 0
            del_cov = np.nan
            rev_cov = np.nan

        rows.append(
            {
                "Year_Month": ym,
                "Total_Orders": tot,
                "Delivered_Orders": deliv,
                "Canceled_Orders": canc,
                "Orders_With_Review": rev,
                "Orders_With_Delivery_Date_Pair": pair,
                "Eligible_Delivery_KPI_Orders": kpi,
                "Delivery_Data_Coverage": del_cov,
                "Review_Data_Coverage": rev_cov,
                "Boundary_Period_Flag": ym in boundary_set,
                "Low_Sample_Flag": (tot < low_thr) or (kpi < low_thr),
                "Stable_Period_Flag": (ym >= stable_start) and (ym <= stable_end),
            }
        )
    pd.DataFrame(rows).to_csv(out_tables_dir / "monthly_data_coverage.csv", index=False, encoding="utf-8")


def _write_reconciliation_tables(
    orders: pd.DataFrame,
    df: pd.DataFrame,
    items_enriched_df: pd.DataFrame,
    payments_agg_df: pd.DataFrame,
    reviews_sel_df: pd.DataFrame,
    raw_dir: Any,
    out_tables_dir: Any,
    cfg: dict[str, Any],
) -> None:
    tol = float(cfg["validation"]["float_tolerance"])
    raw_items = pd.read_csv(raw_dir / "olist_order_items_dataset.csv", usecols=["order_id", "price", "freight_value"])
    raw_pay = pd.read_csv(raw_dir / "olist_order_payments_dataset.csv", usecols=["order_id", "payment_value"])
    raw_rev = pd.read_csv(raw_dir / "olist_order_reviews_dataset.csv", usecols=["order_id", "review_id"])

    # Population reconciliation
    pop_rows = [
        {
            "Check": "Total order rows",
            "Source_Value": len(orders),
            "Integrated_Value": len(df),
            "Diff": len(df) - len(orders),
            "Status": "PASS" if len(df) == len(orders) else "FAIL",
        },
        {
            "Check": "Unique order_id count",
            "Source_Value": int(orders["order_id"].nunique()),
            "Integrated_Value": int(df["order_id"].nunique()),
            "Diff": int(df["order_id"].nunique() - orders["order_id"].nunique()),
            "Status": "PASS" if set(orders["order_id"]) == set(df["order_id"]) else "FAIL",
        },
        {
            "Check": "Delivered orders count",
            "Source_Value": int((orders["order_status"] == "delivered").sum()),
            "Integrated_Value": int(df["is_delivered"].sum()),
            "Diff": int(df["is_delivered"].sum() - (orders["order_status"] == "delivered").sum()),
            "Status": "PASS" if df["is_delivered"].sum() == (orders["order_status"] == "delivered").sum() else "FAIL",
        },
        {
            "Check": "Canceled orders count",
            "Source_Value": int((orders["order_status"] == "canceled").sum()),
            "Integrated_Value": int(df["is_canceled"].sum()),
            "Diff": int(df["is_canceled"].sum() - (orders["order_status"] == "canceled").sum()),
            "Status": "PASS" if df["is_canceled"].sum() == (orders["order_status"] == "canceled").sum() else "FAIL",
        },
        {
            "Check": "Orders with >=1 item",
            "Source_Value": int(raw_items["order_id"].nunique()),
            "Integrated_Value": int(df["has_items"].sum()),
            "Diff": int(df["has_items"].sum() - raw_items["order_id"].nunique()),
            "Status": "PASS" if df["has_items"].sum() == raw_items["order_id"].nunique() else "FAIL",
        },
        {
            "Check": "Orders with >=1 payment",
            "Source_Value": int(raw_pay["order_id"].nunique()),
            "Integrated_Value": int(df["has_payment_record"].sum()),
            "Diff": int(df["has_payment_record"].sum() - raw_pay["order_id"].nunique()),
            "Status": "PASS" if df["has_payment_record"].sum() == raw_pay["order_id"].nunique() else "FAIL",
        },
        {
            "Check": "Orders with >=1 review",
            "Source_Value": int(raw_rev["order_id"].nunique()),
            "Integrated_Value": int(df["has_review"].sum()),
            "Diff": int(df["has_review"].sum() - raw_rev["order_id"].nunique()),
            "Status": "PASS" if df["has_review"].sum() == raw_rev["order_id"].nunique() else "FAIL",
        },
    ]
    pd.DataFrame(pop_rows).to_csv(out_tables_dir / "order_population_reconciliation.csv", index=False, encoding="utf-8")

    # Numerical reconciliation
    src_price = float(raw_items["price"].sum())
    int_price = float(df["total_price"].sum())
    src_freight = float(raw_items["freight_value"].sum())
    int_freight = float(df["total_freight"].sum())
    src_pay = float(raw_pay["payment_value"].sum())
    int_pay = float(df["total_payment_value"].sum())

    num_rows = [
        {"Metric": "Total order_items count (sum n_items)", "Source_Value": len(raw_items), "Integrated_Value": int(df["n_items"].sum()), "Abs_Diff": abs(int(df["n_items"].sum()) - len(raw_items)), "Tolerance": 0, "Status": "PASS" if int(df["n_items"].sum()) == len(raw_items) else "FAIL"},
        {"Metric": "Enriched order_items row count", "Source_Value": len(raw_items), "Integrated_Value": len(items_enriched_df), "Abs_Diff": abs(len(items_enriched_df) - len(raw_items)), "Tolerance": 0, "Status": "PASS" if len(items_enriched_df) == len(raw_items) else "FAIL"},
        {"Metric": "Total price (BRL)", "Source_Value": round(src_price, 4), "Integrated_Value": round(int_price, 4), "Abs_Diff": round(abs(int_price - src_price), 6), "Tolerance": tol, "Status": "PASS" if abs(int_price - src_price) <= tol else "FAIL"},
        {"Metric": "Total freight_value (BRL)", "Source_Value": round(src_freight, 4), "Integrated_Value": round(int_freight, 4), "Abs_Diff": round(abs(int_freight - src_freight), 6), "Tolerance": tol, "Status": "PASS" if abs(int_freight - src_freight) <= tol else "FAIL"},
        {"Metric": "Total payment_count", "Source_Value": len(raw_pay), "Integrated_Value": int(df["payment_count"].sum()), "Abs_Diff": abs(int(df["payment_count"].sum()) - len(raw_pay)), "Tolerance": 0, "Status": "PASS" if int(df["payment_count"].sum()) == len(raw_pay) else "FAIL"},
        {"Metric": "Total payment_value (BRL)", "Source_Value": round(src_pay, 4), "Integrated_Value": round(int_pay, 4), "Abs_Diff": round(abs(int_pay - src_pay), 6), "Tolerance": tol, "Status": "PASS" if abs(int_pay - src_pay) <= tol else "FAIL"},
        {"Metric": "Total review_count", "Source_Value": len(raw_rev), "Integrated_Value": int(df["review_count"].sum()), "Abs_Diff": abs(int(df["review_count"].sum()) - len(raw_rev)), "Tolerance": 0, "Status": "PASS" if int(df["review_count"].sum()) == len(raw_rev) else "FAIL"},
    ]
    pd.DataFrame(num_rows).to_csv(out_tables_dir / "numerical_reconciliation.csv", index=False, encoding="utf-8")

    # Data quality before/after summary
    qa_rows = [
        {"Dimension": "Order grain uniqueness", "Before": "99,441 orders across 9 fragmented tables (risk of N:M explosion)", "After": f"{len(df):,} rows, {df['order_id'].nunique():,} unique order_id (0 duplicates)"},
        {"Dimension": "Geolocation ZIP uniqueness", "Before": "1,000,163 rows, 261,831 exact dups, 31 out-of-Brazil coords", "After": "19,015 unique ZIPs, deduplicated median coordinates, out-of-Brazil excluded"},
        {"Dimension": "Multi-review orders", "Before": "99,224 rows, 547 multi-review orders, 96 binary conflicts", "After": "98,673 unique reviewed orders (latest selected) + conflict flags preserved"},
        {"Dimension": "Delivery delay edge-case", "Before": "7,827 raw timestamp late vs 6,535 calendar-day late (1,292 error)", "After": "Normalized calendar-day delay + missing preserved as NaN (W03)"},
        {"Dimension": "Negative durations", "Before": "166 negative processing, 23 negative transit", "After": "Flagged and set to NaN in valid analysis columns (W02)"},
    ]
    pd.DataFrame(qa_rows).to_csv(out_tables_dir / "data_quality_before_after.csv", index=False, encoding="utf-8")

    # Integrated dataset profile
    prof_rows = []
    for col in df.columns:
        s = df[col]
        miss = int(s.isna().sum())
        prof_rows.append(
            {
                "Column_Name": col,
                "Dtype": str(s.dtype),
                "Non_Null_Count": int(s.notna().sum()),
                "Missing_Count": miss,
                "Missing_Rate": round(miss / len(df), 6),
                "Unique_Count": int(s.nunique(dropna=True)),
            }
        )
    pd.DataFrame(prof_rows).to_csv(out_tables_dir / "integrated_dataset_profile.csv", index=False, encoding="utf-8")
