"""Vectorized O(N log N) Point-in-Time As-Of Engine for Seller & Route History (TASK 04.10-04.12)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


DAY_US = 86_400 * 1_000_000  # microseconds in 1 day (clean_orders uses datetime64[us])


def _to_us_int64(ts_series: pd.Series) -> np.ndarray:
    """Convert datetime series cleanly to int64 microseconds since epoch."""
    return pd.to_datetime(ts_series).astype("datetime64[us]").astype("int64").to_numpy()


def _asof_prefix_lookup(
    queries_entity: np.ndarray,
    queries_ts_us: np.ndarray,
    queries_order_id: np.ndarray,
    events_df: pd.DataFrame,
    low_history_threshold: int = 5,
    prefix: str = "seller",
    is_delivery: bool = False,
) -> dict[str, np.ndarray]:
    """Perform exact strict '<' as-of lookup per entity using np.searchsorted and prefix sums."""
    n_q = len(queries_entity)
    cnt_exp = np.zeros(n_q, dtype=np.int64)
    cnt_30d = np.zeros(n_q, dtype=np.int64)
    cnt_90d = np.zeros(n_q, dtype=np.int64)
    max_ts_used = np.full(n_q, -1, dtype=np.int64)
    self_excl_hits = np.zeros(n_q, dtype=np.int64)

    late_sum = np.zeros(n_q, dtype=np.float64)
    delay_sum = np.zeros(n_q, dtype=np.float64)
    hours_sum = np.zeros(n_q, dtype=np.float64)

    # Index events by Entity_ID for fast O(N log N) lookup
    ev_sorted = events_df.sort_values(["Entity_ID", "Available_At", "Order_ID"]).reset_index(drop=True)
    ev_ent = ev_sorted["Entity_ID"].to_numpy()
    ev_t = _to_us_int64(ev_sorted["Available_At"])
    ev_oid = ev_sorted["Order_ID"].to_numpy()
    ev_late = ev_sorted["Observed_Late"].to_numpy(dtype=np.float64)
    ev_delay = ev_sorted["Observed_Delay_Days"].to_numpy(dtype=np.float64)
    ev_hrs = ev_sorted["Observed_Delivery_Hours"].to_numpy(dtype=np.float64)

    # Find slice boundaries per entity in events
    uniq_ent, start_idx, counts = np.unique(ev_ent, return_index=True, return_counts=True)
    ev_slices = {str(e): (int(s), int(s + c)) for e, s, c in zip(uniq_ent, start_idx, counts)}

    # Group query indices by Entity_ID cleanly
    q_order = np.argsort(queries_entity, kind="mergesort")
    q_ent_sorted = queries_entity[q_order]
    q_uniq, q_starts, q_cnts = np.unique(q_ent_sorted, return_index=True, return_counts=True)

    w30 = 30 * DAY_US
    w90 = 90 * DAY_US

    for ent_val, qs, qc in zip(q_uniq, q_starts, q_cnts):
        ent_key = str(ent_val)
        if ent_key not in ev_slices:
            continue
        es, ee = ev_slices[ent_key]
        sub_t = ev_t[es:ee]
        sub_oid = ev_oid[es:ee]

        q_idxs = q_order[qs : qs + qc]
        q_ts = queries_ts_us[q_idxs]
        q_oids = queries_order_id[q_idxs]

        # Strict '<' searchsorted: side="left" guarantees every matched event has Available_At < Prediction_Timestamp
        hi = np.searchsorted(sub_t, q_ts, side="left")
        lo30 = np.searchsorted(sub_t, q_ts - w30, side="left")
        lo90 = np.searchsorted(sub_t, q_ts - w90, side="left")

        cnt_exp[q_idxs] = hi
        cnt_30d[q_idxs] = hi - lo30
        cnt_90d[q_idxs] = hi - lo90

        has_ev = hi > 0
        if np.any(has_ev):
            max_ts_used[q_idxs[has_ev]] = sub_t[hi[has_ev] - 1]

        if is_delivery:
            p_late = np.concatenate(([0.0], np.cumsum(np.nan_to_num(ev_late[es:ee], nan=0.0))))
            p_delay = np.concatenate(([0.0], np.cumsum(np.nan_to_num(ev_delay[es:ee], nan=0.0))))
            p_hrs = np.concatenate(([0.0], np.cumsum(np.nan_to_num(ev_hrs[es:ee], nan=0.0))))
            late_sum[q_idxs] = p_late[hi]
            delay_sum[q_idxs] = p_delay[hi]
            hours_sum[q_idxs] = p_hrs[hi]

        # Safety check: verify Source_Order_ID != Current_Order_ID even if ever < T1
        # Check where hi > 0 if current oid somehow existed in sub_oid[:hi]
        # Note: in normal pre-T1 operations Available_At >= T1 for own order, so hi==0 wrt own order,
        # but we still enforce self-exclusion defensively if a test fixture passes an anomaly.
        oid_map = {str(o): pos for pos, o in enumerate(sub_oid)}
        for local_i, (qi, cur_oid, h_i, l30, l90) in enumerate(zip(q_idxs, q_oids, hi, lo30, lo90)):
            pos = oid_map.get(str(cur_oid))
            if pos is not None and pos < h_i:
                self_excl_hits[qi] = 1
                cnt_exp[qi] -= 1
                if pos >= l30:
                    cnt_30d[qi] -= 1
                if pos >= l90:
                    cnt_90d[qi] -= 1
                if is_delivery:
                    late_sum[qi] -= float(ev_late[es + pos])
                    delay_sum[qi] -= float(ev_delay[es + pos])
                    hours_sum[qi] -= float(ev_hrs[es + pos])

    if not is_delivery:
        return {
            f"{prefix}_hist_approved_order_count": cnt_exp,
            f"{prefix}_hist_order_count_30d": cnt_30d,
            f"{prefix}_hist_order_count_90d": cnt_90d,
            f"{prefix}_app_max_ts_us": max_ts_used,
            f"{prefix}_app_self_excl_hits": self_excl_hits,
        }

    late_rate = np.where(cnt_exp > 0, late_sum / np.maximum(cnt_exp, 1), np.nan)
    mean_delay = np.where(cnt_exp > 0, delay_sum / np.maximum(cnt_exp, 1), np.nan)
    mean_hrs = np.where(cnt_exp > 0, hours_sum / np.maximum(cnt_exp, 1), np.nan)
    has_hist = (cnt_exp > 0).astype(np.int64)
    cold_start = (cnt_exp == 0).astype(np.int64)
    low_sample = (cnt_exp < low_history_threshold).astype(np.int64)

    return {
        f"{prefix}_hist_completed_delivery_count": cnt_exp,
        f"{prefix}_hist_completed_delivery_count_30d": cnt_30d,
        f"{prefix}_hist_completed_delivery_count_90d": cnt_90d,
        f"{prefix}_hist_late_order_count": late_sum.astype(np.int64),
        f"{prefix}_hist_late_rate": late_rate,
        f"{prefix}_hist_mean_delay_days": mean_delay,
        f"{prefix}_hist_mean_delivery_hours": mean_hrs,
        f"{prefix}_has_history": has_hist,
        f"{prefix}_cold_start_flag": cold_start,
        f"{prefix}_low_history_sample_flag": low_sample,
        f"{prefix}_del_max_ts_us": max_ts_used,
        f"{prefix}_del_self_excl_hits": self_excl_hits,
    }


def compute_point_in_time_historical_features(
    eligible_orders: pd.DataFrame,
    seller_bridge: pd.DataFrame,
    event_store: dict[str, pd.DataFrame],
    low_history_threshold: int = 5,
) -> dict[str, pd.DataFrame]:
    """Compute exact Point-in-Time Seller (primary + multi-seller aggregation) & Route features."""
    q = eligible_orders[
        ["order_id", "order_approved_at", "primary_seller_id", "primary_seller_state", "customer_state_clean"]
    ].copy()
    q["order_id"] = q["order_id"].astype(str)
    q["primary_seller_id"] = q["primary_seller_id"].astype(str)
    q["route_pair"] = (
        q["primary_seller_state"].astype("string").fillna("UNKNOWN")
        + " -> "
        + q["customer_state_clean"].astype("string").fillna("UNKNOWN")
    ).astype(str)
    q_ts_us = _to_us_int64(q["order_approved_at"])
    q_oid = q["order_id"].to_numpy()

    # 1. Primary Seller history
    p_sell_id = q["primary_seller_id"].to_numpy()
    s_app = _asof_prefix_lookup(
        p_sell_id, q_ts_us, q_oid, event_store["seller_approval_events"],
        low_history_threshold=low_history_threshold, prefix="seller", is_delivery=False,
    )
    s_del = _asof_prefix_lookup(
        p_sell_id, q_ts_us, q_oid, event_store["seller_delivery_events"],
        low_history_threshold=low_history_threshold, prefix="seller", is_delivery=True,
    )

    # 2. All participating sellers per order via bridge (no item double-counting)
    sb_q = seller_bridge[["order_id", "seller_id"]].merge(
        q[["order_id", "order_approved_at"]], on="order_id", how="inner", validate="many_to_one"
    )
    sb_ts_us = _to_us_int64(sb_q["order_approved_at"])
    sb_del = _asof_prefix_lookup(
        sb_q["seller_id"].astype(str).to_numpy(),
        sb_ts_us,
        sb_q["order_id"].astype(str).to_numpy(),
        event_store["seller_delivery_events"],
        low_history_threshold=low_history_threshold,
        prefix="part_seller",
        is_delivery=True,
    )
    sb_res = pd.DataFrame(
        {
            "order_id": sb_q["order_id"].astype(str).to_numpy(),
            "part_rate": sb_del["part_seller_hist_late_rate"],
            "part_has_hist": sb_del["part_seller_has_history"],
            "part_cold": sb_del["part_seller_cold_start_flag"],
        }
    )
    sb_agg = sb_res.groupby("order_id", sort=False).agg(
        sellers_hist_mean_late_rate=("part_rate", "mean"),
        sellers_hist_max_late_rate=("part_rate", "max"),
        sellers_hist_min_late_rate=("part_rate", "min"),
        sellers_with_history_ratio=("part_has_hist", "mean"),
        sellers_cold_start_count=("part_cold", "sum"),
    )

    # 3. Route history (Seller State -> Customer State)
    r_id = q["route_pair"].to_numpy()
    r_app = _asof_prefix_lookup(
        r_id, q_ts_us, q_oid, event_store["route_approval_events"],
        low_history_threshold=low_history_threshold, prefix="route", is_delivery=False,
    )
    r_del = _asof_prefix_lookup(
        r_id, q_ts_us, q_oid, event_store["route_delivery_events"],
        low_history_threshold=low_history_threshold, prefix="route", is_delivery=True,
    )

    seller_feat_df = pd.DataFrame(
        {
            "order_id": q["order_id"].to_numpy(),
            "seller_hist_approved_order_count": s_app["seller_hist_approved_order_count"],
            "seller_hist_order_count_30d": s_app["seller_hist_order_count_30d"],
            "seller_hist_order_count_90d": s_app["seller_hist_order_count_90d"],
            "seller_hist_completed_delivery_count": s_del["seller_hist_completed_delivery_count"],
            "seller_hist_late_order_count": s_del["seller_hist_late_order_count"],
            "seller_hist_late_rate": s_del["seller_hist_late_rate"],
            "seller_hist_mean_delay_days": s_del["seller_hist_mean_delay_days"],
            "seller_hist_mean_delivery_hours": s_del["seller_hist_mean_delivery_hours"],
            "seller_has_history": s_del["seller_has_history"],
            "seller_cold_start_flag": s_del["seller_cold_start_flag"],
            "seller_low_history_sample_flag": s_del["seller_low_history_sample_flag"],
        }
    ).merge(sb_agg, on="order_id", how="left")

    route_feat_df = pd.DataFrame(
        {
            "order_id": q["order_id"].to_numpy(),
            "route_hist_approved_order_count": r_app["route_hist_approved_order_count"],
            "route_hist_order_count_30d": r_app["route_hist_order_count_30d"],
            "route_hist_order_count_90d": r_app["route_hist_order_count_90d"],
            "route_hist_completed_delivery_count": r_del["route_hist_completed_delivery_count"],
            "route_hist_late_count": r_del["route_hist_late_order_count"],
            "route_hist_late_rate": r_del["route_hist_late_rate"],
            "route_hist_mean_delay_days": r_del["route_hist_mean_delay_days"],
            "route_hist_mean_delivery_hours": r_del["route_hist_mean_delivery_hours"],
            "route_has_history": r_del["route_has_history"],
            "route_cold_start_flag": r_del["route_cold_start_flag"],
            "route_low_history_sample_flag": r_del["route_low_history_sample_flag"],
        }
    )

    provenance_df = pd.DataFrame(
        {
            "order_id": q["order_id"].to_numpy(),
            "prediction_timestamp_us": q_ts_us,
            "seller_app_max_ts_us": s_app["seller_app_max_ts_us"],
            "seller_del_max_ts_us": s_del["seller_del_max_ts_us"],
            "route_app_max_ts_us": r_app["route_app_max_ts_us"],
            "route_del_max_ts_us": r_del["route_del_max_ts_us"],
            "self_excl_hits_total": (
                s_app["seller_app_self_excl_hits"]
                + s_del["seller_del_self_excl_hits"]
                + r_app["route_app_self_excl_hits"]
                + r_del["route_del_self_excl_hits"]
            ),
        }
    )

    return {
        "seller_features": seller_feat_df,
        "route_features": route_feat_df,
        "provenance": provenance_df,
    }


def compute_single_order_historical_features(
    prediction_timestamp: str | pd.Timestamp,
    seller_id: str,
    route_pair: str,
    event_store: dict[str, pd.DataFrame],
    low_history_threshold: int = 5,
    order_id: str = "NEW_INFERENCE_ORDER",
) -> dict[str, Any]:
    """Reusable single-order Point-in-Time historical lookup for Streamlit TASK 11 inference."""
    ts = pd.Timestamp(prediction_timestamp)
    ts_us = _to_us_int64(pd.Series([ts]))
    oid_arr = np.array([order_id])
    s_arr = np.array([str(seller_id)])
    r_arr = np.array([str(route_pair)])

    s_app = _asof_prefix_lookup(s_arr, ts_us, oid_arr, event_store["seller_approval_events"], low_history_threshold, "seller", False)
    s_del = _asof_prefix_lookup(s_arr, ts_us, oid_arr, event_store["seller_delivery_events"], low_history_threshold, "seller", True)
    r_app = _asof_prefix_lookup(r_arr, ts_us, oid_arr, event_store["route_approval_events"], low_history_threshold, "route", False)
    r_del = _asof_prefix_lookup(r_arr, ts_us, oid_arr, event_store["route_delivery_events"], low_history_threshold, "route", True)

    def _scalar(arr: np.ndarray) -> float | int | None:
        v = arr[0]
        if isinstance(v, (np.floating, float)) and np.isnan(v):
            return None
        return float(v) if isinstance(v, (np.floating, float)) else int(v)

    return {
        "seller_hist_approved_order_count": _scalar(s_app["seller_hist_approved_order_count"]),
        "seller_hist_order_count_30d": _scalar(s_app["seller_hist_order_count_30d"]),
        "seller_hist_order_count_90d": _scalar(s_app["seller_hist_order_count_90d"]),
        "seller_hist_completed_delivery_count": _scalar(s_del["seller_hist_completed_delivery_count"]),
        "seller_hist_late_order_count": _scalar(s_del["seller_hist_late_order_count"]),
        "seller_hist_late_rate": _scalar(s_del["seller_hist_late_rate"]),
        "seller_hist_mean_delay_days": _scalar(s_del["seller_hist_mean_delay_days"]),
        "seller_hist_mean_delivery_hours": _scalar(s_del["seller_hist_mean_delivery_hours"]),
        "seller_has_history": _scalar(s_del["seller_has_history"]),
        "seller_cold_start_flag": _scalar(s_del["seller_cold_start_flag"]),
        "seller_low_history_sample_flag": _scalar(s_del["seller_low_history_sample_flag"]),
        "sellers_hist_mean_late_rate": _scalar(s_del["seller_hist_late_rate"]),
        "sellers_hist_max_late_rate": _scalar(s_del["seller_hist_late_rate"]),
        "sellers_hist_min_late_rate": _scalar(s_del["seller_hist_late_rate"]),
        "sellers_with_history_ratio": float(_scalar(s_del["seller_has_history"]) or 0),
        "sellers_cold_start_count": _scalar(s_del["seller_cold_start_flag"]),
        "route_hist_approved_order_count": _scalar(r_app["route_hist_approved_order_count"]),
        "route_hist_order_count_30d": _scalar(r_app["route_hist_order_count_30d"]),
        "route_hist_order_count_90d": _scalar(r_app["route_hist_order_count_90d"]),
        "route_hist_completed_delivery_count": _scalar(r_del["route_hist_completed_delivery_count"]),
        "route_hist_late_count": _scalar(r_del["route_hist_late_order_count"]),
        "route_hist_late_rate": _scalar(r_del["route_hist_late_rate"]),
        "route_hist_mean_delay_days": _scalar(r_del["route_hist_mean_delay_days"]),
        "route_hist_mean_delivery_hours": _scalar(r_del["route_hist_mean_delivery_hours"]),
        "route_has_history": _scalar(r_del["route_has_history"]),
        "route_cold_start_flag": _scalar(r_del["route_cold_start_flag"]),
        "route_low_history_sample_flag": _scalar(r_del["route_low_history_sample_flag"]),
    }
