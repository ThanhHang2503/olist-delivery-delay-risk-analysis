"""Entity enrichment and order-level aggregation for items, payments, and reviews."""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd

from src.preprocessing.normalizers import add_cleaning_log, normalize_text_category
from src.utils.paths import resolve_project_path

LOGGER = logging.getLogger(__name__)


def _haversine_km(
    lat1: pd.Series,
    lon1: pd.Series,
    lat2: pd.Series,
    lon2: pd.Series,
) -> pd.Series:
    """Compute vectorized Haversine distance (km) only where both coordinates are valid."""
    valid = lat1.notna() & lon1.notna() & lat2.notna() & lon2.notna()
    result = pd.Series(np.nan, index=lat1.index, dtype="float64")
    if not valid.any():
        return result

    r_earth_km = 6371.0088
    phi1 = np.radians(lat1[valid].astype(float))
    phi2 = np.radians(lat2[valid].astype(float))
    dphi = np.radians((lat2[valid] - lat1[valid]).astype(float))
    dlam = np.radians((lon2[valid] - lon1[valid]).astype(float))

    a = np.sin(dphi / 2.0) ** 2 + np.cos(phi1) * np.cos(phi2) * (np.sin(dlam / 2.0) ** 2)
    c = 2.0 * np.arcsin(np.minimum(1.0, np.sqrt(a)))
    result.loc[valid] = r_earth_km * c
    return result


