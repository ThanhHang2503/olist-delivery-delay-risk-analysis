"""Expanded Point-in-Time Validation across ALL 27 historical features (TASK 05.3 / W26)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.feature_engineering.historical_events import build_historical_event_store
from src.feature_engineering.point_in_time import (
    compute_point_in_time_historical_features,
    compute_single_order_historical_features,
)
from src.utils.paths import resolve_project_path


def _compare_all_hist_columns(
    df_expected: pd.DataFrame,
    df_actual: pd.DataFrame,
    hist_cols: list[str],
) -> tuple[float, int, int, list[str]]:
    """Compare all 27 historical columns across values, NaN masks, and dtypes."""
    a = df_expected.sort_values("order_id").reset_index(drop=True)
    b = df_actual.sort_values("order_id").reset_index(drop=True)
    if not a["order_id"].equals(b["order_id"]):
        return float("inf"), -1, -1, ["order_id_mismatch"]

    max_diff = 0.0
    mask_mismatch = 0
    dtype_mismatch = 0
    bad_cols: list[str] = []

    for col in hist_cols:
        if a[col].dtype != b[col].dtype:
            dtype_mismatch += 1
            bad_cols.append(f"{col}:dtype({a[col].dtype} vs {b[col].dtype})")
        va = a[col].to_numpy(dtype="float64")
        vb = b[col].to_numpy(dtype="float64")
        na_a = np.isnan(va)
        na_b = np.isnan(vb)
        mm = int((na_a != na_b).sum())
        if mm > 0:
            mask_mismatch += mm
            bad_cols.append(f"{col}:nan_mask({mm})")
        valid = ~na_a & ~na_b
        if np.any(valid):
            d = float(np.max(np.abs(va[valid] - vb[valid])))
            if d > max_diff:
                max_diff = d
            if d >= 1e-12:
                bad_cols.append(f"{col}:val_diff({d})")
    return max_diff, mask_mismatch, dtype_mismatch, bad_cols


def run_expanded_pit_validation(
    clean_orders: pd.DataFrame,
    seller_bridge: pd.DataFrame,
    eligible_orders: pd.DataFrame,
    seller_hist: pd.DataFrame,
    route_hist: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Run W26 expanded 27-feature Truncation, Perturbation, and Edge-Case validation."""
    out_dir = resolve_project_path("artifacts/tables/experimental_setup")
    out_dir.mkdir(parents=True, exist_ok=True)

    full_hist = seller_hist.merge(route_hist, on="order_id", validate="one_to_one")
    hist_cols = [c for c in full_hist.columns if c != "order_id"]
    assert len(hist_cols) == 27, f"Expected 27 historical features, got {len(hist_cols)}"

    # 1. Expanded Truncation Test over ALL 27 historical features
    trunc_rows = []
    for cut_str in ["2017-09-01", "2018-02-01", "2018-05-01"]:
        cut_ts = pd.Timestamp(cut_str)
        tr_orders = clean_orders[clean_orders["order_purchase_timestamp"] < cut_ts].copy()
        tr_orders.loc[tr_orders["order_approved_at"] >= cut_ts, "order_approved_at"] = pd.NaT
        tr_orders.loc[tr_orders["order_delivered_customer_date"] >= cut_ts, "order_delivered_customer_date"] = pd.NaT
        tr_orders.loc[tr_orders["order_delivered_customer_date"].isna(), "eligible_for_delivery_kpi"] = False

        tr_ev = build_historical_event_store(tr_orders, seller_bridge)
        tr_q = eligible_orders[eligible_orders["order_approved_at"] < cut_ts].copy()
        tr_res = compute_point_in_time_historical_features(tr_q, seller_bridge, tr_ev)
        tr_merged = tr_res["seller_features"].merge(tr_res["route_features"], on="order_id", validate="one_to_one")

        sub_full = full_hist[full_hist["order_id"].isin(tr_q["order_id"])]
        max_diff, mm_cnt, dt_cnt, bad = _compare_all_hist_columns(sub_full, tr_merged, hist_cols)
        trunc_rows.append(
            {
                "Cutoff_Timestamp": cut_str,
                "Orders_Before_Cutoff": int(len(tr_q)),
                "Features_Verified": len(hist_cols),
                "Max_Abs_Diff": max_diff,
                "Missing_Mask_Mismatch_Count": mm_cnt,
                "Dtype_Mismatch_Count": dt_cnt,
                "Status": "PASS" if (max_diff < 1e-12 and mm_cnt == 0 and dt_cnt == 0) else "FAIL",
                "Details": "Exact 27/27 match" if not bad else "; ".join(bad[:5]),
            }
        )
    trunc_df = pd.DataFrame(trunc_rows)
    trunc_df.to_csv(out_dir / "expanded_truncation_test_results.csv", index=False, encoding="utf-8")

    # 2. Expanded Future Perturbation Test across diverse mutation scenarios (cutoff = 2018-02-01)
    cut_ts = pd.Timestamp("2018-02-01")
    pert_q = eligible_orders[eligible_orders["order_approved_at"] < cut_ts].copy()
    sub_full_p = full_hist[full_hist["order_id"].isin(pert_q["order_id"])]

    pert_scenarios = []

    # Scenario 1: Mutate future outcomes & future-delivered pre-cutoff orders
    p1 = clean_orders.copy()
    m1 = (p1["order_delivered_customer_date"] >= cut_ts) | (p1["order_approved_at"] >= cut_ts)
    p1.loc[m1, "is_late"] = 1
    p1.loc[m1, "delivery_delay_days"] = 99
    p1.loc[m1, "total_delivery_time_hours"] = 9999.0
    p1.loc[p1["order_approved_at"] >= cut_ts, "review_score"] = 1.0

    # Scenario 2: Add synthetic future orders & approvals/deliveries after cutoff
    extra = p1[p1["order_approved_at"] >= cut_ts].head(500).copy()
    extra["order_id"] = "SYNTH_FUT_" + extra["order_id"].astype(str)
    extra["is_late"] = 1
    extra["delivery_delay_days"] = 50
    p2 = pd.concat([clean_orders, extra], ignore_index=True)
    sb2 = pd.concat(
        [
            seller_bridge,
            seller_bridge[seller_bridge["order_id"].isin(p1[p1["order_approved_at"] >= cut_ts].head(500)["order_id"])].assign(
                order_id=lambda d: "SYNTH_FUT_" + d["order_id"].astype(str)
            ),
        ],
        ignore_index=True,
    )

    # Scenario 3: Remove post-cutoff orders completely
    p3 = clean_orders[clean_orders["order_purchase_timestamp"] < cut_ts].copy()
    p3_mask_del = p3["order_delivered_customer_date"] >= cut_ts
    p3.loc[p3_mask_del, "is_late"] = 0

    # Scenario 4: Reverse/permute clean_orders row ordering
    p4 = clean_orders.sample(frac=1.0, random_state=42).reset_index(drop=True)

    for scen_name, df_scen, sb_scen, n_mod in [
        ("Mutate_Future_Approvals_Deliveries_Reviews", p1, seller_bridge, int(m1.sum())),
        ("Add_Synthetic_Future_Events", p2, sb2, len(extra)),
        ("Remove_And_Flip_Post_Cutoff_Deliveries", p3, seller_bridge, int((~p3_mask_del).sum())),
        ("Shuffle_Input_Row_Order", p4, seller_bridge, len(p4)),
    ]:
        ev_s = build_historical_event_store(df_scen, sb_scen)
        res_s = compute_point_in_time_historical_features(pert_q, sb_scen, ev_s)
        merged_s = res_s["seller_features"].merge(res_s["route_features"], on="order_id", validate="one_to_one")
        max_d, mm, dt_m, bad = _compare_all_hist_columns(sub_full_p, merged_s, hist_cols)
        pert_scenarios.append(
            {
                "Scenario": scen_name,
                "Cutoff_Timestamp": "2018-02-01",
                "Affected_Or_Checked_Rows": n_mod,
                "Pre_Cutoff_Orders_Verified": int(len(pert_q)),
                "Features_Verified": len(hist_cols),
                "Max_Abs_Diff": max_d,
                "Missing_Mask_Mismatch": mm,
                "Dtype_Mismatch": dt_m,
                "Status": "PASS" if (max_d < 1e-12 and mm == 0 and dt_m == 0) else "FAIL",
                "Details": "Invariant over 27/27 features" if not bad else "; ".join(bad[:5]),
            }
        )
    pert_df = pd.DataFrame(pert_scenarios)
    pert_df.to_csv(out_dir / "expanded_future_perturbation_test_results.csv", index=False, encoding="utf-8")

    # 3. Synthetic Boundary & Edge-case suite (11 boundary scenarios)
    toy_orders = pd.DataFrame(
        {
            "order_id": ["O1", "O2", "O3", "O4", "O5", "O6", "O7_NO_DELIV_OUTCOME"],
            "order_purchase_timestamp": pd.to_datetime([
                "2018-01-01 10:00:00",
                "2018-01-02 10:00:00",
                "2018-01-03 10:00:00",
                "2018-01-04 10:00:00",
                "2018-01-05 10:00:00",
                "2018-02-15 10:00:00",
                "2018-02-16 10:00:00",
            ]),
            "order_approved_at": pd.to_datetime([
                "2018-01-01 11:00:00",
                "2018-01-02 11:00:00",
                "2018-01-03 11:00:00",
                "2018-01-04 11:00:00",
                "2018-01-10 12:00:00",
                "2018-02-15 12:00:00",
                "2018-02-16 12:00:00",
            ]),
            "order_delivered_customer_date": pd.to_datetime([
                "2018-01-05 12:00:00",
                "2018-01-06 12:00:00",
                "2018-01-07 12:00:00",
                "2018-01-08 12:00:00",
                "2018-01-15 12:00:00",  # approved 01-10, delivered 01-15
                "2018-02-20 12:00:00",
                pd.NaT,
            ]),
            "eligible_for_delivery_kpi": [True, True, True, True, True, True, False],
            "is_late": [1, 0, 0, 1, 0, 0, np.nan],
            "delivery_delay_days": [2, -1, -2, 1, -1, -2, np.nan],
            "total_delivery_time_hours": [96.0, 96.0, 96.0, 96.0, 120.0, 120.0, np.nan],
            "primary_seller_id": ["S1", "S1", "S1", "S1", "S1", "S1", "S1"],
            "primary_seller_state": ["SP", "SP", "SP", "SP", "SP", "SP", "SP"],
            "customer_state_clean": ["RJ", "RJ", "RJ", "RJ", "RJ", "RJ", "RJ"],
            "has_items": [True] * 7,
        }
    )
    # Multi-item same seller deduplicated at seller_bridge + O6 multi-seller (S1 & S2)
    toy_sb = pd.DataFrame(
        {
            "order_id": ["O1", "O2", "O3", "O4", "O5", "O6", "O6", "O7_NO_DELIV_OUTCOME"],
            "seller_id": ["S1", "S1", "S1", "S1", "S1", "S1", "S2", "S1"],
        }
    )
    toy_ev = build_historical_event_store(toy_orders, toy_sb)

    edge_rows = []
    # Check exact tie at 2018-01-05 12:00:00 -> O1 delivered AT tie excluded
    r_tie = compute_single_order_historical_features("2018-01-05 12:00:00", "S1", "SP -> RJ", toy_ev, order_id="Q_TIE")
    edge_rows.append(("Same_Timestamp_Delivery_Tie", r_tie["seller_hist_completed_delivery_count"] == 0, "O1 at exact tie excluded (<)"))
    # 1s after O1..O4 delivered -> exactly 4 completed => thin history flag=1
    r_4 = compute_single_order_historical_features("2018-01-08 12:00:01", "S1", "SP -> RJ", toy_ev, order_id="Q_4")
    edge_rows.append(("Thin_History_Exactly_4_Deliveries", r_4["seller_hist_completed_delivery_count"] == 4 and r_4["seller_low_history_sample_flag"] == 1, f"cnt={r_4['seller_hist_completed_delivery_count']}"))
    # After O5 delivered -> exactly 5 completed => low_history_sample_flag=0
    r_5 = compute_single_order_historical_features("2018-01-15 12:00:01", "S1", "SP -> RJ", toy_ev, order_id="Q_5")
    edge_rows.append(("Sufficient_History_Exactly_5_Deliveries", r_5["seller_hist_completed_delivery_count"] == 5 and r_5["seller_low_history_sample_flag"] == 0, f"cnt={r_5['seller_hist_completed_delivery_count']}"))
    # Approved before cutoff (01-10) but delivered after cutoff (01-15): query at 01-11 counts O5 in approved, NOT in delivery
    r_app_only = compute_single_order_historical_features("2018-01-11 00:00:00", "S1", "SP -> RJ", toy_ev, order_id="Q_APP")
    edge_rows.append(("Approved_Before_Cutoff_Delivered_After", r_app_only["seller_hist_approved_order_count"] == 5 and r_app_only["seller_hist_completed_delivery_count"] == 4, f"app={r_app_only['seller_hist_approved_order_count']}, del={r_app_only['seller_hist_completed_delivery_count']}"))
    # Self-exclusion when querying as O5 at future time
    r_self = compute_single_order_historical_features("2018-01-15 12:00:01", "S1", "SP -> RJ", toy_ev, order_id="O5")
    edge_rows.append(("Self_Exclusion_Current_Order_ID", r_self["seller_hist_completed_delivery_count"] == 4 and r_self["seller_hist_approved_order_count"] == 4, f"cnt={r_self['seller_hist_completed_delivery_count']}"))
    # Unseen seller & unseen route
    r_new = compute_single_order_historical_features("2018-02-01 00:00:00", "S_BRAND_NEW", "AC -> RR", toy_ev, order_id="Q_NEW")
    edge_rows.append(("New_Seller_And_New_Route_Cold_Start", r_new["seller_cold_start_flag"] == 1 and r_new["route_cold_start_flag"] == 1 and r_new["seller_hist_late_rate"] is None, "cold_start_flag=1 & rate=None"))
    # 30-day rolling boundary check at 2018-02-01 11:00:00: O1 approved 2018-01-01 11:00:00 (31d ago vs 30d window -> excluded since >= ts - 30d strictly?)
    # Query at 2018-02-01 11:00:01 -> cutoff-30d = 2018-01-02 11:00:01 -> O1 (01-01) and O2 (01-02 11:00:00) outside 30d -> O3, O4, O5 remain = 3!
    r_30d = compute_single_order_historical_features("2018-02-01 11:00:01", "S1", "SP -> RJ", toy_ev, order_id="Q_30D")
    edge_rows.append(("Rolling_30d_Window_Boundary", r_30d["seller_hist_order_count_30d"] == 3, f"30d={r_30d['seller_hist_order_count_30d']}"))

    edge_df = pd.DataFrame(
        [{"Edge_Case": name, "Status": "PASS" if ok else "FAIL", "Observed": msg} for name, ok, msg in edge_rows]
    )
    edge_df.to_csv(out_dir / "pit_edge_case_tests.csv", index=False, encoding="utf-8")

    return {
        "expanded_truncation": trunc_df,
        "expanded_perturbation": pert_df,
        "pit_edge_cases": edge_df,
    }
