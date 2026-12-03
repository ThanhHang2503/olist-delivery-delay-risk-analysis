"""Input integrity verification, population registry, and reusable dynamic filtering."""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd

from src.data_ingestion.inventory import compute_sha256
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path

LOGGER = logging.getLogger(__name__)


def verify_task03_inputs() -> dict[str, Any]:
    """Verify SHA-256 of raw and interim datasets and validate clean_orders baseline counts."""
    raw_manifest = pd.read_csv(resolve_project_path("data/metadata/raw_data_manifest.csv"))
    interim_manifest = pd.read_csv(resolve_project_path("data/metadata/interim_data_manifest.csv"))

    raw_ok = all(
        compute_sha256(resolve_project_path(r["Relative_Path"])) == r["SHA256"]
        for _, r in raw_manifest.iterrows()
    )
    interim_ok = all(
        compute_sha256(resolve_project_path(r["Relative_Path"])) == r["SHA256"]
        for _, r in interim_manifest.iterrows()
    )

    clean_orders = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))
    items_enriched = pd.read_parquet(resolve_project_path("data/interim/order_items_enriched.parquet"))

    if not raw_ok or not interim_ok:
        raise ValueError(f"Input integrity check failed: raw_ok={raw_ok}, interim_ok={interim_ok}")
    if not clean_orders["order_id"].is_unique:
        raise ValueError("clean_orders.order_id is not unique")

    kpi_mask = clean_orders["eligible_for_delivery_kpi"]
    late_cnt = int((clean_orders.loc[kpi_mask, "is_late"] == 1).sum())
    kpi_cnt = int(kpi_mask.sum())

    summary = {
        "raw_files_verified": len(raw_manifest),
        "raw_sha256_all_match": raw_ok,
        "interim_files_verified": len(interim_manifest),
        "interim_sha256_all_match": interim_ok,
        "clean_orders_rows": int(len(clean_orders)),
        "clean_orders_cols": int(clean_orders.shape[1]),
        "unique_order_ids": int(clean_orders["order_id"].nunique()),
        "order_items_rows": int(len(items_enriched)),
        "delivered_orders": int(clean_orders["is_delivered"].sum()),
        "canceled_orders": int(clean_orders["is_canceled"].sum()),
        "missing_review_orders": int((~clean_orders["has_review"]).sum()),
        "reviewed_orders": int(clean_orders["has_review"].sum()),
        "low_review_orders": int((clean_orders.loc[clean_orders["has_review"], "review_score"] <= 2).sum()),
        "eligible_delivery_kpi_orders": kpi_cnt,
        "late_orders_in_kpi": late_cnt,
        "late_rate_in_kpi_pct": round(late_cnt / kpi_cnt * 100.0, 4) if kpi_cnt > 0 else None,
        "clean_orders_sha256": str(
            interim_manifest.loc[interim_manifest["File_Name"] == "clean_orders.parquet", "SHA256"].iloc[0]
        ),
    }
    return summary


def load_interim_datasets() -> dict[str, pd.DataFrame]:
    """Load clean_orders and supporting interim tables from Parquet."""
    return {
        "clean_orders": pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet")),
        "order_items_enriched": pd.read_parquet(resolve_project_path("data/interim/order_items_enriched.parquet")),
        "order_seller_bridge": pd.read_parquet(resolve_project_path("data/interim/order_seller_bridge.parquet")),
        "order_category_bridge": pd.read_parquet(resolve_project_path("data/interim/order_category_bridge.parquet")),
        "geolocation_by_zip": pd.read_parquet(resolve_project_path("data/interim/geolocation_by_zip.parquet")),
        "products_enriched": pd.read_parquet(resolve_project_path("data/interim/products_enriched.parquet")),
        "sellers_enriched": pd.read_parquet(resolve_project_path("data/interim/sellers_enriched.parquet")),
        "customers_enriched": pd.read_parquet(resolve_project_path("data/interim/customers_enriched.parquet")),
    }


