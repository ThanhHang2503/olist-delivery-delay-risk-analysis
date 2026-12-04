"""What-If Local TreeSHAP Scenario Comparison & Contribution Delta Reconciliation (TASK 10.17)."""

from __future__ import annotations

import json
from typing import Any

import numpy as np
import pandas as pd

from src.explainability.explainability_config import load_task10_configs
from src.explainability.feature_mapping import build_feature_mapping_registries
from src.explainability.shap_aggregation import aggregate_shap_matrices
from src.explainability.shap_engine import LockedMainModelShapEngine
from src.inference.feature_builder import build_inference_features_from_payload
from src.utils.paths import resolve_project_path


def run_whatif_local_explainability() -> dict[str, pd.DataFrame]:
    """Compare TreeSHAP attributions between original T1 structured inputs and perturbed What-If scenarios."""
    cfgs = load_task10_configs()
    thr = float(cfgs["explainability"]["main_model"]["locked_threshold"])
    wi_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["whatif_dir"])
    wi_dir.mkdir(parents=True, exist_ok=True)

    wi_preds = pd.read_parquet(resolve_project_path("artifacts/whatif/whatif_scenario_predictions.parquet"))
    co = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet")).set_index("order_id")
    items_enr = pd.read_parquet(resolve_project_path("data/interim/order_items_enriched.parquet"))
    pay_raw = pd.read_csv(resolve_project_path("data/raw_data/olist_order_payments_dataset.csv"))

    maps = build_feature_mapping_registries()
    tmap_df, vi_df = maps["transformed"], maps["vietnamese"].set_index("Raw_Feature_Name")
    engine = LockedMainModelShapEngine()
    raw_cols = engine.raw_cols

    flips = wi_preds[wi_preds["Alert_Flip"] == True].copy()
    wanted_scenarios = [
        "FREIGHT_MINUS_20",
        "PRICE_MINUS_20",
        "LEAD_TIME_MINUS_5D",
        "LEAD_TIME_PLUS_5D",
        "COMBINED_HIGHER_FREIGHT_SHORTER_LEAD",
        "FREIGHT_PLUS_20",
    ]
    chosen_rows = []
    seen_pairs: set[tuple[str, str]] = set()
    for sc in wanted_scenarios:
        sub_f = flips[flips["Scenario_ID"] == sc]
        pick = sub_f.iloc[0] if len(sub_f) > 0 else wi_preds[wi_preds["Scenario_ID"] == sc].sort_values("Delta_Score", key=lambda s: s.abs(), ascending=False).iloc[0]
        key = (str(pick["Case_ID"]), str(pick["Scenario_ID"]))
        if key not in seen_pairs:
            seen_pairs.add(key)
            chosen_rows.append(pick)
    sel_df = pd.DataFrame(chosen_rows).reset_index(drop=True)

    scenario_params = {
        "FREIGHT_MINUS_20": {"freight_mult": 0.80},
        "FREIGHT_PLUS_20": {"freight_mult": 1.20},
        "PRICE_MINUS_20": {"price_mult": 0.80},
        "PRICE_PLUS_20": {"price_mult": 1.20},
        "LEAD_TIME_MINUS_5D": {"lead_delta_days": -5},
        "LEAD_TIME_PLUS_5D": {"lead_delta_days": 5},
        "COMBINED_HIGHER_FREIGHT_SHORTER_LEAD": {"freight_mult": 1.20, "lead_delta_days": -5},
    }

    orig_frames, scen_frames = [], []
    for _, r in sel_df.iterrows():
        oid = str(r["Base_Order_ID"])
        sc_id = str(r["Scenario_ID"])
        co_r = co.loc[oid]
        base_payload = {
            "order_info": {
                "order_id": oid,
                "order_purchase_timestamp": str(co_r["order_purchase_timestamp"]),
                "order_approved_at": str(co_r["order_approved_at"]),
                "order_estimated_delivery_date": str(co_r["order_estimated_delivery_date"]),
                "customer_state_clean": str(co_r["customer_state_clean"]),
                "customer_has_valid_geo": bool(co_r["customer_has_valid_geo"]),
                "customer_geo_high_dispersion": bool(co_r["customer_geo_high_dispersion"]),
            },
            "items": items_enr[items_enr["order_id"] == oid][
                ["order_item_id", "product_id", "seller_id", "price", "freight_value", "product_category_clean_en", "seller_state_clean", "product_weight_g", "product_volume_cm3", "zero_weight", "seller_customer_distance_km"]
            ].to_dict(orient="records"),
            "payments": pay_raw[pay_raw["order_id"] == oid][["payment_sequential", "payment_type", "payment_value", "payment_installments"]].to_dict(orient="records"),
        }
        mod = json.loads(json.dumps(base_payload))
        params = scenario_params[sc_id]
        if "freight_mult" in params:
            for it in mod["items"]:
                it["freight_value"] = float(it["freight_value"]) * params["freight_mult"]
        if "price_mult" in params:
            for it in mod["items"]:
                it["price"] = float(it["price"]) * params["price_mult"]
        if "lead_delta_days" in params:
            new_est = pd.Timestamp(mod["order_info"]["order_estimated_delivery_date"]) + pd.Timedelta(days=int(params["lead_delta_days"]))
            t1_ts = pd.Timestamp(mod["order_info"]["order_approved_at"])
            if new_est < t1_ts + pd.Timedelta(hours=1):
                new_est = t1_ts + pd.Timedelta(hours=1)
            mod["order_info"]["order_estimated_delivery_date"] = str(new_est)
        if ("freight_mult" in params or "price_mult" in params) and len(mod["payments"]) > 0:
            new_tot = sum(float(it["price"]) + float(it["freight_value"]) for it in mod["items"])
            mod["payments"][0]["payment_value"] = new_tot
            for p in mod["payments"][1:]:
                p["payment_value"] = 0.0

        orig_frames.append(build_inference_features_from_payload(base_payload, event_store=None, feature_set="A").iloc[0])
        scen_frames.append(build_inference_features_from_payload(mod, event_store=None, feature_set="A").iloc[0])

    X_orig_df = pd.DataFrame(orig_frames).reset_index(drop=True)
    X_scen_df = pd.DataFrame(scen_frames).reset_index(drop=True)

    Xd_o, _ = engine.transform_raw(X_orig_df)
    Xd_s, _ = engine.transform_raw(X_scen_df)
    p_o = engine.clf.predict_proba(Xd_o)[:, engine.pos_idx].astype("float64")
    p_s = engine.clf.predict_proba(Xd_s)[:, engine.pos_idx].astype("float64")
    sv_o = engine.explain_dense_rows(Xd_o, check_additivity=True)
    sv_s = engine.explain_dense_rows(Xd_s, check_additivity=True)
    agg_o = aggregate_shap_matrices(sv_o, tmap_df, raw_cols)
    agg_s = aggregate_shap_matrices(sv_s, tmap_df, raw_cols)

    reg_rows, cmp_rows, chg_rows, add_rows = [], [], [], []
    for i, r in sel_df.iterrows():
        cid = str(r["Case_ID"])
        sc_id = str(r["Scenario_ID"])
        oid = str(r["Base_Order_ID"])
        delta_score = float(p_s[i] - p_o[i])
        delta_shap_sum = float(np.sum(agg_s["shap_66"][i] - agg_o["shap_66"][i]))
        err_rec = abs(delta_score - delta_shap_sum)

        reg_rows.append(
            {
                "Case_ID": cid,
                "Base_Order_ID": oid,
                "Scenario_ID": sc_id,
                "Original_Score": float(p_o[i]),
                "Scenario_Score": float(p_s[i]),
                "Original_Alert": int(p_o[i] >= thr),
                "Scenario_Alert": int(p_s[i] >= thr),
                "Alert_Flipped": int(p_o[i] >= thr) != int(p_s[i] >= thr),
                "TASK09_Scenario_Score_Diff": abs(float(p_s[i]) - float(r["Scenario_Score"])),
                "Epistemic_Status": "POST_HOC_EXPLORATORY (NOT causal counterfactual outcome)",
            }
        )
        cmp_rows.append(
            {
                "Case_ID": cid,
                "Scenario_ID": sc_id,
                "Base_Value": engine.base_value,
                "Original_Score": float(p_o[i]),
                "Scenario_Score": float(p_s[i]),
                "Delta_Score": delta_score,
                "Sum_Delta_SHAP_66": delta_shap_sum,
                "Reconciliation_Error": err_rec,
                "Alert_Flipped": int(p_o[i] >= thr) != int(p_s[i] >= thr),
            }
        )
        add_rows.append(
            {
                "Case_ID": cid,
                "Scenario_ID": sc_id,
                "Orig_Additivity_Error": float(abs(engine.base_value + sv_o[i].sum() - p_o[i])),
                "Scenario_Additivity_Error": float(abs(engine.base_value + sv_s[i].sum() - p_s[i])),
                "Delta_Reconciliation_Error": err_rec,
                "Status": "PASS" if err_rec < 1e-6 else "FAIL",
            }
        )
        diffs = agg_s["shap_66"][i] - agg_o["shap_66"][i]
        for j, cname in enumerate(raw_cols):
            if abs(float(diffs[j])) > 1e-7 or str(X_orig_df.iloc[i][cname]) != str(X_scen_df.iloc[i][cname]):
                chg_rows.append(
                    {
                        "Case_ID": cid,
                        "Scenario_ID": sc_id,
                        "Raw_Feature_Name": cname,
                        "Vietnamese_Label": str(vi_df.loc[cname, "Vietnamese_Label"]),
                        "Original_Value": str(X_orig_df.iloc[i][cname]),
                        "Scenario_Value": str(X_scen_df.iloc[i][cname]),
                        "Original_SHAP": float(agg_o["shap_66"][i, j]),
                        "Scenario_SHAP": float(agg_s["shap_66"][i, j]),
                        "Delta_SHAP": float(diffs[j]),
                    }
                )

    reg_df = pd.DataFrame(reg_rows)
    cmp_df = pd.DataFrame(cmp_rows)
    chg_df = pd.DataFrame(chg_rows).sort_values(["Case_ID", "Scenario_ID", "Delta_SHAP"], key=lambda s: s.abs() if s.name == "Delta_SHAP" else s, ascending=[True, True, False])
    add_df = pd.DataFrame(add_rows)

    reg_df.to_csv(wi_dir / "whatif_explanation_case_registry.csv", index=False, encoding="utf-8")
    cmp_df.to_csv(wi_dir / "original_scenario_shap_comparison.csv", index=False, encoding="utf-8")
    chg_df.to_csv(wi_dir / "whatif_contribution_changes.csv", index=False, encoding="utf-8")
    add_df.to_csv(wi_dir / "whatif_additivity_verification.csv", index=False, encoding="utf-8")
    return {"registry": reg_df, "comparison": cmp_df, "changes": chg_df, "additivity": add_df}
