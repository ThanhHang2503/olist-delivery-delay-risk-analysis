"""Normalization and entity-level cleaning for geolocation, customers, sellers, and products."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.utils.paths import resolve_project_path

LOGGER = logging.getLogger(__name__)


def add_cleaning_log(
    logs: list[dict[str, Any]],
    rule_id: str,
    table_name: str,
    column_name: str,
    issue_type: str,
    records_affected: int,
    action: str,
    before_state: str,
    after_state: str,
    justification: str,
) -> None:
    """Append an auditable cleaning action entry without modifying raw data."""
    logs.append(
        {
            "Rule_ID": rule_id,
            "Table_Name": table_name,
            "Column_Name": column_name,
            "Issue_Type": issue_type,
            "Records_Affected": int(records_affected),
            "Action": action,
            "Before_State": before_state,
            "After_State": after_state,
            "Justification": justification,
            "Raw_Data_Modified": False,
            "Status": "APPLIED",
        }
    )


def normalize_zip_prefix(series: pd.Series) -> pd.Series:
    """Normalize Brazilian 5-digit ZIP code prefixes to zero-padded strings without fabricating missing."""
    def _clean_one(val: Any) -> Any:
        if pd.isna(val):
            return pd.NA
        s = str(val).strip()
        if s == "" or s.lower() in {"nan", "none", "null"}:
            return pd.NA
        if re.fullmatch(r"\d+\.0+", s):
            s = s.split(".", 1)[0]
        if not s.isdigit() or len(s) > 5:
            return pd.NA
        return s.zfill(5)

    return series.map(_clean_one).astype("string")


def normalize_text_category(series: pd.Series, case: str = "lower") -> pd.Series:
    """Trim whitespace, collapse internal spaces, and normalize letter case preserving missing."""
    cleaned = series.astype("string").str.strip().str.replace(r"\s+", " ", regex=True)
    if case == "lower":
        return cleaned.str.lower()
    if case == "upper":
        return cleaned.str.upper()
    return cleaned


def _mode_with_tie_breaker(series: pd.Series) -> Any:
    non_null = series.dropna()
    if non_null.empty:
        return pd.NA
    counts = non_null.value_counts()
    max_cnt = counts.iloc[0]
    top_vals = sorted(str(v) for v in counts[counts == max_cnt].index)
    return top_vals[0]


def clean_geolocation(
    cfg: dict[str, Any],
    cleaning_logs: list[dict[str, Any]],
) -> pd.DataFrame:
    """Deduplicate geolocation, filter bounding-box outliers from median calculation, and aggregate by ZIP."""
    raw_dir = resolve_project_path(cfg["paths"]["raw_data_dir"])
    interim_dir = resolve_project_path(cfg["paths"]["interim_dir"])
    out_tables_dir = resolve_project_path(cfg["paths"]["integration_tables_dir"])
    interim_dir.mkdir(parents=True, exist_ok=True)
    out_tables_dir.mkdir(parents=True, exist_ok=True)

    geo = pd.read_csv(
        raw_dir / "olist_geolocation_dataset.csv",
        dtype={"geolocation_zip_code_prefix": "string"},
    )
    orig_rows = len(geo)
    geo["zip_code_prefix"] = normalize_zip_prefix(geo["geolocation_zip_code_prefix"])
    geo["city_clean"] = normalize_text_category(geo["geolocation_city"], case="lower")
    geo["state_clean"] = normalize_text_category(geo["geolocation_state"], case="upper")

    exact_dups = int(geo.duplicated(subset=["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng", "geolocation_city", "geolocation_state"]).sum())
    geo_no_exact = geo.drop_duplicates(
        subset=["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng", "geolocation_city", "geolocation_state"]
    ).copy()

    # Deduplicate coordinate tuples (zip, lat, lng) before computing median (W01)
    coord_dups = int(geo_no_exact.duplicated(subset=["zip_code_prefix", "geolocation_lat", "geolocation_lng"]).sum())
    geo_unique_coords = geo_no_exact.drop_duplicates(
        subset=["zip_code_prefix", "geolocation_lat", "geolocation_lng"]
    ).copy()

    bbox = cfg["geolocation"]["brazil_bounding_box"]
    earth_valid = (
        geo_unique_coords["geolocation_lat"].between(-90.0, 90.0)
        & geo_unique_coords["geolocation_lng"].between(-180.0, 180.0)
    )
    brazil_valid = (
        earth_valid
        & geo_unique_coords["geolocation_lat"].between(bbox["lat_min"], bbox["lat_max"])
        & geo_unique_coords["geolocation_lng"].between(bbox["lng_min"], bbox["lng_max"])
    )
    excluded_unique_coords = int((~brazil_valid).sum())
    excluded_raw_rows = int(
        (
            ~geo["geolocation_lat"].between(bbox["lat_min"], bbox["lat_max"])
            | ~geo["geolocation_lng"].between(bbox["lng_min"], bbox["lng_max"])
        ).sum()
    )

    geo_unique_coords["is_valid_brazil_coord"] = brazil_valid

    # Save excluded outlier coordinates table
    excluded_df = geo_unique_coords[~brazil_valid][
        ["zip_code_prefix", "geolocation_lat", "geolocation_lng", "city_clean", "state_clean"]
    ].copy()
    excluded_df.to_csv(out_tables_dir / "geolocation_excluded_coordinates.csv", index=False, encoding="utf-8")

    # Original record count per zip
    orig_counts = geo.groupby("zip_code_prefix", dropna=True).size().rename("original_record_count")
    unique_coord_counts = geo_unique_coords.groupby("zip_code_prefix", dropna=True).size().rename("unique_coordinate_count")

    # Representative city/state per zip (mode on deduplicated exact rows)
    city_state_stats = (
        geo_no_exact.groupby("zip_code_prefix", dropna=True)
        .agg(
            representative_city=("city_clean", _mode_with_tie_breaker),
            representative_state=("state_clean", _mode_with_tie_breaker),
            n_distinct_cities_in_zip=("city_clean", "nunique"),
            n_distinct_states_in_zip=("state_clean", "nunique"),
        )
    )

    # Valid coordinates aggregation (median after deduplicating (zip, lat, lng))
    valid_coords = geo_unique_coords[geo_unique_coords["is_valid_brazil_coord"]]
    valid_stats = (
        valid_coords.groupby("zip_code_prefix", dropna=True)
        .agg(
            latitude_median=("geolocation_lat", "median"),
            longitude_median=("geolocation_lng", "median"),
            valid_coordinate_count=("geolocation_lat", "size"),
            latitude_std=("geolocation_lat", "std"),
            longitude_std=("geolocation_lng", "std"),
        )
    )

    geo_by_zip = (
        pd.DataFrame(index=orig_counts.index)
        .join(orig_counts)
        .join(unique_coord_counts)
        .join(valid_stats)
        .join(city_state_stats)
        .reset_index()
    )
    geo_by_zip["valid_coordinate_count"] = geo_by_zip["valid_coordinate_count"].fillna(0).astype("int64")
    geo_by_zip["excluded_coordinate_count"] = (
        geo_by_zip["unique_coordinate_count"] - geo_by_zip["valid_coordinate_count"]
    ).astype("int64")

    disp_thr = float(cfg["geolocation"]["high_dispersion_std_threshold"])
    geo_by_zip["high_dispersion_flag"] = (
        (geo_by_zip["latitude_std"].fillna(0.0) > disp_thr)
        | (geo_by_zip["longitude_std"].fillna(0.0) > disp_thr)
    )
    geo_by_zip["location_quality_flag"] = np.where(
        geo_by_zip["valid_coordinate_count"] == 0,
        "NO_VALID_COORDINATES",
        np.where(geo_by_zip["high_dispersion_flag"], "VALID_HIGH_DISPERSION", "VALID_LOW_DISPERSION"),
    )
    geo_by_zip = geo_by_zip.sort_values("zip_code_prefix").reset_index(drop=True)

    assert geo_by_zip["zip_code_prefix"].is_unique, "zip_code_prefix must be unique in geolocation_by_zip"
    assert geo_by_zip["zip_code_prefix"].isna().sum() == 0, "Null zip_code_prefix found in geolocation_by_zip"

    geo_by_zip.to_parquet(interim_dir / "geolocation_by_zip.parquet", index=False)

    summary_rows = [
        {"Metric": "Original geolocation rows", "Value": orig_rows},
        {"Metric": "Exact duplicate rows removed (working table)", "Value": exact_dups},
        {"Metric": "Rows after exact deduplication", "Value": len(geo_no_exact)},
        {"Metric": "Additional repeated (zip, lat, lng) tuples removed (W01)", "Value": coord_dups},
        {"Metric": "Unique (zip, lat, lng) coordinate tuples", "Value": len(geo_unique_coords)},
        {"Metric": "Excluded out-of-Brazil raw records", "Value": excluded_raw_rows},
        {"Metric": "Excluded out-of-Brazil unique coordinate tuples", "Value": excluded_unique_coords},
        {"Metric": "Unique ZIP prefixes in geolocation_by_zip", "Value": len(geo_by_zip)},
        {"Metric": "ZIP prefixes with valid coordinates", "Value": int((geo_by_zip["valid_coordinate_count"] > 0).sum())},
        {"Metric": "ZIP prefixes with zero valid coordinates", "Value": int((geo_by_zip["valid_coordinate_count"] == 0).sum())},
        {"Metric": "ZIP prefixes with high dispersion (std > 0.5 deg)", "Value": int(geo_by_zip["high_dispersion_flag"].sum())},
        {"Metric": "ZIP prefixes spanning >1 state", "Value": int((geo_by_zip["n_distinct_states_in_zip"] > 1).sum())},
        {"Metric": "ZIP prefixes spanning >1 city name spelling", "Value": int((geo_by_zip["n_distinct_cities_in_zip"] > 1).sum())},
    ]
    pd.DataFrame(summary_rows).to_csv(out_tables_dir / "geolocation_cleaning_summary.csv", index=False, encoding="utf-8")

    add_cleaning_log(
        cleaning_logs,
        "CLN-GEO-01",
        "olist_geolocation_dataset.csv",
        "all_columns / lat,lng",
        "EXACT_DUPLICATE & REPEATED_COORDS & BBOX_OUTLIER",
        exact_dups + coord_dups,
        "Khử trùng hoàn toàn và khử trùng (zip, lat, lng) trước khi lọc tọa độ ngoài khung Brazil và tính median",
        f"{orig_rows:,} dòng thô; {excluded_raw_rows} bản ghi ngoài khung Brazil",
        f"{len(geo_by_zip):,} ZIP duy nhất; {int((geo_by_zip['valid_coordinate_count'] > 0).sum()):,} ZIP có tọa độ hợp lệ",
        "W01: Ngăn sai trọng số median và ngăn nhân bản N:M khi JOIN vào customers/sellers",
    )
    return geo_by_zip


def enrich_customers_and_sellers(
    cfg: dict[str, Any],
    geo_by_zip: pd.DataFrame,
    cleaning_logs: list[dict[str, Any]],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Normalize customers and sellers and LEFT JOIN aggregated geolocation_by_zip safely."""
    raw_dir = resolve_project_path(cfg["paths"]["raw_data_dir"])
    interim_dir = resolve_project_path(cfg["paths"]["interim_dir"])
    out_tables_dir = resolve_project_path(cfg["paths"]["integration_tables_dir"])

    geo_lookup = geo_by_zip[
        [
            "zip_code_prefix",
            "latitude_median",
            "longitude_median",
            "high_dispersion_flag",
            "location_quality_flag",
        ]
    ].copy()

    # Customers
    customers = pd.read_csv(
        raw_dir / "olist_customers_dataset.csv",
        dtype={"customer_zip_code_prefix": "string"},
    )
    assert customers["customer_id"].is_unique, "customer_id must be unique"
    customers["customer_zip_code_prefix"] = normalize_zip_prefix(customers["customer_zip_code_prefix"])
    customers["customer_city_clean"] = normalize_text_category(customers["customer_city"], case="lower")
    customers["customer_state_clean"] = normalize_text_category(customers["customer_state"], case="upper")

    cust_merged = customers.merge(
        geo_lookup.rename(
            columns={
                "zip_code_prefix": "customer_zip_code_prefix",
                "latitude_median": "customer_lat",
                "longitude_median": "customer_lng",
                "high_dispersion_flag": "customer_geo_high_dispersion",
                "location_quality_flag": "customer_geo_quality_flag",
            }
        ),
        on="customer_zip_code_prefix",
        how="left",
        validate="many_to_one",
    )
    assert len(cust_merged) == len(customers), "Row count changed during Customers->Geolocation join"
    cust_merged["customer_has_valid_geo"] = cust_merged["customer_lat"].notna() & cust_merged["customer_lng"].notna()
    cust_merged["customer_geo_quality_flag"] = cust_merged["customer_geo_quality_flag"].fillna("UNMATCHED_ZIP")
    cust_merged["customer_geo_high_dispersion"] = cust_merged["customer_geo_high_dispersion"].fillna(False).astype(bool)

    # Sellers
    sellers = pd.read_csv(
        raw_dir / "olist_sellers_dataset.csv",
        dtype={"seller_zip_code_prefix": "string"},
    )
    assert sellers["seller_id"].is_unique, "seller_id must be unique"
    sellers["seller_zip_code_prefix"] = normalize_zip_prefix(sellers["seller_zip_code_prefix"])
    sellers["seller_city_clean"] = normalize_text_category(sellers["seller_city"], case="lower")
    sellers["seller_state_clean"] = normalize_text_category(sellers["seller_state"], case="upper")

    sell_merged = sellers.merge(
        geo_lookup.rename(
            columns={
                "zip_code_prefix": "seller_zip_code_prefix",
                "latitude_median": "seller_lat",
                "longitude_median": "seller_lng",
                "high_dispersion_flag": "seller_geo_high_dispersion",
                "location_quality_flag": "seller_geo_quality_flag",
            }
        ),
        on="seller_zip_code_prefix",
        how="left",
        validate="many_to_one",
    )
    assert len(sell_merged) == len(sellers), "Row count changed during Sellers->Geolocation join"
    sell_merged["seller_has_valid_geo"] = sell_merged["seller_lat"].notna() & sell_merged["seller_lng"].notna()
    sell_merged["seller_geo_quality_flag"] = sell_merged["seller_geo_quality_flag"].fillna("UNMATCHED_ZIP")
    sell_merged["seller_geo_high_dispersion"] = sell_merged["seller_geo_high_dispersion"].fillna(False).astype(bool)

    # Unmatched keys report
    unmatched_cust = cust_merged[~cust_merged["customer_has_valid_geo"]][
        ["customer_zip_code_prefix", "customer_city_clean", "customer_state_clean", "customer_geo_quality_flag"]
    ].assign(Entity="Customer")
    unmatched_cust = unmatched_cust.rename(
        columns={
            "customer_zip_code_prefix": "zip_code_prefix",
            "customer_city_clean": "city_clean",
            "customer_state_clean": "state_clean",
            "customer_geo_quality_flag": "reason",
        }
    )
    unmatched_sell = sell_merged[~sell_merged["seller_has_valid_geo"]][
        ["seller_zip_code_prefix", "seller_city_clean", "seller_state_clean", "seller_geo_quality_flag"]
    ].assign(Entity="Seller")
    unmatched_sell = unmatched_sell.rename(
        columns={
            "seller_zip_code_prefix": "zip_code_prefix",
            "seller_city_clean": "city_clean",
            "seller_state_clean": "state_clean",
            "seller_geo_quality_flag": "reason",
        }
    )
    unmatched_all = pd.concat([unmatched_cust, unmatched_sell], ignore_index=True)
    unmatched_summary = (
        unmatched_all.groupby(["Entity", "zip_code_prefix", "city_clean", "state_clean", "reason"], dropna=False)
        .size()
        .reset_index(name="Affected_Rows")
        .sort_values(["Entity", "Affected_Rows"], ascending=[True, False])
    )
    unmatched_summary.to_csv(out_tables_dir / "geolocation_unmatched_keys.csv", index=False, encoding="utf-8")

    cust_merged.to_parquet(interim_dir / "customers_enriched.parquet", index=False)
    sell_merged.to_parquet(interim_dir / "sellers_enriched.parquet", index=False)

    add_cleaning_log(
        cleaning_logs,
        "CLN-ENT-01",
        "olist_customers_dataset.csv; olist_sellers_dataset.csv",
        "zip_code_prefix, city, state",
        "ZIP_PADDING & GEO_ENRICHMENT",
        len(cust_merged) + len(sell_merged),
        "Chuẩn hóa ZIP 5 ký tự, trim/lowercase city, LEFT JOIN geolocation_by_zip (validate='many_to_one'), giữ nguyên state/city gốc",
        "ZIP kiểu int64; chưa gắn tọa độ",
        f"Customers không có tọa độ hợp lệ: {int((~cust_merged['customer_has_valid_geo']).sum())}; Sellers: {int((~sell_merged['seller_has_valid_geo']).sum())}",
        "Không điền tọa độ giả từ thành phố khác; không ghi đè city/state gốc",
    )
    return cust_merged, sell_merged


