"""KPI Registry and denominator-safe KPI calculations for TASK 03 and Streamlit."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd

from src.utils.paths import resolve_project_path


def wilson_ci(successes: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Compute exact 95% Wilson score confidence interval; returns (nan, nan) when n == 0."""
    if n <= 0:
        return (np.nan, np.nan)
    p = successes / n
    denom = 1.0 + (z ** 2) / n
    center = (p + (z ** 2) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z ** 2) / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def compute_kpis(df: pd.DataFrame) -> dict[str, Any]:
    """Compute comprehensive denominator-safe KPIs from a clean_orders dataframe slice."""
    n_all = int(len(df))
    n_delivered = int(df["is_delivered"].sum()) if n_all > 0 else 0
    n_canceled = int(df["is_canceled"].sum()) if n_all > 0 else 0

    kpi_df = df[df["eligible_for_delivery_kpi"]]
    n_kpi = int(len(kpi_df))
    n_late = int((kpi_df["is_late"] == 1).sum()) if n_kpi > 0 else 0
    n_on_time_exact = int((kpi_df["delivery_delay_days"] == 0).sum()) if n_kpi > 0 else 0
    n_early = int((kpi_df["delivery_delay_days"] < 0).sum()) if n_kpi > 0 else 0

    late_only = kpi_df[kpi_df["is_late"] == 1]["late_days"].dropna()
    proc_df = df[df["eligible_for_processing_kpi"]]["processing_time_hours"].dropna()
    trans_df = df[df["eligible_for_transit_kpi"]]["transit_time_hours"].dropna()
    tot_del_df = kpi_df["total_delivery_time_hours"].dropna()
    est_win_df = df["estimated_delivery_window_days"].dropna()

    rev_df = df[df["has_review"]]
    n_rev = int(len(rev_df))
    n_low_rev = int((rev_df["review_score"] <= 2).sum()) if n_rev > 0 else 0

    del_rev_df = df[df["eligible_for_delivery_kpi"] & df["has_review"]]
    late_rev = del_rev_df[del_rev_df["is_late"] == 1]
    not_late_rev = del_rev_df[del_rev_df["is_late"] == 0]

    late_low_rate = float((late_rev["review_score"] <= 2).mean()) if len(late_rev) > 0 else np.nan
    not_late_low_rate = float((not_late_rev["review_score"] <= 2).mean()) if len(not_late_rev) > 0 else np.nan
    low_rev_diff_pp = (
        (late_low_rate - not_late_low_rate) * 100.0
        if (pd.notna(late_low_rate) and pd.notna(not_late_low_rate))
        else np.nan
    )

    items_df = df[df["has_items"]]
    total_price = float(items_df["total_price"].sum()) if len(items_df) > 0 else np.nan
    total_freight = float(items_df["total_freight"].sum()) if len(items_df) > 0 else np.nan
    freight_ratio = (
        (total_freight / total_price)
        if (pd.notna(total_price) and total_price > 0)
        else np.nan
    )

    pay_df = df[df["has_payment_record"]]
    total_payment = float(pay_df["total_payment_value"].sum()) if len(pay_df) > 0 else np.nan
    avg_order_value = float(items_df["total_price"].mean()) if len(items_df) > 0 else np.nan

    dist_series = df["primary_seller_distance_km"].dropna()

    late_ci = wilson_ci(n_late, n_kpi)
    low_rev_ci = wilson_ci(n_low_rev, n_rev)

    return {
        "total_orders": n_all,
        "delivered_orders": n_delivered,
        "canceled_orders": n_canceled,
        "canceled_rate": (n_canceled / n_all) if n_all > 0 else np.nan,
        "eligible_delivery_kpi_orders": n_kpi,
        "late_orders": n_late,
        "late_rate": (n_late / n_kpi) if n_kpi > 0 else np.nan,
        "late_rate_ci_low": late_ci[0],
        "late_rate_ci_high": late_ci[1],
        "on_time_exact_orders": n_on_time_exact,
        "early_orders": n_early,
        "avg_late_days_among_late": float(late_only.mean()) if len(late_only) > 0 else np.nan,
        "median_late_days_among_late": float(late_only.median()) if len(late_only) > 0 else np.nan,
        "p90_late_days_among_late": float(late_only.quantile(0.90)) if len(late_only) > 0 else np.nan,
        "p95_late_days_among_late": float(late_only.quantile(0.95)) if len(late_only) > 0 else np.nan,
        "median_processing_hours": float(proc_df.median()) if len(proc_df) > 0 else np.nan,
        "median_transit_hours": float(trans_df.median()) if len(trans_df) > 0 else np.nan,
        "median_total_delivery_hours": float(tot_del_df.median()) if len(tot_del_df) > 0 else np.nan,
        "median_estimated_window_days": float(est_win_df.median()) if len(est_win_df) > 0 else np.nan,
        "total_item_price_brl": total_price,
        "total_freight_brl": total_freight,
        "total_recorded_payment_brl": total_payment,
        "avg_order_value_brl": avg_order_value,
        "freight_to_price_ratio": freight_ratio,
        "reviewed_orders": n_rev,
        "review_coverage_rate": (n_rev / n_all) if n_all > 0 else np.nan,
        "avg_review_score": float(rev_df["review_score"].mean()) if n_rev > 0 else np.nan,
        "low_review_orders": n_low_rev,
        "low_review_rate": (n_low_rev / n_rev) if n_rev > 0 else np.nan,
        "low_review_rate_ci_low": low_rev_ci[0],
        "low_review_rate_ci_high": low_rev_ci[1],
        "low_review_rate_late": late_low_rate,
        "low_review_rate_not_late": not_late_low_rate,
        "low_review_rate_diff_pp": low_rev_diff_pp,
        "active_primary_sellers": int(df["primary_seller_id"].dropna().nunique()),
        "active_primary_categories": int(df["primary_category_english"].dropna().nunique()),
        "median_primary_distance_km": float(dist_series.median()) if len(dist_series) > 0 else np.nan,
    }