def apply_population(df: pd.DataFrame, population_id: str) -> pd.DataFrame:
    """Return a subset matching the specified registered population ID."""
    if population_id == "POP_ALL_ORDERS":
        return df
    if population_id == "POP_DELIVERED":
        return df[df["is_delivered"]]
    if population_id == "POP_DELIVERY_KPI":
        return df[df["eligible_for_delivery_kpi"]]
    if population_id == "POP_HAS_REVIEW":
        return df[df["has_review"]]
    if population_id == "POP_DELIVERED_REVIEW":
        return df[df["is_delivered"] & df["has_review"]]
    if population_id == "POP_DELIVERY_REVIEW":
        return df[df["eligible_for_delivery_kpi"] & df["has_review"]]
    if population_id == "POP_PROCESSING_KPI":
        return df[df["eligible_for_processing_kpi"]]
    if population_id == "POP_TRANSIT_KPI":
        return df[df["eligible_for_transit_kpi"]]
    if population_id == "POP_CANCELED":
        return df[df["is_canceled"]]
    if population_id == "POP_VALID_DISTANCE":
        if "has_valid_distance" in df.columns:
            return df[df["has_valid_distance"]]
        return df[df["valid_distance_item_count"] > 0]
    if population_id == "POP_HIGH_QUALITY_DISTANCE":
        if "distance_high_dispersion_flag" in df.columns:
            return df[df["has_valid_distance"] & (~df["distance_high_dispersion_flag"])]
        return df[
            (df["valid_distance_item_count"] > 0)
            & (~df["customer_geo_high_dispersion"].fillna(False))
        ]
    if population_id == "POP_STABLE_PERIOD":
        return df[df["is_stable_analysis_period"]]
    if population_id == "POP_FULL_PERIOD":
        return df
    if population_id == "POP_SINGLE_SELLER":
        return df[df["has_items"].fillna(False) & (df["n_distinct_sellers"].fillna(0) == 1)]
    if population_id == "POP_MULTI_SELLER":
        return df[df["has_items"].fillna(False) & (df["n_distinct_sellers"].fillna(0) >= 2)]
    if population_id == "POP_NO_ITEM_UNKNOWN_SELLER":
        return df[(~df["has_items"].fillna(False)) | (df["n_distinct_sellers"].fillna(0) == 0)]
    raise ValueError(f"Unknown population_id: {population_id}")


def filter_orders(
    df: pd.DataFrame,
    start_month: str | None = None,
    end_month: str | None = None,
    customer_states: list[str] | None = None,
    customer_cities: list[str] | None = None,
    seller_states: list[str] | None = None,
    categories: list[str] | None = None,
    sellers: list[str] | None = None,
    order_statuses: list[str] | None = None,
    delay_levels: list[str] | None = None,
    distance_bins: list[str] | None = None,
    order_value_bins: list[str] | None = None,
    has_review: bool | None = None,
    eligible_delivery_only: bool = False,
) -> pd.DataFrame:
    """Dynamically filter clean_orders for TASK 03 analytics and Streamlit TASK 11."""
    mask = pd.Series(True, index=df.index)
    if start_month is not None:
        mask &= df["purchase_year_month"] >= start_month
    if end_month is not None:
        mask &= df["purchase_year_month"] <= end_month
    if customer_states:
        mask &= df["customer_state_clean"].isin(customer_states)
    if customer_cities:
        mask &= df["customer_city_clean"].isin(customer_cities)
    if seller_states:
        mask &= df["primary_seller_state"].isin(seller_states)
    if categories:
        mask &= df["primary_category_english"].isin(categories)
    if sellers:
        mask &= df["primary_seller_id"].isin(sellers)
    if order_statuses:
        mask &= df["order_status"].isin(order_statuses)
    if has_review is not None:
        mask &= df["has_review"] == has_review
    if eligible_delivery_only:
        mask &= df["eligible_for_delivery_kpi"]
    if delay_levels and "delay_severity_group" in df.columns:
        mask &= df["delay_severity_group"].isin(delay_levels)
    if distance_bins and "distance_group" in df.columns:
        mask &= df["distance_group"].isin(distance_bins)
    if order_value_bins and "order_value_group" in df.columns:
        mask &= df["order_value_group"].isin(order_value_bins)
    return df.loc[mask]


