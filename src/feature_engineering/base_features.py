"""Stateless Base Feature Engineering (Feature Set A) for offline batch and single-order T1 inference."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd


BASE_FEATURE_LIST: list[str] = [
    # Time (T0 & T1)
    "purchase_month",
    "purchase_day_of_week",
    "purchase_hour",
    "is_purchase_weekend",
    "approved_hour",
    "approved_day_of_week",
    "approval_time_hours",
    "purchase_month_sin",
    "purchase_month_cos",
    "purchase_dow_sin",
    "purchase_dow_cos",
    "purchase_hour_sin",
    "purchase_hour_cos",
    # Delivery commitment (T0 & T1)
    "estimated_delivery_window_days",
    "remaining_promised_delivery_time_at_t1_days",
    "estimated_delivery_day_of_week",
    # Order complexity
    "n_items",
    "n_distinct_products",
    "n_distinct_sellers",
    "n_distinct_categories",
    "is_multi_seller",
    "is_multi_category",
    # Value & Freight
    "total_price",
    "total_freight",
    "mean_item_price",
    "min_item_price",
    "max_item_price",
    "primary_item_price",
    "freight_ratio",
    "freight_per_item",
    "value_per_item",
    # Payment (T1 snapshot)
    "total_payment_value",
    "payment_count",
    "n_distinct_payment_types",
    "max_payment_installments",
    "has_voucher",
    "is_multi_payment_type",
    "primary_payment_type",
    # Product physical attributes
    "total_product_weight_g",
    "max_product_weight_g",
    "total_product_volume_cm3",
    "max_product_volume_cm3",
    "primary_category_english",
    "weight_coverage_rate",
    "volume_coverage_rate",
    "has_complete_weight",
    "has_complete_volume",
    "missing_weight_flag",
    "missing_volume_flag",
    # Geography & route
    "customer_state_clean",
    "primary_seller_state",
    "route_pair",
    "is_interstate_route",
    "primary_seller_distance_km",
    "min_seller_customer_distance_km",
    "max_seller_customer_distance_km",
    "mean_seller_customer_distance_km",
    "missing_distance_flag",
    "customer_has_valid_geo",
    "customer_geo_high_dispersion",
    # Domain interactions
    "freight_per_kg",
    "weight_per_item",
    "volume_per_item",
    "distance_x_weight_kg",
    "distance_x_freight",
    "promised_days_per_100km",
]


def _safe_div(num: pd.Series, den: pd.Series) -> pd.Series:
    n = num.astype("float64")
    d = den.astype("float64")
    valid = n.notna() & d.notna() & (d > 0)
    out = pd.Series(np.nan, index=num.index, dtype="float64")
    out.loc[valid] = n.loc[valid] / d.loc[valid]
    return out


def compute_base_features(df: pd.DataFrame) -> pd.DataFrame:
    """Compute Feature Set A deterministically without fitting any parameter from data.

    Expects pre-filtered eligible rows (or single-row DataFrame matching clean_orders schema).
    Returns DataFrame with ['order_id'] + BASE_FEATURE_LIST.
    """
    out = pd.DataFrame({"order_id": df["order_id"].astype(str)}, index=df.index)

    t0 = pd.to_datetime(df["order_purchase_timestamp"])
    t1 = pd.to_datetime(df["order_approved_at"])
    est = pd.to_datetime(df["order_estimated_delivery_date"])

    # Time features
    out["purchase_month"] = t0.dt.month.astype("Int64")
    out["purchase_day_of_week"] = t0.dt.day_of_week.astype("Int64")
    out["purchase_hour"] = t0.dt.hour.astype("Int64")
    out["is_purchase_weekend"] = t0.dt.day_of_week.isin([5, 6]).astype("int64")
    out["approved_hour"] = t1.dt.hour.astype("Int64")
    out["approved_day_of_week"] = t1.dt.day_of_week.astype("Int64")
    out["approval_time_hours"] = (t1 - t0).dt.total_seconds() / 3600.0

    # Pure cyclical encodings
    out["purchase_month_sin"] = np.sin(2.0 * math.pi * out["purchase_month"].astype(float) / 12.0)
    out["purchase_month_cos"] = np.cos(2.0 * math.pi * out["purchase_month"].astype(float) / 12.0)
    out["purchase_dow_sin"] = np.sin(2.0 * math.pi * out["purchase_day_of_week"].astype(float) / 7.0)
    out["purchase_dow_cos"] = np.cos(2.0 * math.pi * out["purchase_day_of_week"].astype(float) / 7.0)
    out["purchase_hour_sin"] = np.sin(2.0 * math.pi * out["purchase_hour"].astype(float) / 24.0)
    out["purchase_hour_cos"] = np.cos(2.0 * math.pi * out["purchase_hour"].astype(float) / 24.0)

    # Delivery commitment at T0 & T1
    out["estimated_delivery_window_days"] = df["estimated_delivery_window_days"].astype("float64")
    out["remaining_promised_delivery_time_at_t1_days"] = (est - t1).dt.total_seconds() / 86400.0
    out["estimated_delivery_day_of_week"] = est.dt.day_of_week.astype("Int64")

    # Complexity
    out["n_items"] = df["n_items"].astype("int64")
    out["n_distinct_products"] = df["n_distinct_products"].astype("int64")
    out["n_distinct_sellers"] = df["n_distinct_sellers"].astype("int64")
    out["n_distinct_categories"] = df["n_distinct_categories"].astype("int64")
    out["is_multi_seller"] = df["is_multi_seller"].astype("int64")
    out["is_multi_category"] = df["is_multi_category"].astype("int64")

    # Value & Freight
    out["total_price"] = df["total_price"].astype("float64")
    out["total_freight"] = df["total_freight"].astype("float64")
    out["mean_item_price"] = df["mean_item_price"].astype("float64")
    out["min_item_price"] = df["min_item_price"].astype("float64")
    out["max_item_price"] = df["max_item_price"].astype("float64")
    out["primary_item_price"] = df["primary_item_price"].astype("float64")
    out["freight_ratio"] = _safe_div(out["total_freight"], out["total_price"])
    out["freight_per_item"] = _safe_div(out["total_freight"], out["n_items"])
    out["value_per_item"] = _safe_div(out["total_price"], out["n_items"])

    # Payment
    out["total_payment_value"] = df["total_payment_value"].astype("float64")
    out["payment_count"] = df["payment_count"].astype("float64")
    out["n_distinct_payment_types"] = df["n_distinct_payment_types"].astype("float64")
    out["max_payment_installments"] = df["max_payment_installments"].astype("float64")
    out["has_voucher"] = df["has_voucher"].fillna(False).astype("int64")
    out["is_multi_payment_type"] = df["is_multi_payment_type"].fillna(False).astype("int64")
    out["primary_payment_type"] = df["primary_payment_type"].astype("string").fillna("MISSING")

    # Product physical attributes
    out["total_product_weight_g"] = df["total_product_weight_g"].astype("float64")
    out["max_product_weight_g"] = df["max_product_weight_g"].astype("float64")
    out["total_product_volume_cm3"] = df["total_product_volume_cm3"].astype("float64")
    out["max_product_volume_cm3"] = df["max_product_volume_cm3"].astype("float64")
    out["primary_category_english"] = df["primary_category_english"].astype("string").fillna("unknown")
    out["weight_coverage_rate"] = df["weight_coverage_rate"].astype("float64")
    out["volume_coverage_rate"] = df["volume_coverage_rate"].astype("float64")
    out["has_complete_weight"] = df["has_complete_weight"].fillna(False).astype("int64")
    out["has_complete_volume"] = df["has_complete_volume"].fillna(False).astype("int64")
    out["missing_weight_flag"] = (
        (df["missing_weight_item_count"].fillna(0) > 0) | df["total_product_weight_g"].isna()
    ).astype("int64")
    out["missing_volume_flag"] = (
        (df["missing_volume_item_count"].fillna(0) > 0) | df["total_product_volume_cm3"].isna()
    ).astype("int64")

    # Geography & route
    cust_st = df["customer_state_clean"].astype("string").fillna("UNKNOWN")
    sell_st = df["primary_seller_state"].astype("string").fillna("UNKNOWN")
    out["customer_state_clean"] = cust_st
    out["primary_seller_state"] = sell_st
    out["route_pair"] = sell_st + " -> " + cust_st
    out["is_interstate_route"] = (
        (cust_st != "UNKNOWN") & (sell_st != "UNKNOWN") & (cust_st != sell_st)
    ).astype("int64")
    out["primary_seller_distance_km"] = df["primary_seller_distance_km"].astype("float64")
    out["min_seller_customer_distance_km"] = df["min_seller_customer_distance_km"].astype("float64")
    out["max_seller_customer_distance_km"] = df["max_seller_customer_distance_km"].astype("float64")
    out["mean_seller_customer_distance_km"] = df["mean_seller_customer_distance_km"].astype("float64")
    out["missing_distance_flag"] = df["primary_seller_distance_km"].isna().astype("int64")
    out["customer_has_valid_geo"] = df["customer_has_valid_geo"].fillna(False).astype("int64")
    out["customer_geo_high_dispersion"] = df["customer_geo_high_dispersion"].fillna(False).astype("int64")

    # Domain interactions (safe, bounded, no inf)
    w_kg = out["total_product_weight_g"] / 1000.0
    valid_w_kg = (out["has_complete_weight"] == 1) & w_kg.notna() & (w_kg > 0)
    out["freight_per_kg"] = np.where(valid_w_kg, out["total_freight"] / w_kg, np.nan)

    out["weight_per_item"] = _safe_div(out["total_product_weight_g"], df["valid_weight_item_count"])
    out["volume_per_item"] = _safe_div(out["total_product_volume_cm3"], df["valid_volume_item_count"])

    both_dw = out["primary_seller_distance_km"].notna() & w_kg.notna()
    out["distance_x_weight_kg"] = np.where(both_dw, out["primary_seller_distance_km"] * w_kg, np.nan)

    both_df = out["primary_seller_distance_km"].notna() & out["total_freight"].notna()
    out["distance_x_freight"] = np.where(both_df, out["primary_seller_distance_km"] * out["total_freight"], np.nan)

    dist_100 = (out["primary_seller_distance_km"] / 100.0).clip(lower=0.1)
    out["promised_days_per_100km"] = np.where(
        out["primary_seller_distance_km"].notna() & out["remaining_promised_delivery_time_at_t1_days"].notna(),
        out["remaining_promised_delivery_time_at_t1_days"] / dist_100,
        np.nan,
    )

    return out[["order_id"] + BASE_FEATURE_LIST].reset_index(drop=True)
