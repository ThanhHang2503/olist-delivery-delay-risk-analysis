"""Shared Inference Feature Builder ensuring 100% Training-Serving Parity (W27)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.feature_engineering.base_features import BASE_FEATURE_LIST, compute_base_features
from src.inference.historical_lookup import lookup_order_historical_features
from src.inference.input_validation import validate_structured_order_payload
from src.preprocessing.aggregators import _haversine_km
from src.preprocessing.normalizers import normalize_text_category


def _aggregate_payload_to_clean_order_row(payload: dict[str, Any]) -> tuple[pd.DataFrame, str, list[str]]:
    """Aggregate structured Order + Items + Payments using exact order_integrator/aggregators rules."""
    validate_structured_order_payload(payload)
    oi = payload["order_info"]
    items_df = pd.DataFrame(payload["items"])
    pay_list = payload.get("payments") or []

    oid = str(oi.get("order_id", "NEW_INFERENCE_ORDER"))
    t0 = pd.Timestamp(oi["order_purchase_timestamp"])
    t1 = pd.Timestamp(oi["order_approved_at"])
    est = pd.Timestamp(oi["order_estimated_delivery_date"])

    # Items enrichment matching aggregators.py
    items_df = items_df.sort_values(["order_item_id"]).reset_index(drop=True)
    if "product_category_clean_en" not in items_df.columns:
        items_df["product_category_clean_en"] = pd.Series("unknown", index=items_df.index, dtype="string")
    else:
        items_df["product_category_clean_en"] = normalize_text_category(
            items_df["product_category_clean_en"], case="lower"
        ).fillna("unknown")
    if "seller_state_clean" not in items_df.columns:
        items_df["seller_state_clean"] = pd.Series("UNKNOWN", index=items_df.index, dtype="string")
    else:
        items_df["seller_state_clean"] = items_df["seller_state_clean"].astype("string").fillna("UNKNOWN")

    for col in ["product_weight_g", "product_volume_cm3", "seller_customer_distance_km", "seller_lat", "seller_lng"]:
        if col not in items_df.columns:
            items_df[col] = np.nan

    # Compute Haversine distance ONLY if precomputed distance absent AND both lat/lng provided
    if items_df["seller_customer_distance_km"].isna().all() and oi.get("customer_lat") is not None and oi.get("customer_lng") is not None:
        c_lat = pd.Series(float(oi["customer_lat"]), index=items_df.index)
        c_lng = pd.Series(float(oi["customer_lng"]), index=items_df.index)
        items_df["seller_customer_distance_km"] = _haversine_km(
            items_df["seller_lat"].astype("float64"),
            items_df["seller_lng"].astype("float64"),
            c_lat,
            c_lng,
        )

    if "zero_weight" not in items_df.columns:
        items_df["zero_weight"] = items_df["product_weight_g"].notna() & (items_df["product_weight_g"].astype("float64") == 0)
    else:
        items_df["zero_weight"] = items_df["zero_weight"].fillna(False).astype(bool)

    valid_w = items_df["product_weight_g"].notna()
    valid_v = items_df["product_volume_cm3"].notna()
    valid_w_cnt = int(valid_w.sum())
    miss_w_cnt = int((~valid_w).sum())
    valid_v_cnt = int(valid_v.sum())
    miss_v_cnt = int((~valid_v).sum())

    n_items = int(len(items_df))
    tot_w = float(items_df["product_weight_g"].sum()) if valid_w_cnt > 0 else np.nan
    max_w = float(items_df["product_weight_g"].max()) if valid_w_cnt > 0 else np.nan
    tot_v = float(items_df["product_volume_cm3"].sum()) if valid_v_cnt > 0 else np.nan
    max_v = float(items_df["product_volume_cm3"].max()) if valid_v_cnt > 0 else np.nan

    dist_s = items_df["seller_customer_distance_km"].astype("float64")
    has_dist = dist_s.notna()

    # Representative item (DECISION 02: highest price, tie-break lowest order_item_id)
    rep_item = items_df.sort_values(["price", "order_item_id"], ascending=[False, True]).iloc[0]
    primary_seller_id = str(rep_item["seller_id"])
    all_seller_ids = [str(s) for s in items_df["seller_id"].dropna().unique().tolist()]

    # Payments aggregation matching aggregate_payments()
    if len(pay_list) > 0:
        pay_df = pd.DataFrame(pay_list)
        pay_df["payment_type"] = normalize_text_category(pay_df["payment_type"], case="lower")
        rep_pay = pay_df.sort_values(["payment_value", "payment_sequential"], ascending=[False, True]).iloc[0]
        total_pay = float(pay_df["payment_value"].sum())
        pay_cnt = float(len(pay_df))
        n_pay_types = float(pay_df["payment_type"].nunique())
        max_inst = float(pay_df["payment_installments"].max())
        has_voucher = bool((pay_df["payment_type"] == "voucher").any())
        is_multi_pay = n_pay_types > 1
        prim_pay_type = str(rep_pay["payment_type"])
    else:
        total_pay = np.nan
        pay_cnt = 0.0
        n_pay_types = 0.0
        max_inst = np.nan
        has_voucher = False
        is_multi_pay = False
        prim_pay_type = None

    row = {
        "order_id": oid,
        "order_purchase_timestamp": t0,
        "order_approved_at": t1,
        "order_estimated_delivery_date": est,
        "estimated_delivery_window_days": float((est.normalize() - t0.normalize()).days),
        "n_items": n_items,
        "n_distinct_products": int(items_df["product_id"].nunique()),
        "n_distinct_sellers": int(items_df["seller_id"].nunique()),
        "n_distinct_categories": int(items_df["product_category_clean_en"].nunique()),
        "is_multi_seller": int(items_df["seller_id"].nunique() > 1),
        "is_multi_category": int(items_df["product_category_clean_en"].nunique() > 1),
        "total_price": float(items_df["price"].sum()),
        "total_freight": float(items_df["freight_value"].sum()),
        "mean_item_price": float(items_df["price"].mean()),
        "min_item_price": float(items_df["price"].min()),
        "max_item_price": float(items_df["price"].max()),
        "primary_item_price": float(rep_item["price"]),
        "total_payment_value": total_pay,
        "payment_count": pay_cnt,
        "n_distinct_payment_types": n_pay_types,
        "max_payment_installments": max_inst,
        "has_voucher": has_voucher,
        "is_multi_payment_type": is_multi_pay,
        "primary_payment_type": prim_pay_type,
        "total_product_weight_g": tot_w,
        "max_product_weight_g": max_w,
        "total_product_volume_cm3": tot_v,
        "max_product_volume_cm3": max_v,
        "primary_category_english": str(rep_item["product_category_clean_en"]),
        "valid_weight_item_count": valid_w_cnt,
        "missing_weight_item_count": miss_w_cnt,
        "valid_volume_item_count": valid_v_cnt,
        "missing_volume_item_count": miss_v_cnt,
        "weight_coverage_rate": valid_w_cnt / n_items,
        "volume_coverage_rate": valid_v_cnt / n_items,
        "has_complete_weight": miss_w_cnt == 0,
        "has_complete_volume": miss_v_cnt == 0,
        "customer_state_clean": str(oi["customer_state_clean"]),
        "primary_seller_state": str(rep_item["seller_state_clean"]),
        "primary_seller_distance_km": float(rep_item["seller_customer_distance_km"]) if pd.notna(rep_item["seller_customer_distance_km"]) else np.nan,
        "min_seller_customer_distance_km": float(dist_s.min()) if has_dist.any() else np.nan,
        "max_seller_customer_distance_km": float(dist_s.max()) if has_dist.any() else np.nan,
        "mean_seller_customer_distance_km": float(dist_s.mean()) if has_dist.any() else np.nan,
        "customer_has_valid_geo": bool(oi.get("customer_has_valid_geo", False)),
        "customer_geo_high_dispersion": bool(oi.get("customer_geo_high_dispersion", False)),
    }
    return pd.DataFrame([row]), primary_seller_id, all_seller_ids


def build_inference_features_from_payload(
    payload: dict[str, Any],
    event_store: dict[str, pd.DataFrame] | None = None,
    feature_set: str = "B",
) -> pd.DataFrame:
    """Compute exact Feature Set A (66) or B (93) from a raw business payload using shared offline logic."""
    agg_df, primary_seller_id, all_seller_ids = _aggregate_payload_to_clean_order_row(payload)
    base_df = compute_base_features(agg_df)

    if feature_set == "A":
        return base_df[["order_id"] + BASE_FEATURE_LIST]

    if event_store is None:
        raise ValueError("Historical event_store is required to build Feature Set B / B1 / B2.")

    hist = lookup_order_historical_features(
        prediction_timestamp=agg_df.loc[0, "order_approved_at"],
        primary_seller_id=primary_seller_id,
        all_seller_ids=all_seller_ids,
        route_pair=str(base_df.loc[0, "route_pair"]),
        event_store=event_store,
        order_id=str(agg_df.loc[0, "order_id"]),
    )
    for k, v in hist.items():
        base_df[k] = v

    # Ensure integer flags/counts keep exact int64 dtype matching feature_set_b.parquet
    for int_col in [
        "seller_hist_approved_order_count", "seller_hist_order_count_30d", "seller_hist_order_count_90d",
        "seller_hist_completed_delivery_count", "seller_hist_late_order_count",
        "seller_has_history", "seller_cold_start_flag", "seller_low_history_sample_flag",
        "sellers_cold_start_count",
        "route_hist_approved_order_count", "route_hist_order_count_30d", "route_hist_order_count_90d",
        "route_hist_completed_delivery_count", "route_hist_late_count",
        "route_has_history", "route_cold_start_flag", "route_low_history_sample_flag",
    ]:
        base_df[int_col] = base_df[int_col].astype("int64")
    for flt_col in [
        "seller_hist_late_rate", "seller_hist_mean_delay_days", "seller_hist_mean_delivery_hours",
        "sellers_hist_mean_late_rate", "sellers_hist_max_late_rate", "sellers_hist_min_late_rate",
        "sellers_with_history_ratio",
        "route_hist_late_rate", "route_hist_mean_delay_days", "route_hist_mean_delivery_hours",
    ]:
        base_df[flt_col] = base_df[flt_col].astype("float64")

    return base_df