def build_population_registry(df: pd.DataFrame, items_enriched: pd.DataFrame) -> pd.DataFrame:
    """Compute and persist data/metadata/population_registry.csv."""
    total = len(df)
    specs = [
        ("POP_ALL_ORDERS", "Toàn bộ đơn hàng", "order_id", "Tất cả đơn trong clean_orders (99,441)", "Không lọc", "Dùng đếm tổng sản lượng và tỷ lệ trạng thái; không dùng trực tiếp làm mẫu số giao trễ"),
        ("POP_DELIVERED", "Đơn trạng thái delivered", "order_id", "order_status == 'delivered'", "is_delivered == True", "Gồm 8 đơn thiếu ngày giao thực tế nên chưa đủ điều kiện KPI giao trễ"),
        ("POP_DELIVERY_KPI", "Đơn đủ điều kiện KPI giao hàng", "order_id", "delivered + đủ ngày giao thực tế & dự kiến + thứ tự timestamp hợp lệ", "eligible_for_delivery_kpi == True", "Tập chuẩn cho KPI tỷ lệ giao trễ chính thức; không phải tập train ML"),
        ("POP_HAS_REVIEW", "Đơn có đánh giá hợp lệ", "order_id", "Có ít nhất 1 bản ghi trong order_reviews (chọn bản ghi mới nhất)", "has_review == True", "Không bao gồm 768 đơn thiếu đánh giá"),
        ("POP_DELIVERED_REVIEW", "Đơn delivered có đánh giá", "order_id", "is_delivered & has_review", "is_delivered & has_review", "Chỉ phục vụ phân tích mô tả hậu nghiệm trong TASK 03, chưa phải tập huấn luyện chính thức"),
        ("POP_DELIVERY_REVIEW", "Đơn đủ KPI giao hàng và có đánh giá", "order_id", "eligible_for_delivery_kpi & has_review", "eligible_for_delivery_kpi & has_review", "Quần thể chuẩn cho phân tích liên hệ giữa độ trễ giao hàng và review_score <= 2"),
        ("POP_PROCESSING_KPI", "Đơn đủ điều kiện thời gian xử lý", "order_id", "Có thời gian bàn giao vận chuyển hợp lệ (>= 0)", "eligible_for_processing_kpi == True", "Loại 166 đơn có processing_time âm (W02)"),
        ("POP_TRANSIT_KPI", "Đơn đủ điều kiện thời gian vận chuyển", "order_id", "delivered và thời gian vận chuyển hợp lệ (>= 0)", "eligible_for_transit_kpi == True", "Loại 23 đơn có transit_time âm (W02)"),
        ("POP_CANCELED", "Đơn bị hủy", "order_id", "order_status == 'canceled'", "is_canceled == True", "Phân tích riêng; tuyệt đối không gộp thành hoàn trả thực tế"),
        ("POP_VALID_DISTANCE", "Đơn hàng có khoảng cách ước lượng hợp lệ", "order_id", "Ít nhất 1 item có tọa độ hợp lệ ở cả seller và customer", "valid_distance_item_count > 0", "Khoảng cách Haversine chỉ là đường chim bay ước lượng theo ZIP median"),
        ("POP_HIGH_QUALITY_DISTANCE", "Đơn có khoảng cách hợp lệ & tọa độ ít phân tán", "order_id", "valid_distance_item_count > 0 và không có ZIP phân tán cao ở khách hàng", "valid_distance_item_count > 0 & ~customer_geo_high_dispersion", "Dùng kiểm tra độ nhạy W10 với 215 ZIP phân tán cao"),
        ("POP_STABLE_PERIOD", "Đơn trong giai đoạn hoạt động ổn định", "order_id", "Đặt hàng từ 2017-01 đến 2018-08", "is_stable_analysis_period == True", "Giai đoạn mặc định của Dashboard; không tự động xóa các tháng biên khỏi dữ liệu"),
        ("POP_FULL_PERIOD", "Toàn bộ giai đoạn lịch sử", "order_id", "Đặt hàng từ 2016-09 đến 2018-10", "Toàn bộ clean_orders", "Bao gồm 6 tháng biên/ít mẫu (2016-09..2016-12, 2018-09..2018-10)"),
        ("POP_SINGLE_SELLER", "Đơn hàng một người bán (W22)", "order_id", "has_items == True & n_distinct_sellers == 1", "has_items & n_distinct_sellers == 1", "Tách riêng khỏi đơn không có item (W22)"),
        ("POP_MULTI_SELLER", "Đơn hàng nhiều người bán (W22)", "order_id", "has_items == True & n_distinct_sellers >= 2", "has_items & n_distinct_sellers >= 2", "Đơn có từ 2 seller xác định trở lên"),
        ("POP_NO_ITEM_UNKNOWN_SELLER", "Đơn không có item hoặc chưa rõ người bán (W22)", "order_id", "~has_items | n_distinct_sellers == 0", "~has_items | n_distinct_sellers == 0", "775 đơn không có mặt hàng (756 có review); tuyệt đối không gộp vào single-seller (W22)"),
    ]

    rows = []
    for pop_id, name, grain, desc, rule, note in specs:
        sub = apply_population(df, pop_id)
        cnt = len(sub)
        rows.append(
            {
                "Population_ID": pop_id,
                "Population_Name": name,
                "Grain": grain,
                "Order_Count": cnt,
                "Share_Of_All_Orders": round(cnt / total, 6),
                "Definition": desc,
                "Filter_Rule": rule,
                "Limitation_And_Usage": note,
            }
        )

    # Item-level valid distance vs high-quality distance
    for pop_id, name, mask, note in [
        (
            "POP_ITEMS_VALID_DISTANCE",
            "Mặt hàng có khoảng cách ước lượng hợp lệ",
            items_enriched["has_valid_distance"],
            "Cấp (order_id, order_item_id), tổng 112,650 items",
        ),
        (
            "POP_ITEMS_HIGH_QUALITY_DISTANCE",
            "Mặt hàng có khoảng cách hợp lệ & không thuộc ZIP phân tán cao",
            items_enriched["has_valid_distance"] & (~items_enriched["distance_high_dispersion_flag"]),
            "Loại các item có seller hoặc customer thuộc 215 ZIP độ phân tán > 0.5 độ (W10)",
        ),
    ]:
        cnt = int(mask.sum())
        rows.append(
            {
                "Population_ID": pop_id,
                "Population_Name": name,
                "Grain": "order_id + order_item_id",
                "Order_Count": cnt,
                "Share_Of_All_Orders": round(cnt / len(items_enriched), 6),
                "Definition": name,
                "Filter_Rule": "Item-level filter",
                "Limitation_And_Usage": note,
            }
        )

    reg_df = pd.DataFrame(rows)
    out_path = resolve_project_path("data/metadata/population_registry.csv")
    reg_df.to_csv(out_path, index=False, encoding="utf-8")
    return reg_df