def build_order_items_enriched_and_aggregated(
    cfg: dict[str, Any],
    orders_cust_df: pd.DataFrame,
    products_df: pd.DataFrame,
    sellers_df: pd.DataFrame,
    cleaning_logs: list[dict[str, Any]],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Enrich order_items, build seller/category bridge tables, and aggregate to order_id."""
    raw_dir = resolve_project_path(cfg["paths"]["raw_data_dir"])
    interim_dir = resolve_project_path(cfg["paths"]["interim_dir"])
    out_tables_dir = resolve_project_path(cfg["paths"]["integration_tables_dir"])

    items = pd.read_csv(raw_dir / "olist_order_items_dataset.csv")
    assert not items.duplicated(subset=["order_id", "order_item_id"]).any(), (
        "Composite PK (order_id, order_item_id) must be unique"
    )
    items["shipping_limit_date"] = pd.to_datetime(items["shipping_limit_date"], errors="coerce")

    prod_cols = [
        "product_id",
        "product_category_name",
        "product_category_name_english",
        "product_category_clean_pt",
        "product_category_clean_en",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
        "product_volume_cm3",
        "missing_category",
        "missing_category_translation",
        "zero_weight",
        "missing_dimensions",
        "invalid_dimensions",
    ]
    sell_cols = [
        "seller_id",
        "seller_zip_code_prefix",
        "seller_city",
        "seller_state",
        "seller_city_clean",
        "seller_state_clean",
        "seller_lat",
        "seller_lng",
        "seller_has_valid_geo",
        "seller_geo_high_dispersion",
        "seller_geo_quality_flag",
    ]
    ord_cust_cols = [
        "order_id",
        "customer_id",
        "customer_zip_code_prefix",
        "customer_city_clean",
        "customer_state_clean",
        "customer_lat",
        "customer_lng",
        "customer_has_valid_geo",
        "customer_geo_high_dispersion",
    ]

    enriched = items.merge(products_df[prod_cols], on="product_id", how="left", validate="many_to_one")
    assert len(enriched) == len(items), "Row count changed after Products join"

    enriched = enriched.merge(sellers_df[sell_cols], on="seller_id", how="left", validate="many_to_one")
    assert len(enriched) == len(items), "Row count changed after Sellers join"

    enriched = enriched.merge(orders_cust_df[ord_cust_cols], on="order_id", how="left", validate="many_to_one")
    assert len(enriched) == len(items), "Row count changed after Orders-Customers join"

    enriched["seller_customer_distance_km"] = _haversine_km(
        enriched["seller_lat"],
        enriched["seller_lng"],
        enriched["customer_lat"],
        enriched["customer_lng"],
    )
    enriched["has_valid_distance"] = enriched["seller_customer_distance_km"].notna()
    enriched["missing_distance_flag"] = ~enriched["has_valid_distance"]
    enriched["distance_high_dispersion_flag"] = (
        enriched["seller_geo_high_dispersion"].fillna(False)
        | enriched["customer_geo_high_dispersion"].fillna(False)
    )
    enriched["is_same_state"] = (
        enriched["seller_state_clean"].notna()
        & enriched["customer_state_clean"].notna()
        & (enriched["seller_state_clean"] == enriched["customer_state_clean"])
    )
    enriched["is_same_zip_prefix"] = (
        enriched["seller_zip_code_prefix"].notna()
        & enriched["customer_zip_code_prefix"].notna()
        & (enriched["seller_zip_code_prefix"] == enriched["customer_zip_code_prefix"])
    )

    enriched = enriched.sort_values(["order_id", "order_item_id"]).reset_index(drop=True)
    enriched.to_parquet(interim_dir / "order_items_enriched.parquet", index=False)

    # Representative item per order_id (DECISION 02: highest price, tie-break lowest order_item_id)
    rep_sorted = enriched.sort_values(
        ["order_id", "price", "order_item_id"],
        ascending=[True, False, True],
    )
    rep_items = rep_sorted.groupby("order_id", sort=False).head(1).copy()
    rep_map = rep_items.set_index("order_id")

    # Bridge tables (W04 & DECISION 02)
    seller_bridge = (
        enriched.groupby(["order_id", "seller_id", "seller_state_clean", "seller_city_clean"], dropna=False)
        .agg(
            item_count_for_seller=("order_item_id", "size"),
            price_sum_for_seller=("price", "sum"),
            freight_sum_for_seller=("freight_value", "sum"),
            seller_customer_distance_km=("seller_customer_distance_km", "first"),
        )
        .reset_index()
    )
    seller_bridge["is_primary_seller"] = (
        seller_bridge["seller_id"] == seller_bridge["order_id"].map(rep_map["seller_id"])
    )
    seller_bridge.to_parquet(interim_dir / "order_seller_bridge.parquet", index=False)

    cat_bridge = (
        enriched.groupby(["order_id", "product_category_clean_en", "product_category_clean_pt"], dropna=False)
        .agg(
            item_count_for_category=("order_item_id", "size"),
            price_sum_for_category=("price", "sum"),
            freight_sum_for_category=("freight_value", "sum"),
        )
        .reset_index()
    )
    cat_bridge["is_primary_category"] = (
        cat_bridge["product_category_clean_en"]
        == cat_bridge["order_id"].map(rep_map["product_category_clean_en"])
    )
    cat_bridge.to_parquet(interim_dir / "order_category_bridge.parquet", index=False)

    # Aggregation to order_id
    enriched["valid_weight_flag"] = enriched["product_weight_g"].notna()
    enriched["valid_volume_flag"] = enriched["product_volume_cm3"].notna()
    enriched["missing_weight_flag"] = enriched["product_weight_g"].isna()
    enriched["missing_volume_flag"] = enriched["product_volume_cm3"].isna()

    agg = (
        enriched.groupby("order_id", sort=True)
        .agg(
            n_items=("order_item_id", "size"),
            n_distinct_products=("product_id", "nunique"),
            n_distinct_sellers=("seller_id", "nunique"),
            n_distinct_categories=("product_category_clean_en", "nunique"),
            n_distinct_raw_categories=("product_category_name", "nunique"),
            total_price=("price", "sum"),
            total_freight=("freight_value", "sum"),
            mean_item_price=("price", "mean"),
            min_item_price=("price", "min"),
            max_item_price=("price", "max"),
            total_product_weight_g=("product_weight_g", "sum"),
            max_product_weight_g=("product_weight_g", "max"),
            total_product_volume_cm3=("product_volume_cm3", "sum"),
            max_product_volume_cm3=("product_volume_cm3", "max"),
            valid_weight_item_count=("valid_weight_flag", "sum"),
            missing_weight_item_count=("missing_weight_flag", "sum"),
            zero_weight_item_count=("zero_weight", "sum"),
            valid_volume_item_count=("valid_volume_flag", "sum"),
            missing_volume_item_count=("missing_volume_flag", "sum"),
            min_seller_customer_distance_km=("seller_customer_distance_km", "min"),
            max_seller_customer_distance_km=("seller_customer_distance_km", "max"),
            mean_seller_customer_distance_km=("seller_customer_distance_km", "mean"),
            valid_distance_item_count=("has_valid_distance", "sum"),
            missing_distance_item_count=("missing_distance_flag", "sum"),
            min_shipping_limit_date=("shipping_limit_date", "min"),
            max_shipping_limit_date=("shipping_limit_date", "max"),
        )
        .reset_index()
    )

    # Seller-level unique distance mean per order
    seller_dist_mean = (
        seller_bridge.groupby("order_id")["seller_customer_distance_km"]
        .mean()
        .rename("mean_unique_seller_distance_km")
    )
    agg = agg.merge(seller_dist_mean, on="order_id", how="left")

    # Never turn all-missing weight/volume into 0
    agg.loc[agg["valid_weight_item_count"] == 0, "total_product_weight_g"] = np.nan
    agg.loc[agg["valid_volume_item_count"] == 0, "total_product_volume_cm3"] = np.nan

    agg["weight_coverage_rate"] = agg["valid_weight_item_count"] / agg["n_items"]
    agg["volume_coverage_rate"] = agg["valid_volume_item_count"] / agg["n_items"]
    agg["has_complete_weight"] = agg["missing_weight_item_count"] == 0
    agg["has_complete_volume"] = agg["missing_volume_item_count"] == 0

    agg["is_multi_seller"] = agg["n_distinct_sellers"] > 1
    agg["is_multi_category"] = agg["n_distinct_categories"] > 1
    agg["is_multi_raw_category"] = agg["n_distinct_raw_categories"] > 1

    # Attach representative item columns from DECISION 02
    rep_selected = rep_items[
        [
            "order_id",
            "order_item_id",
            "product_id",
            "seller_id",
            "product_category_name",
            "product_category_clean_en",
            "seller_state_clean",
            "seller_city_clean",
            "seller_customer_distance_km",
            "price",
        ]
    ].rename(
        columns={
            "order_item_id": "primary_order_item_id",
            "product_id": "primary_product_id",
            "seller_id": "primary_seller_id",
            "product_category_name": "primary_category_original",
            "product_category_clean_en": "primary_category_english",
            "seller_state_clean": "primary_seller_state",
            "seller_city_clean": "primary_seller_city",
            "seller_customer_distance_km": "primary_seller_distance_km",
            "price": "primary_item_price",
        }
    )
    agg = agg.merge(rep_selected, on="order_id", how="left", validate="one_to_one")
    assert agg["order_id"].is_unique, "order_id must be unique in order_items_aggregated"

    agg.to_parquet(interim_dir / "order_items_aggregated.parquet", index=False)

    summary_rows = [
        {"Metric": "Total order_items rows", "Value": len(enriched)},
        {"Metric": "Unique orders with items", "Value": len(agg)},
        {"Metric": "Total item price (BRL)", "Value": round(float(enriched["price"].sum()), 2)},
        {"Metric": "Total freight value (BRL)", "Value": round(float(enriched["freight_value"].sum()), 2)},
        {"Metric": "Orders with >1 item", "Value": int((agg["n_items"] > 1).sum())},
        {"Metric": "Orders with >1 seller (is_multi_seller)", "Value": int(agg["is_multi_seller"].sum())},
        {"Metric": "Orders with >1 clean category (is_multi_category)", "Value": int(agg["is_multi_category"].sum())},
        {"Metric": "Orders with >1 raw non-null category (TASK 01 baseline=727)", "Value": int(agg["is_multi_raw_category"].sum())},
        {"Metric": "Items with valid Haversine distance", "Value": int(enriched["has_valid_distance"].sum())},
        {"Metric": "Items missing Haversine distance", "Value": int(enriched["missing_distance_flag"].sum())},
        {"Metric": "Order-seller bridge rows", "Value": len(seller_bridge)},
        {"Metric": "Order-category bridge rows", "Value": len(cat_bridge)},
    ]
    pd.DataFrame(summary_rows).to_csv(out_tables_dir / "order_item_aggregation_summary.csv", index=False, encoding="utf-8")

    add_cleaning_log(
        cleaning_logs,
        "CLN-ITM-01",
        "olist_order_items_dataset.csv",
        "order_id, price, freight, weight, volume, distance",
        "ONE_TO_MANY_AGGREGATION & REPRESENTATIVE_ITEM",
        len(enriched),
        "Tổng hợp 112,650 items về 98,666 order_id; chọn đại diện theo max(price), min(order_item_id); giữ bridge tables và đặt tổng weight/volume=NaN khi toàn bộ item thiếu",
        "112,650 dòng cấp mặt hàng",
        f"98,666 dòng cấp order_id; {int(agg['is_multi_seller'].sum())} đa seller; {int(agg['is_multi_category'].sum())} đa category sạch",
        "DECISION 02 & W04: Bảo toàn tổng giá trị và dữ liệu chi tiết",
    )
    return enriched, agg


def aggregate_payments(
    cfg: dict[str, Any],
    cleaning_logs: list[dict[str, Any]],
) -> pd.DataFrame:
    """Aggregate order_payments to order_id while preserving null for orders without payment rows."""
    raw_dir = resolve_project_path(cfg["paths"]["raw_data_dir"])
    interim_dir = resolve_project_path(cfg["paths"]["interim_dir"])
    out_tables_dir = resolve_project_path(cfg["paths"]["integration_tables_dir"])

    payments = pd.read_csv(raw_dir / "olist_order_payments_dataset.csv")
    assert not payments.duplicated(subset=["order_id", "payment_sequential"]).any(), (
        "Composite PK (order_id, payment_sequential) must be unique"
    )
    payments["payment_type"] = normalize_text_category(payments["payment_type"], case="lower")
    payments["is_voucher"] = payments["payment_type"] == "voucher"
    payments["is_zero_value"] = payments["payment_value"] == 0
    payments["is_zero_installment"] = payments["payment_installments"] == 0

    rep_pay = (
        payments.sort_values(
            ["order_id", "payment_value", "payment_sequential"],
            ascending=[True, False, True],
        )
        .groupby("order_id", sort=False)
        .head(1)[["order_id", "payment_type"]]
        .rename(columns={"payment_type": "primary_payment_type"})
    )

    agg = (
        payments.groupby("order_id", sort=True)
        .agg(
            total_payment_value=("payment_value", "sum"),
            payment_count=("payment_sequential", "size"),
            n_distinct_payment_types=("payment_type", "nunique"),
            max_payment_installments=("payment_installments", "max"),
            has_voucher=("is_voucher", "any"),
            zero_payment_value_count=("is_zero_value", "sum"),
            zero_installment_count=("is_zero_installment", "sum"),
        )
        .reset_index()
    )
    agg["is_multi_payment_type"] = agg["n_distinct_payment_types"] > 1
    agg = agg.merge(rep_pay, on="order_id", how="left", validate="one_to_one")
    assert agg["order_id"].is_unique, "order_id must be unique in order_payments_aggregated"

    agg.to_parquet(interim_dir / "order_payments_aggregated.parquet", index=False)

    summary_rows = [
        {"Metric": "Total payment rows", "Value": len(payments)},
        {"Metric": "Unique orders with payment rows", "Value": len(agg)},
        {"Metric": "Total payment value (BRL)", "Value": round(float(payments["payment_value"].sum()), 2)},
        {"Metric": "Rows with payment_value == 0", "Value": int(payments["is_zero_value"].sum())},
        {"Metric": "Rows with payment_installments == 0", "Value": int(payments["is_zero_installment"].sum())},
        {"Metric": "Orders with >1 payment row", "Value": int((agg["payment_count"] > 1).sum())},
        {"Metric": "Orders with >1 payment type", "Value": int(agg["is_multi_payment_type"].sum())},
        {"Metric": "Orders using voucher", "Value": int(agg["has_voucher"].sum())},
    ]
    pd.DataFrame(summary_rows).to_csv(out_tables_dir / "payment_aggregation_summary.csv", index=False, encoding="utf-8")

    add_cleaning_log(
        cleaning_logs,
        "CLN-PAY-01",
        "olist_order_payments_dataset.csv",
        "payment_type, payment_value, payment_installments",
        "ONE_TO_MANY_AGGREGATION & ZERO_VALUE_FLAG",
        len(payments),
        "Tổng hợp 103,886 giao dịch về 99,440 order_id; chọn phương thức đại diện theo max(payment_value), min(payment_sequential); giữ nguyên giá trị 0 và cờ đếm",
        "103,886 dòng thanh toán",
        "99,440 dòng cấp order_id; bảo toàn tổng giá trị thanh toán",
        "Không điền 0 cho đơn không có bản ghi thanh toán",
    )
    return agg


def select_reviews(
    cfg: dict[str, Any],
    cleaning_logs: list[dict[str, Any]],
) -> pd.DataFrame:
    """Select latest review per order_id per DECISION 01 and record multi-review/conflict flags."""
    raw_dir = resolve_project_path(cfg["paths"]["raw_data_dir"])
    interim_dir = resolve_project_path(cfg["paths"]["interim_dir"])
    out_tables_dir = resolve_project_path(cfg["paths"]["integration_tables_dir"])

    reviews = pd.read_csv(raw_dir / "olist_order_reviews_dataset.csv")
    assert not reviews.duplicated(subset=["review_id", "order_id"]).any(), (
        "Composite key (review_id, order_id) must be unique"
    )
    reviews["review_creation_date"] = pd.to_datetime(reviews["review_creation_date"], errors="coerce")
    reviews["review_answer_timestamp"] = pd.to_datetime(reviews["review_answer_timestamp"], errors="coerce")
    reviews["has_review_comment"] = (
        reviews["review_comment_title"].notna() | reviews["review_comment_message"].notna()
    )

    # Order-level review stats before selection
    grp = (
        reviews.groupby("order_id", sort=True)
        .agg(
            review_count=("review_id", "size"),
            min_score=("review_score", "min"),
            max_score=("review_score", "max"),
            n_missing_creation=("review_creation_date", lambda s: int(s.isna().sum())),
            n_missing_answer=("review_answer_timestamp", lambda s: int(s.isna().sum())),
            any_comment=("has_review_comment", "any"),
        )
        .reset_index()
    )
    grp["has_multi_review"] = grp["review_count"] > 1
    grp["has_review_score_conflict"] = grp["min_score"] != grp["max_score"]
    grp["has_review_binary_conflict"] = (grp["min_score"] <= 2) & (grp["max_score"] > 2)

    # Check exact timestamp ties among multi-review orders
    ts_dups = reviews[reviews.duplicated(subset=["order_id", "review_creation_date", "review_answer_timestamp"], keep=False)]
    tie_order_ids = set(ts_dups["order_id"].unique())
    grp["review_time_tie_or_missing_flag"] = (
        grp["order_id"].isin(tie_order_ids)
        | (grp["has_multi_review"] & ((grp["n_missing_creation"] > 0) | (grp["n_missing_answer"] > 0)))
    )

    # Deterministic sort per DECISION 01: review_creation_date, review_answer_timestamp, review_id -> tail(1)
    sorted_rev = reviews.sort_values(
        ["order_id", "review_creation_date", "review_answer_timestamp", "review_id"],
        ascending=[True, True, True, True],
        na_position="first",
    )
    latest = sorted_rev.groupby("order_id", sort=False).tail(1)[
        [
            "order_id",
            "review_id",
            "review_score",
            "review_creation_date",
            "review_answer_timestamp",
            "has_review_comment",
        ]
    ].rename(
        columns={
            "review_id": "selected_review_id",
            "review_score": "selected_review_score",
            "review_creation_date": "selected_review_creation_date",
            "review_answer_timestamp": "selected_review_answer_timestamp",
        }
    )

    selected = grp[
        [
            "order_id",
            "review_count",
            "has_multi_review",
            "has_review_score_conflict",
            "has_review_binary_conflict",
            "review_time_tie_or_missing_flag",
        ]
    ].merge(latest, on="order_id", how="left", validate="one_to_one")
    selected["review_score"] = selected["selected_review_score"]
    assert selected["order_id"].is_unique, "order_id must be unique in order_reviews_selected"

    selected.to_parquet(interim_dir / "order_reviews_selected.parquet", index=False)

    # Summaries & conflict report
    dist_before = reviews["review_score"].value_counts().sort_index()
    dist_after = selected["selected_review_score"].value_counts().sort_index()
    sel_rows = []
    for score in [1, 2, 3, 4, 5]:
        b_cnt = int(dist_before.get(score, 0))
        a_cnt = int(dist_after.get(score, 0))
        sel_rows.append(
            {
                "review_score": score,
                "Before_Selection_Count": b_cnt,
                "Before_Selection_Rate": round(b_cnt / len(reviews), 6),
                "After_Selection_Order_Count": a_cnt,
                "After_Selection_Order_Rate": round(a_cnt / len(selected), 6),
            }
        )
    pd.DataFrame(sel_rows).to_csv(out_tables_dir / "review_selection_summary.csv", index=False, encoding="utf-8")

    conflict_summary = [
        {"Metric": "Total review records", "Count": len(reviews)},
        {"Metric": "Orders with >=1 review (selected)", "Count": len(selected)},
        {"Metric": "Orders with >1 review (has_multi_review)", "Count": int(selected["has_multi_review"].sum())},
        {"Metric": "Orders with score conflict (has_review_score_conflict)", "Count": int(selected["has_review_score_conflict"].sum())},
        {"Metric": "Orders with binary target conflict <=2 vs >2 (has_review_binary_conflict)", "Count": int(selected["has_review_binary_conflict"].sum())},
        {"Metric": "Multi-review orders with timestamp ties broken by review_id", "Count": int(selected["review_time_tie_or_missing_flag"].sum())},
        {"Metric": "Selected orders with review_score <= 2 (descriptive only, not training target)", "Count": int((selected["selected_review_score"] <= 2).sum())},
    ]
    pd.DataFrame(conflict_summary).to_csv(out_tables_dir / "review_conflict_summary.csv", index=False, encoding="utf-8")

    add_cleaning_log(
        cleaning_logs,
        "CLN-REV-01",
        "olist_order_reviews_dataset.csv",
        "review_score, review_creation_date, review_answer_timestamp",
        "MULTI_REVIEW_SELECTION & CONFLICT_FLAGGING",
        int(selected["has_multi_review"].sum()),
        "Chọn bản ghi review mới nhất theo (review_creation_date, review_answer_timestamp, review_id); gắn cờ đa review và xung đột; không tính trung bình",
        f"{len(reviews):,} dòng review ({int(selected['has_multi_review'].sum())} đơn đa review)",
        f"{len(selected):,} đơn có review; {int(selected['has_review_binary_conflict'].sum())} đơn gắn cờ xung đột nhị phân",
        "DECISION 01: Bảo toàn các trường hợp xung đột phục vụ Sensitivity Analysis tại TASK 09",
    )
    return selected
