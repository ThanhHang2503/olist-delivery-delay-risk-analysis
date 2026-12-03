"""Target proxy feasibility and delivery delay availability audit for TASK 01.7 & 01.8."""

from __future__ import annotations

import gc
import logging
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.utils.config_loader import load_all_configs
from src.utils.paths import resolve_project_path

LOGGER = logging.getLogger(__name__)


def run_target_and_delivery_audit(
    audit_tables_dir: Path | None = None,
    audit_figs_dir: Path | None = None,
) -> dict[str, Any]:
    """Audit review_score target feasibility and delivery delay timestamp availability."""
    configs = load_all_configs()
    raw_dir = resolve_project_path(configs["project"]["dataset"]["raw_data_path"])
    audit_tables_dir = audit_tables_dir or (resolve_project_path(configs["project"]["paths"]["tables_dir"]) / "data_audit")
    audit_figs_dir = audit_figs_dir or (resolve_project_path(configs["project"]["paths"]["figures_dir"]) / "data_audit")
    audit_tables_dir.mkdir(parents=True, exist_ok=True)
    audit_figs_dir.mkdir(parents=True, exist_ok=True)

    orders = pd.read_csv(
        raw_dir / "olist_orders_dataset.csv",
        usecols=[
            "order_id",
            "order_status",
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
    )
    reviews = pd.read_csv(
        raw_dir / "olist_order_reviews_dataset.csv",
        usecols=[
            "review_id",
            "order_id",
            "review_score",
            "review_creation_date",
            "review_answer_timestamp",
        ],
    )

    total_orders = int(len(orders))
    total_review_rows = int(len(reviews))

    # 1. Review score profile (record level)
    reviews["is_valid_score"] = reviews["review_score"].isin([1, 2, 3, 4, 5])
    reviews["review_creation_dt"] = pd.to_datetime(reviews["review_creation_date"], errors="coerce")
    reviews["review_answer_dt"] = pd.to_datetime(reviews["review_answer_timestamp"], errors="coerce")

    score_counts = reviews["review_score"].value_counts(dropna=False).sort_index()
    review_score_rows = []
    for score_val, cnt in score_counts.items():
        cnt_i = int(cnt)
        review_score_rows.append(
            {
                "review_score": "MISSING" if pd.isna(score_val) else int(score_val),
                "Review_Row_Count": cnt_i,
                "Review_Row_Rate": round(cnt_i / total_review_rows, 6),
                "Target_Class_Proxy": "Positive (<=2)" if (pd.notna(score_val) and int(score_val) <= 2) else ("Negative (>2)" if pd.notna(score_val) else "Unlabeled"),
            }
        )
    pd.DataFrame(review_score_rows).to_csv(audit_tables_dir / "review_score_profile.csv", index=False, encoding="utf-8")

    # 2. Review multiplicity per order_id
    rev_grp = (
        reviews.groupby("order_id", dropna=False)
        .agg(
            review_count=("review_id", "size"),
            distinct_review_ids=("review_id", "nunique"),
            min_score=("review_score", "min"),
            max_score=("review_score", "max"),
            first_creation=("review_creation_dt", "min"),
            last_creation=("review_creation_dt", "max"),
            first_answer=("review_answer_dt", "min"),
            last_answer=("review_answer_dt", "max"),
        )
        .reset_index()
    )
    rev_grp["has_score_conflict"] = rev_grp["min_score"] != rev_grp["max_score"]
    rev_grp["has_binary_target_conflict"] = (rev_grp["min_score"] <= 2) & (rev_grp["max_score"] > 2)

    orders_with_review = int(len(rev_grp))
    orders_without_review = int(total_orders - orders[orders["order_id"].isin(rev_grp["order_id"])].shape[0])
    multi_rev = rev_grp[rev_grp["review_count"] > 1]
    multi_rev_orders = int(len(multi_rev))
    multi_rev_rows = int(multi_rev["review_count"].sum())
    identical_score_multi = int((~multi_rev["has_score_conflict"]).sum())
    conflicting_score_multi = int(multi_rev["has_score_conflict"].sum())
    binary_conflict_multi = int(multi_rev["has_binary_target_conflict"].sum())

    multiplicity_summary = [
        {"Metric": "Total review rows", "Value": total_review_rows, "Notes": "Số dòng trong olist_order_reviews_dataset.csv"},
        {"Metric": "Distinct review_id", "Value": int(reviews["review_id"].nunique()), "Notes": "Số review_id duy nhất"},
        {"Metric": "Distinct order_id in reviews", "Value": orders_with_review, "Notes": "Số đơn hàng có ít nhất 1 đánh giá"},
        {"Metric": "Orders without any review", "Value": orders_without_review, "Notes": "Số đơn trong olist_orders_dataset không có bản ghi đánh giá"},
        {"Metric": "Orders with exactly 1 review", "Value": int((rev_grp["review_count"] == 1).sum()), "Notes": "Không có xung đột đa bản ghi"},
        {"Metric": "Orders with >1 review", "Value": multi_rev_orders, "Notes": f"Chiếm {multi_rev_rows} dòng review"},
        {"Metric": "Multi-review orders with identical review_score", "Value": identical_score_multi, "Notes": "Nhiều bản ghi nhưng cùng điểm số"},
        {"Metric": "Multi-review orders with conflicting review_score", "Value": conflicting_score_multi, "Notes": "Điểm số khác nhau giữa các lần đánh giá"},
        {"Metric": "Multi-review orders with binary target conflict (<=2 vs >2)", "Value": binary_conflict_multi, "Notes": "Xung đột trực tiếp đến nhãn nhị phân review_score <= 2"},
    ]
    pd.DataFrame(multiplicity_summary).to_csv(audit_tables_dir / "review_multiplicity.csv", index=False, encoding="utf-8")

    # 3. Target feasibility (both record-level and preliminary order-level statistics)
    rev_sorted_latest = reviews.sort_values(["review_creation_dt", "review_answer_dt", "review_id"]).drop_duplicates(
        subset=["order_id"], keep="last"
    )
    rev_sorted_earliest = reviews.sort_values(["review_creation_dt", "review_answer_dt", "review_id"]).drop_duplicates(
        subset=["order_id"], keep="first"
    )

    pos_record = int((reviews["review_score"] <= 2).sum())
    neg_record = int((reviews["review_score"] > 2).sum())

    pos_latest = int((rev_sorted_latest["review_score"] <= 2).sum())
    neg_latest = int((rev_sorted_latest["review_score"] > 2).sum())

    pos_earliest = int((rev_sorted_earliest["review_score"] <= 2).sum())
    neg_earliest = int((rev_sorted_earliest["review_score"] > 2).sum())

    # Check bias across canceled / missing review
    orders_rev_flag = orders[["order_id", "order_status"]].copy()
    orders_rev_flag["has_review"] = orders_rev_flag["order_id"].isin(rev_grp["order_id"])
    canceled_total = int((orders_rev_flag["order_status"] == "canceled").sum())
    canceled_with_rev = int(((orders_rev_flag["order_status"] == "canceled") & orders_rev_flag["has_review"]).sum())
    delivered_total = int((orders_rev_flag["order_status"] == "delivered").sum())
    delivered_without_rev = int(((orders_rev_flag["order_status"] == "delivered") & (~orders_rev_flag["has_review"])).sum())

    target_feasibility_rows = [
        {
            "Scope_Level": "Record-level (all review rows)",
            "Total_Count": total_review_rows,
            "Positive_Count_le_2": pos_record,
            "Negative_Count_gt_2": neg_record,
            "Positive_Rate": round(pos_record / total_review_rows, 6),
            "Unlabeled_Orders": orders_without_review,
            "Notes": "Thống kê thô cấp bản ghi review (không dùng làm tỷ lệ target cấp order_id chính thức).",
        },
        {
            "Scope_Level": "Order-level preliminary (keep latest review)",
            "Total_Count": orders_with_review,
            "Positive_Count_le_2": pos_latest,
            "Negative_Count_gt_2": neg_latest,
            "Positive_Rate": round(pos_latest / orders_with_review, 6),
            "Unlabeled_Orders": orders_without_review,
            "Notes": "Thống kê sơ bộ cấp order_id nếu giữ bản ghi đánh giá mới nhất.",
        },
        {
            "Scope_Level": "Order-level preliminary (keep earliest review)",
            "Total_Count": orders_with_review,
            "Positive_Count_le_2": pos_earliest,
            "Negative_Count_gt_2": neg_earliest,
            "Positive_Rate": round(pos_earliest / orders_with_review, 6),
            "Unlabeled_Orders": orders_without_review,
            "Notes": "Thống kê sơ bộ cấp order_id nếu giữ bản ghi đánh giá đầu tiên.",
        },
    ]
    pd.DataFrame(target_feasibility_rows).to_csv(audit_tables_dir / "target_feasibility.csv", index=False, encoding="utf-8")

    # 4. Delivery data availability & monthly coverage (TASK 01.8)
    ts_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for col in ts_cols:
        orders[col] = pd.to_datetime(orders[col], errors="coerce")

    orders["purchase_month"] = orders["order_purchase_timestamp"].dt.to_period("M").astype(str)
    orders["has_actual_and_est_delivery"] = (
        orders["order_delivered_customer_date"].notna() & orders["order_estimated_delivery_date"].notna()
    )
    orders["has_processing_timestamps"] = (
        orders["order_purchase_timestamp"].notna() & orders["order_delivered_carrier_date"].notna()
    )
    orders["has_transit_timestamps"] = (
        orders["order_delivered_carrier_date"].notna() & orders["order_delivered_customer_date"].notna()
    )

    monthly_cov = (
        orders.groupby("purchase_month", dropna=False)
        .agg(
            Total_Orders=("order_id", "size"),
            Delivered_Orders=("order_status", lambda s: int((s == "delivered").sum())),
            Canceled_Orders=("order_status", lambda s: int((s == "canceled").sum())),
            Has_Approved_At=("order_approved_at", lambda s: int(s.notna().sum())),
            Has_Carrier_Date=("order_delivered_carrier_date", lambda s: int(s.notna().sum())),
            Has_Actual_Customer_Delivery=("order_delivered_customer_date", lambda s: int(s.notna().sum())),
            Has_Estimated_Delivery=("order_estimated_delivery_date", lambda s: int(s.notna().sum())),
            Can_Compute_Delay=("has_actual_and_est_delivery", "sum"),
            Can_Compute_Processing=("has_processing_timestamps", "sum"),
            Can_Compute_Transit=("has_transit_timestamps", "sum"),
        )
        .reset_index()
        .sort_values("purchase_month")
    )
    monthly_cov["Delay_Calculable_Rate"] = (monthly_cov["Can_Compute_Delay"] / monthly_cov["Total_Orders"]).round(6)
    monthly_cov.to_csv(audit_tables_dir / "delivery_data_availability.csv", index=False, encoding="utf-8")

    # Summary numbers for delay edge cases (calendar date vs timestamp)
    both_del = orders[orders["has_actual_and_est_delivery"]].copy()
    same_day_diff_hour = int(
        (
            (both_del["order_delivered_customer_date"].dt.normalize() == both_del["order_estimated_delivery_date"].dt.normalize())
            & (both_del["order_delivered_customer_date"] > both_del["order_estimated_delivery_date"])
        ).sum()
    )
    late_by_calendar_day = int(
        (both_del["order_delivered_customer_date"].dt.normalize() > both_del["order_estimated_delivery_date"].dt.normalize()).sum()
    )
    late_by_raw_ts = int(
        (both_del["order_delivered_customer_date"] > both_del["order_estimated_delivery_date"]).sum()
    )

    # Quality audit visual (missing values & order status / review score)
    _render_audit_figures(audit_figs_dir, orders, reviews, monthly_cov)

    summary = {
        "total_orders": total_orders,
        "total_review_rows": total_review_rows,
        "orders_with_review": orders_with_review,
        "orders_without_review": orders_without_review,
        "multi_review_orders": multi_rev_orders,
        "conflicting_score_multi": conflicting_score_multi,
        "binary_conflict_multi": binary_conflict_multi,
        "canceled_total": canceled_total,
        "canceled_with_rev": canceled_with_rev,
        "delivered_total": delivered_total,
        "delivered_without_rev": delivered_without_rev,
        "target_feasibility_rows": target_feasibility_rows,
        "orders_delay_calculable": int(orders["has_actual_and_est_delivery"].sum()),
        "orders_delay_not_calculable": int((~orders["has_actual_and_est_delivery"]).sum()),
        "orders_processing_calculable": int(orders["has_processing_timestamps"].sum()),
        "orders_transit_calculable": int(orders["has_transit_timestamps"].sum()),
        "same_day_diff_hour_edge_cases": same_day_diff_hour,
        "late_by_calendar_day": late_by_calendar_day,
        "late_by_raw_ts": late_by_raw_ts,
        "min_purchase_ts": str(orders["order_purchase_timestamp"].min()),
        "max_purchase_ts": str(orders["order_purchase_timestamp"].max()),
        "monthly_coverage_months": int(len(monthly_cov)),
    }

    del orders, reviews, rev_grp, both_del
    gc.collect()
    return summary


def _render_audit_figures(
    audit_figs_dir: Any,
    orders: pd.DataFrame,
    reviews: pd.DataFrame,
    monthly_cov: pd.DataFrame,
) -> None:
    """Create concise data quality audit visuals (not TASK 03 EDA)."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), dpi=150)

    # Panel 1: Order status distribution
    status_counts = orders["order_status"].value_counts()
    axes[0].barh(status_counts.index[::-1], status_counts.values[::-1], color="#2b6cb0")
    axes[0].set_title("Phân bố trạng thái đơn hàng (order_status)")
    axes[0].set_xlabel("Số lượng đơn hàng")
    for idx, val in enumerate(status_counts.values[::-1]):
        axes[0].text(val + 500, idx, f"{val:,}", va="center", fontsize=8)

    # Panel 2: Review score distribution
    score_counts = reviews["review_score"].value_counts().sort_index()
    colors = ["#c53030" if s <= 2 else "#2f855a" for s in score_counts.index]
    axes[1].bar([str(s) for s in score_counts.index], score_counts.values, color=colors)
    axes[1].set_title("Phân bố điểm đánh giá (review_score) — Đỏ: <= 2")
    axes[1].set_xlabel("review_score")
    axes[1].set_ylabel("Số bản ghi đánh giá")
    for idx, val in enumerate(score_counts.values):
        axes[1].text(idx, val + 600, f"{val:,}", ha="center", fontsize=8)

    plt.tight_layout()
    plt.savefig(audit_figs_dir / "order_status_and_review_audit.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    # Monthly completeness chart
    fig2, ax2 = plt.subplots(figsize=(13, 4.5), dpi=150)
    ax2.bar(monthly_cov["purchase_month"], monthly_cov["Total_Orders"], color="#cbd5e0", label="Tổng đơn hàng")
    ax2.bar(
        monthly_cov["purchase_month"],
        monthly_cov["Can_Compute_Delay"],
        color="#2b6cb0",
        label="Đủ ngày giao thực tế & dự kiến",
    )
    ax2.set_title("Độ bao phủ dữ liệu đặt hàng và xác định giao trễ theo tháng")
    ax2.set_ylabel("Số đơn hàng")
    ax2.tick_params(axis="x", rotation=60, labelsize=8)
    ax2.legend()
    plt.tight_layout()
    plt.savefig(audit_figs_dir / "delivery_availability_by_month.png", dpi=150, bbox_inches="tight")
    plt.close(fig2)
