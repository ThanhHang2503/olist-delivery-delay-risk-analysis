"""Point-in-Time historical lookup supporting both single-seller and multi-seller inference (W27 / DEC-024)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.feature_engineering.point_in_time import _asof_prefix_lookup, _to_us_int64


def lookup_order_historical_features(
    prediction_timestamp: str | pd.Timestamp,
    primary_seller_id: str,
    all_seller_ids: list[str],
    route_pair: str,
    event_store: dict[str, pd.DataFrame],
    low_history_threshold: int = 5,
    order_id: str = "NEW_INFERENCE_ORDER",
) -> dict[str, Any]:
    """Compute exact PIT 27 historical features matching compute_point_in_time_historical_features for 1 or N sellers."""
    ts = pd.Timestamp(prediction_timestamp)
    ts_us = _to_us_int64(pd.Series([ts]))
    oid_arr = np.array([str(order_id)])
    ps_arr = np.array([str(primary_seller_id)])
    r_arr = np.array([str(route_pair)])

    s_app = _asof_prefix_lookup(ps_arr, ts_us, oid_arr, event_store["seller_approval_events"], low_history_threshold, "seller", False)
    s_del = _asof_prefix_lookup(ps_arr, ts_us, oid_arr, event_store["seller_delivery_events"], low_history_threshold, "seller", True)
    r_app = _asof_prefix_lookup(r_arr, ts_us, oid_arr, event_store["route_approval_events"], low_history_threshold, "route", False)
    r_del = _asof_prefix_lookup(r_arr, ts_us, oid_arr, event_store["route_delivery_events"], low_history_threshold, "route", True)

    # Exact multi-seller bridge aggregation identical to batch point_in_time.py!
    uniq_sellers = list(dict.fromkeys(str(s) for s in all_seller_ids)) if all_seller_ids else [str(primary_seller_id)]
    n_u = len(uniq_sellers)
    sb_s_arr = np.array(uniq_sellers)
    sb_ts_arr = np.repeat(ts_us, n_u)
    sb_oid_arr = np.repeat(oid_arr, n_u)
    sb_del = _asof_prefix_lookup(sb_s_arr, sb_ts_arr, sb_oid_arr, event_store["seller_delivery_events"], low_history_threshold, "sb", True)

    rates = sb_del["sb_hist_late_rate"].astype("float64")
    has_h = sb_del["sb_has_history"].astype("float64")
    cold_f = sb_del["sb_cold_start_flag"].astype("float64")
    valid_rates = rates[~np.isnan(rates)]

    def _fval(v: Any) -> float:
        return float(v) if not np.isnan(v) else np.nan

    def _ival(v: Any) -> int:
        return int(v)

    return {
        # Primary seller (11)
        "seller_hist_approved_order_count": _ival(s_app["seller_hist_approved_order_count"][0]),
        "seller_hist_order_count_30d": _ival(s_app["seller_hist_order_count_30d"][0]),
        "seller_hist_order_count_90d": _ival(s_app["seller_hist_order_count_90d"][0]),
        "seller_hist_completed_delivery_count": _ival(s_del["seller_hist_completed_delivery_count"][0]),
        "seller_hist_late_order_count": _ival(s_del["seller_hist_late_order_count"][0]),
        "seller_hist_late_rate": _fval(s_del["seller_hist_late_rate"][0]),
        "seller_hist_mean_delay_days": _fval(s_del["seller_hist_mean_delay_days"][0]),
        "seller_hist_mean_delivery_hours": _fval(s_del["seller_hist_mean_delivery_hours"][0]),
        "seller_has_history": _ival(s_del["seller_has_history"][0]),
        "seller_cold_start_flag": _ival(s_del["seller_cold_start_flag"][0]),
        "seller_low_history_sample_flag": _ival(s_del["seller_low_history_sample_flag"][0]),
        # Multi-seller bridge (5)
        "sellers_hist_mean_late_rate": float(np.mean(valid_rates)) if len(valid_rates) > 0 else np.nan,
        "sellers_hist_max_late_rate": float(np.max(valid_rates)) if len(valid_rates) > 0 else np.nan,
        "sellers_hist_min_late_rate": float(np.min(valid_rates)) if len(valid_rates) > 0 else np.nan,
        "sellers_with_history_ratio": float(np.mean(has_h)),
        "sellers_cold_start_count": int(np.sum(cold_f)),
        # Route (11)
        "route_hist_approved_order_count": _ival(r_app["route_hist_approved_order_count"][0]),
        "route_hist_order_count_30d": _ival(r_app["route_hist_order_count_30d"][0]),
        "route_hist_order_count_90d": _ival(r_app["route_hist_order_count_90d"][0]),
        "route_hist_completed_delivery_count": _ival(r_del["route_hist_completed_delivery_count"][0]),
        "route_hist_late_count": _ival(r_del["route_hist_late_order_count"][0]),
        "route_hist_late_rate": _fval(r_del["route_hist_late_rate"][0]),
        "route_hist_mean_delay_days": _fval(r_del["route_hist_mean_delay_days"][0]),
        "route_hist_mean_delivery_hours": _fval(r_del["route_hist_mean_delivery_hours"][0]),
        "route_has_history": _ival(r_del["route_has_history"][0]),
        "route_cold_start_flag": _ival(r_del["route_cold_start_flag"][0]),
        "route_low_history_sample_flag": _ival(r_del["route_low_history_sample_flag"][0]),
    }
