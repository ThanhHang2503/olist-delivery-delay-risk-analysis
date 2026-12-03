"""Training-Serving Parity Validation on representative real Nominal Train orders (TASK 05.10 / W27)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.inference.feature_builder import build_inference_features_from_payload
from src.utils.paths import resolve_project_path


def _values_equal(a_val: Any, b_val: Any) -> bool:
    if pd.isna(a_val) and pd.isna(b_val):
        return True
    if pd.isna(a_val) != pd.isna(b_val):
        return False
    if isinstance(a_val, (float, np.floating)) or isinstance(b_val, (float, np.floating)):
        return abs(float(a_val) - float(b_val)) < 1e-11
    return str(a_val) == str(b_val)


def run_training_serving_parity_validation(
    clean_orders: pd.DataFrame,
    feat_b: pd.DataFrame,
    split_registry: pd.DataFrame,
    event_store: dict[str, pd.DataFrame],
) -> dict[str, pd.DataFrame]:
    """Select diverse representative Train orders ONLY, rebuild payloads from raw/interim, and verify 93/93 parity."""
    meta_dir = resolve_project_path("data/metadata")
    tbl_dir = resolve_project_path("artifacts/tables/experimental_setup")
    tbl_dir.mkdir(parents=True, exist_ok=True)

    train_ids = set(split_registry.loc[split_registry["nominal_split"] == "Train", "order_id"].astype(str))
    co_tr = clean_orders[clean_orders["order_id"].isin(train_ids)].copy()
    fb_tr = feat_b[feat_b["order_id"].isin(train_ids)].merge(
        co_tr[["order_id", "customer_has_valid_geo", "has_payment_record"]], on="order_id"
    )

    # Pick 12 strictly-Train representative orders covering all required edge scenarios (never touch Test!)
    picks: list[tuple[str, str]] = []
    used: set[str] = set()

    def _pick(case_name: str, mask: pd.Series) -> None:
        sub = fb_tr[mask & (~fb_tr["order_id"].isin(used))]
        if len(sub) > 0:
            oid = str(sub.iloc[0]["order_id"])
            used.add(oid)
            picks.append((case_name, oid))

    _pick("Single_Item_Single_Seller", (fb_tr["n_items"] == 1) & (fb_tr["is_multi_seller"] == 0) & (fb_tr["seller_hist_completed_delivery_count"] >= 5))
    _pick("Multi_Item_Single_Seller", (fb_tr["n_items"] > 1) & (fb_tr["is_multi_seller"] == 0))
    _pick("Multi_Seller_Order", fb_tr["is_multi_seller"] == 1)
    _pick("Seller_Cold_Start", fb_tr["seller_cold_start_flag"] == 1)
    _pick("Seller_Thin_History_1_to_4", (fb_tr["seller_hist_completed_delivery_count"] >= 1) & (fb_tr["seller_hist_completed_delivery_count"] <= 4))
    _pick("Seller_Sufficient_History_GE_5", fb_tr["seller_hist_completed_delivery_count"] >= 10)
    _pick("Route_Cold_Start", fb_tr["route_cold_start_flag"] == 1)
    _pick("Missing_Distance", fb_tr["missing_distance_flag"] == 1)
    _pick("Missing_Weight", fb_tr["missing_weight_flag"] == 1)
    _pick("Multi_Payment_Type_With_Voucher", (fb_tr["is_multi_payment_type"] == 1) & (fb_tr["has_voucher"] == 1))
    _pick("Unknown_Category", fb_tr["primary_category_english"] == "unknown")
    _pick("Missing_Optional_Payment_Record", fb_tr["has_payment_record"] == False)

    sel_oids = [oid for _, oid in picks]
    items_enr = pd.read_parquet(resolve_project_path("data/interim/order_items_enriched.parquet"))
    items_sub = items_enr[items_enr["order_id"].isin(sel_oids)].copy()
    pay_raw = pd.read_csv(resolve_project_path("data/raw_data/olist_order_payments_dataset.csv"))
    pay_sub = pay_raw[pay_raw["order_id"].isin(sel_oids)].copy()

    co_idx = co_tr.set_index("order_id")
    fb_idx = feat_b.set_index("order_id")
    feat_cols = [c for c in feat_b.columns if c != "order_id"]

    parity_rows = []
    col_fail_counts = {c: 0 for c in feat_cols}
    for case_name, oid in picks:
        co_r = co_idx.loc[oid]
        payload = {
            "order_info": {
                "order_id": oid,
                "order_purchase_timestamp": co_r["order_purchase_timestamp"],
                "order_approved_at": co_r["order_approved_at"],
                "order_estimated_delivery_date": co_r["order_estimated_delivery_date"],
                "customer_state_clean": co_r["customer_state_clean"],
                "customer_has_valid_geo": bool(co_r["customer_has_valid_geo"]),
                "customer_geo_high_dispersion": bool(co_r["customer_geo_high_dispersion"]),
            },
            "items": items_sub[items_sub["order_id"] == oid][
                [
                    "order_item_id", "product_id", "seller_id", "price", "freight_value",
                    "product_category_clean_en", "seller_state_clean", "product_weight_g",
                    "product_volume_cm3", "zero_weight", "seller_customer_distance_km",
                ]
            ].to_dict(orient="records"),
            "payments": pay_sub[pay_sub["order_id"] == oid][
                ["payment_sequential", "payment_type", "payment_value", "payment_installments"]
            ].to_dict(orient="records"),
        }
        inf_df = build_inference_features_from_payload(payload, event_store=event_store, feature_set="B")
        off_row = fb_idx.loc[oid]
        inf_row = inf_df.iloc[0]

        order_match = list(inf_df.columns) == list(feat_b.columns)
        mismatches = []
        for col in feat_cols:
            if not _values_equal(off_row[col], inf_row[col]):
                mismatches.append(f"{col}({off_row[col]}!={inf_row[col]})")
                col_fail_counts[col] += 1

        parity_rows.append(
            {
                "Case_Name": case_name,
                "order_id": oid,
                "Column_Ordering_Exact": order_match,
                "Features_Checked": len(feat_cols),
                "Features_Matched": len(feat_cols) - len(mismatches),
                "Mismatch_Count": len(mismatches),
                "Parity_Status": "PARITY_PASS" if (order_match and len(mismatches) == 0) else "PARITY_FAIL",
                "Mismatch_Details": "Exact 93/93 match" if not mismatches else "; ".join(mismatches[:5]),
            }
        )
    parity_df = pd.DataFrame(parity_rows)
    parity_df.to_csv(tbl_dir / "training_serving_parity_results.csv", index=False, encoding="utf-8")

    # Feature-level training-serving mapping registry (93 rows)
    lineage = pd.read_csv(meta_dir / "model_feature_lineage.csv").set_index("Feature_Name")
    map_rows = []
    for idx, col in enumerate(feat_cols, start=1):
        dtype_str = str(feat_b[col].dtype)
        is_hist = idx > 66
        map_rows.append(
            {
                "Feature_Order_Index": idx,
                "Feature_Name": col,
                "Feature_Set": str(lineage.loc[col, "Feature_Sets"]) if col in lineage.index else "Feature_Set_B",
                "Offline_Dtype": dtype_str,
                "Inference_Engine": "historical_lookup.lookup_order_historical_features" if is_hist else "feature_builder.build_inference_features_from_payload",
                "Required_Raw_Sources": "EventStore + (seller_id, route_pair, T1)" if is_hist else "Structured Payload (order_info + items + payments)",
                "Parity_Mismatches_Across_Test_Cases": col_fail_counts[col],
                "Parity_Status": "PARITY_PASS" if col_fail_counts[col] == 0 else "PARITY_FAIL",
            }
        )
    map_df = pd.DataFrame(map_rows)
    map_df.to_csv(meta_dir / "training_serving_feature_mapping.csv", index=False, encoding="utf-8")

    return {"parity_results": parity_df, "feature_mapping": map_df}