def build_kpi_registry() -> pd.DataFrame:
    """Create and persist data/metadata/kpi_registry.csv with 14 standardized fields."""
    rows = [
        ("KPI-01", "Tổng số đơn hàng", "Tổng số order_id duy nhất trong phạm vi lọc", "count(order_id)", "count(order_id)", "1", "POP_ALL_ORDERS", "order_id", "order_purchase_timestamp", "Orders", "Không thiếu order_id", "Áp dụng bộ lọc người dùng", "Bao gồm cả đơn hủy/chưa giao", "order_id"),
        ("KPI-02", "Tổng số đơn delivered", "Số đơn có trạng thái cuối delivered", "count(order_status == 'delivered')", "is_delivered", "1", "POP_DELIVERED", "order_id", "order_purchase_timestamp", "Orders", "Không thiếu order_status", "order_status == 'delivered'", "Gồm 8 đơn thiếu ngày giao thực tế", "order_status, is_delivered"),
        ("KPI-03", "Tổng số đơn canceled", "Số đơn có trạng thái cuối canceled", "count(order_status == 'canceled')", "is_canceled", "1", "POP_CANCELED", "order_id", "order_purchase_timestamp", "Orders", "Không thiếu order_status", "order_status == 'canceled'", "Không gộp thành hoàn trả thực tế", "order_status, is_canceled"),
        ("KPI-04", "Tỷ lệ đơn bị hủy", "Tỷ trọng đơn hủy trên tổng đơn đặt hàng", "canceled_orders / total_orders", "is_canceled", "total_orders", "POP_ALL_ORDERS", "order_id", "order_purchase_timestamp", "Ratio", "Nếu mẫu số=0 -> NaN", "Theo bộ lọc", "Phản ánh trạng thái cuối", "is_canceled, order_id"),
        ("KPI-05", "Tổng đơn đủ điều kiện KPI giao hàng", "Số đơn delivered có đủ cặp ngày giao và thứ tự thời gian hợp lệ", "count(eligible_for_delivery_kpi)", "eligible_for_delivery_kpi", "1", "POP_DELIVERY_KPI", "order_id", "order_purchase_timestamp", "Orders", "Loại đơn thiếu ngày giao & timestamp âm", "eligible_for_delivery_kpi == True", "Không dùng làm tập train ML", "eligible_for_delivery_kpi"),
        ("KPI-06", "Số đơn giao trễ", "Số đơn đủ điều kiện KPI có ngày giao thực tế sau ngày dự kiến (theo ngày lịch)", "sum(is_late == 1)", "is_late == 1", "1", "POP_DELIVERY_KPI", "order_id", "order_purchase_timestamp", "Orders", "Đơn thiếu ngày giao giữ NA (W03)", "eligible_for_delivery_kpi == True", "Phụ thuộc độ chính xác mốc dự kiến Olist", "is_late, delivery_delay_days"),
        ("KPI-07", "Tỷ lệ giao trễ", "Tỷ lệ đơn giao trễ trong tập đủ điều kiện KPI giao hàng", "late_orders / eligible_delivery_kpi_orders", "sum(is_late == 1)", "count(eligible_for_delivery_kpi)", "POP_DELIVERY_KPI", "order_id", "order_purchase_timestamp", "Ratio", "Mẫu số=0 -> NaN (không hiển thị 0%)", "Tính lại tử/mẫu khi lọc", "Không chia cho tổng 99,441 đơn", "is_late, eligible_for_delivery_kpi"),
        ("KPI-08", "Số đơn giao đúng ngày", "Số đơn đủ điều kiện có delivery_delay_days == 0", "sum(delivery_delay_days == 0)", "delivery_delay_days == 0", "1", "POP_DELIVERY_KPI", "order_id", "order_purchase_timestamp", "Orders", "Theo ngày lịch (.dt.normalize())", "eligible_for_delivery_kpi == True", "Đã loại trừ sai số khác giờ trong ngày", "delivery_delay_days"),
        ("KPI-09", "Số đơn giao sớm", "Số đơn đủ điều kiện có delivery_delay_days < 0", "sum(delivery_delay_days < 0)", "delivery_delay_days < 0", "1", "POP_DELIVERY_KPI", "order_id", "order_purchase_timestamp", "Orders", "Theo ngày lịch", "eligible_for_delivery_kpi == True", "Không đồng nghĩa trải nghiệm tốt tuyệt đối", "delivery_delay_days"),
        ("KPI-10", "Số ngày trễ trung bình (trên đơn trễ)", "Trung bình số ngày trễ của các đơn bị giao trễ", "mean(late_days | is_late == 1)", "sum(late_days)", "count(is_late == 1)", "POP_DELIVERY_KPI", "order_id", "order_purchase_timestamp", "Days", "Chỉ tính trên đơn giao trễ", "eligible_for_delivery_kpi & is_late==1", "Nhạy với đuôi dài phân phối", "late_days, is_late"),
        ("KPI-11", "Trung vị số ngày trễ (trên đơn trễ)", "Median số ngày trễ của các đơn giao trễ", "median(late_days | is_late == 1)", "median(late_days)", "count(is_late == 1)", "POP_DELIVERY_KPI", "order_id", "order_purchase_timestamp", "Days", "Chỉ tính trên đơn giao trễ", "eligible_for_delivery_kpi & is_late==1", "Ít nhạy với ngoại lai", "late_days"),
        ("KPI-12", "P90 & P95 số ngày trễ (trên đơn trễ)", "Phân vị 90 và 95 số ngày giao trễ", "quantile(late_days, [0.90, 0.95])", "quantile", "count(is_late == 1)", "POP_DELIVERY_KPI", "order_id", "order_purchase_timestamp", "Days", "Chỉ tính trên đơn giao trễ", "eligible_for_delivery_kpi & is_late==1", "Đo mức độ trễ nghiêm trọng", "late_days"),
        ("KPI-13", "Thời gian xử lý đơn hàng", "Trung vị thời gian từ đặt đơn đến bàn giao vận chuyển", "median(processing_time_hours)", "median", "count(eligible_for_processing_kpi)", "POP_PROCESSING_KPI", "order_id", "order_purchase_timestamp", "Hours", "Thời lượng âm đặt NaN (W02)", "eligible_for_processing_kpi == True", "Gộp cả bước duyệt thanh toán và chuẩn bị hàng", "processing_time_hours"),
        ("KPI-14", "Thời gian vận chuyển", "Trung vị thời gian từ bàn giao vận chuyển đến giao cho khách", "median(transit_time_hours)", "median", "count(eligible_for_transit_kpi)", "POP_TRANSIT_KPI", "order_id", "order_purchase_timestamp", "Hours", "Thời lượng âm đặt NaN (W02)", "eligible_for_transit_kpi == True", "Không tách được trung chuyển nội bộ của hãng", "transit_time_hours"),
        ("KPI-15", "Tổng thời gian giao hàng", "Trung vị thời gian từ đặt đơn đến khi khách nhận hàng", "median(total_delivery_time_hours)", "median", "count(eligible_for_delivery_kpi)", "POP_DELIVERY_KPI", "order_id", "order_purchase_timestamp", "Hours", "Thời lượng âm đặt NaN", "eligible_for_delivery_kpi == True", "Bằng processing + transit", "total_delivery_time_hours"),
        ("KPI-16", "Thời gian giao dự kiến (cam kết)", "Trung vị số ngày từ ngày đặt đến ngày giao dự kiến", "median(estimated_delivery_window_days)", "median", "count(has_estimated_delivery_date)", "POP_ALL_ORDERS", "order_id", "order_purchase_timestamp", "Days", "Không thiếu", "Tất cả đơn", "Phản ánh mức độ rộng/chặt của cam kết giao", "estimated_delivery_window_days"),
        ("KPI-17", "Tổng giá trị sản phẩm", "Tổng giá bán mặt hàng (không gồm phí ship)", "sum(total_price)", "sum(total_price)", "1", "POP_ALL_ORDERS", "order_id", "order_purchase_timestamp", "BRL", "Đơn không có item giữ NaN", "has_items == True", "Không phải doanh thu thuần sau hoàn/chi phí", "total_price"),
        ("KPI-18", "Tổng phí vận chuyển", "Tổng phí vận chuyển ghi nhận trên các mặt hàng", "sum(total_freight)", "sum(total_freight)", "1", "POP_ALL_ORDERS", "order_id", "order_purchase_timestamp", "BRL", "Đơn không có item giữ NaN", "has_items == True", "Không tách phí thực trả hãng vận chuyển", "total_freight"),
        ("KPI-19", "Tổng giá trị thanh toán ghi nhận", "Tổng payment_value ghi nhận trong payments", "sum(total_payment_value)", "sum(total_payment_value)", "1", "POP_ALL_ORDERS", "order_id", "order_purchase_timestamp", "BRL", "1 đơn thiếu payment giữ NaN", "has_payment_record == True", "Không gọi là doanh thu thuần hoặc lợi nhuận", "total_payment_value"),
        ("KPI-20", "Giá trị sản phẩm trung bình/đơn", "Trung bình total_price trên các đơn có item", "mean(total_price)", "sum(total_price)", "count(has_items)", "POP_ALL_ORDERS", "order_id", "order_purchase_timestamp", "BRL", "Loại đơn không có item khỏi mẫu số", "has_items == True", "Chịu lệch phải từ đơn giá trị lớn", "total_price, has_items"),
        ("KPI-21", "Tỷ lệ phí vận chuyển/giá sản phẩm", "Tổng phí vận chuyển chia tổng giá sản phẩm", "sum(total_freight) / sum(total_price)", "sum(total_freight)", "sum(total_price)", "POP_ALL_ORDERS", "order_id", "order_purchase_timestamp", "Ratio", "Mẫu số=0 -> NaN", "has_items == True", "Tính theo tổng cộng gộp, không lấy trung bình tỷ lệ", "total_freight, total_price"),
        ("KPI-22", "Tỷ lệ đơn có đánh giá", "Tỷ trọng đơn hàng có ít nhất 1 đánh giá", "count(has_review) / total_orders", "has_review", "total_orders", "POP_ALL_ORDERS", "order_id", "order_purchase_timestamp", "Ratio", "768 đơn thiếu review", "Theo bộ lọc", "Đo mức độ bao phủ nhãn đại diện", "has_review"),
        ("KPI-23", "Điểm đánh giá trung bình", "Trung bình review_score (1-5) trên đơn có review", "mean(review_score)", "sum(review_score)", "count(has_review)", "POP_HAS_REVIEW", "order_id", "order_purchase_timestamp", "Score (1-5)", "Giữ đơn thiếu review ngoài mẫu số", "has_review == True", "Thang đo thứ bậc lệch về 5 sao", "review_score"),
        ("KPI-24", "Tỷ lệ đánh giá thấp (review_score <= 2)", "Tỷ lệ đơn có review_score <= 2 trên tổng đơn có review", "sum(review_score <= 2) / count(has_review)", "review_score <= 2", "count(has_review)", "POP_HAS_REVIEW", "order_id", "order_purchase_timestamp", "Ratio", "Không đưa đơn thiếu review vào lớp âm", "has_review == True", "Tín hiệu trải nghiệm tiêu cực, không phải hoàn trả thực tế", "review_score, has_review"),
        ("KPI-25", "Tỷ lệ đánh giá thấp nhóm giao trễ", "Tỷ lệ review_score <= 2 trong các đơn đủ KPI bị giao trễ", "mean(review_score <= 2 | is_late==1)", "is_late==1 & review_score<=2", "count(POP_DELIVERY_REVIEW & is_late==1)", "POP_DELIVERY_REVIEW", "order_id", "order_purchase_timestamp", "Ratio", "Chỉ tính khi có cả KPI giao hàng và review", "eligible_for_delivery_kpi & has_review & is_late==1", "Không khẳng định hoàn trả vật lý", "is_late, review_score"),
        ("KPI-26", "Tỷ lệ đánh giá thấp nhóm không trễ", "Tỷ lệ review_score <= 2 trong các đơn đủ KPI giao đúng hạn/sớm", "mean(review_score <= 2 | is_late==0)", "is_late==0 & review_score<=2", "count(POP_DELIVERY_REVIEW & is_late==0)", "POP_DELIVERY_REVIEW", "order_id", "order_purchase_timestamp", "Ratio", "Như trên", "eligible_for_delivery_kpi & has_review & is_late==0", "Bao gồm các yếu tố phi giao trễ gây đánh giá thấp", "is_late, review_score"),
        ("KPI-27", "Chênh lệch tỷ lệ đánh giá thấp (Trễ vs Không trễ)", "Hiệu số điểm phần trăm giữa nhóm giao trễ và nhóm không trễ", "(rate_late - rate_not_late) * 100", "rate_late - rate_not_late", "1", "POP_DELIVERY_REVIEW", "order_id", "order_purchase_timestamp", "Percentage Points (pp)", "Nếu 1 trong 2 nhóm trống -> NaN", "POP_DELIVERY_REVIEW", "Chênh lệch quan sát, chịu ảnh hưởng nhiễu nền nếu chưa phân tầng", "is_late, review_score"),
        ("KPI-28", "Số người bán hoạt động", "Số seller_id duy nhất phát sinh đơn trong phạm vi lọc", "nunique(primary_seller_id)", "nunique(primary_seller_id)", "1", "POP_ALL_ORDERS", "seller_id", "order_purchase_timestamp", "Sellers", "Dùng primary_seller_id ở cấp order hoặc bridge cho tham gia", "has_items == True", "Phân biệt seller đại diện và tham gia", "primary_seller_id"),
        ("KPI-29", "Số danh mục hoạt động", "Số danh mục duy nhất trong phạm vi lọc", "nunique(primary_category_english)", "nunique", "1", "POP_ALL_ORDERS", "category", "order_purchase_timestamp", "Categories", "Bao gồm nhóm 'unknown' nếu có", "has_items == True", "Phân biệt danh mục đại diện và tham gia", "primary_category_english"),
        ("KPI-30", "Khoảng cách địa lý ước lượng (trung vị)", "Trung vị khoảng cách Haversine (km) từ seller đại diện tới khách", "median(primary_seller_distance_km)", "median", "count(has_valid_distance)", "POP_VALID_DISTANCE", "order_id", "order_purchase_timestamp", "km", "Thiếu tọa độ giữ NaN (không gán 0)", "primary_seller_distance_km.notna()", "Khoảng cách đường chim bay ước lượng theo ZIP median; kiểm chứng thêm với W10", "primary_seller_distance_km"),
    ]

    reg_df = pd.DataFrame(
        rows,
        columns=[
            "KPI_ID",
            "KPI_Name",
            "Business_Definition",
            "Formula",
            "Numerator",
            "Denominator",
            "Population_ID",
            "Grain",
            "Time_Basis",
            "Unit",
            "Missing_Handling",
            "Filter_Rules",
            "Limitation",
            "Source_Columns",
        ],
    )
    reg_df.to_csv(resolve_project_path("data/metadata/kpi_registry.csv"), index=False, encoding="utf-8")
    return reg_df