def clean_products(
    cfg: dict[str, Any],
    cleaning_logs: list[dict[str, Any]],
) -> pd.DataFrame:
    """Normalize products, join English category translations, and flag anomalies."""
    raw_dir = resolve_project_path(cfg["paths"]["raw_data_dir"])
    interim_dir = resolve_project_path(cfg["paths"]["interim_dir"])
    out_tables_dir = resolve_project_path(cfg["paths"]["integration_tables_dir"])

    products = pd.read_csv(raw_dir / "olist_products_dataset.csv")
    trans = pd.read_csv(raw_dir / "product_category_name_translation.csv")
    assert products["product_id"].is_unique, "product_id must be unique"
    assert trans["product_category_name"].is_unique, "product_category_name must be unique in translation"

    products["product_category_name"] = normalize_text_category(products["product_category_name"], case="lower")
    trans["product_category_name"] = normalize_text_category(trans["product_category_name"], case="lower")
    trans["product_category_name_english"] = normalize_text_category(trans["product_category_name_english"], case="lower")

    merged = products.merge(
        trans,
        on="product_category_name",
        how="left",
        validate="many_to_one",
    )
    assert len(merged) == len(products), "Row count changed during Products->Translation join"

    merged["missing_category"] = merged["product_category_name"].isna()
    merged["missing_category_translation"] = (~merged["missing_category"]) & merged["product_category_name_english"].isna()

    merged["product_category_clean_pt"] = merged["product_category_name"].fillna(cfg["products"]["missing_category_label"])
    # Distinguish missing_category ('unknown') vs untranslated category (retain original PT name rather than inventing English)
    merged["product_category_clean_en"] = np.where(
        merged["missing_category"],
        cfg["products"]["missing_category_label"],
        merged["product_category_name_english"].fillna(merged["product_category_name"]),
    )
    merged["product_category_clean_en"] = merged["product_category_clean_en"].astype("string")

    merged["zero_weight"] = merged["product_weight_g"].fillna(-1) == 0
    dim_cols = ["product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"]
    merged["missing_dimensions"] = merged[dim_cols].isna().any(axis=1)
    merged["invalid_dimensions"] = (
        (merged["product_weight_g"] < 0)
        | (merged["product_length_cm"] <= 0)
        | (merged["product_height_cm"] <= 0)
        | (merged["product_width_cm"] <= 0)
    ).fillna(False)

    valid_vol_mask = (
        merged["product_length_cm"].notna()
        & merged["product_height_cm"].notna()
        & merged["product_width_cm"].notna()
        & (merged["product_length_cm"] > 0)
        & (merged["product_height_cm"] > 0)
        & (merged["product_width_cm"] > 0)
    )
    merged["product_volume_cm3"] = np.where(
        valid_vol_mask,
        merged["product_length_cm"] * merged["product_height_cm"] * merged["product_width_cm"],
        np.nan,
    )

    summary_rows = [
        {"Metric": "Total products", "Count": len(merged)},
        {"Metric": "Missing product_category_name", "Count": int(merged["missing_category"].sum())},
        {"Metric": "Has category but missing English translation", "Count": int(merged["missing_category_translation"].sum())},
        {"Metric": "Products with zero_weight (product_weight_g == 0)", "Count": int(merged["zero_weight"].sum())},
        {"Metric": "Products with missing dimensions/weight", "Count": int(merged["missing_dimensions"].sum())},
        {"Metric": "Products with invalid dimensions (<=0)", "Count": int(merged["invalid_dimensions"].sum())},
        {"Metric": "Products with valid product_volume_cm3", "Count": int(valid_vol_mask.sum())},
    ]
    pd.DataFrame(summary_rows).to_csv(out_tables_dir / "product_cleaning_summary.csv", index=False, encoding="utf-8")

    merged.to_parquet(interim_dir / "products_enriched.parquet", index=False)

    add_cleaning_log(
        cleaning_logs,
        "CLN-PRD-01",
        "olist_products_dataset.csv",
        "product_category_name, weight, dimensions",
        "MISSING_CATEGORY & UNTRANSLATED & ZERO_WEIGHT",
        int(merged["missing_category"].sum() + merged["missing_category_translation"].sum() + merged["zero_weight"].sum()),
        "Gán 'unknown' cho danh mục thiếu, giữ tên gốc cho danh mục chưa có bản dịch, gắn cờ zero_weight/missing_dimensions và tính volume khi kích thước > 0",
        f"610 thiếu danh mục; {int(merged['missing_category_translation'].sum())} chưa có bản dịch; 4 weight=0",
        "Phân tách rõ missing_category vs missing_category_translation; bảo toàn trọng lượng gốc",
        "Không tự dịch danh mục giả và không tự điền trung bình toàn cục cho thuộc tính thiếu",
    )
    return merged
