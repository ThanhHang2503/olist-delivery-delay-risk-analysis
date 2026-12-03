"""Valid T1 What-If Scenario Sensitivity via Structured Payload Builder (TASK 09.17)."""

from __future__ import annotations

import json
from typing import Any

import numpy as np
import pandas as pd

from src.evaluation.frozen_prediction_loader import load_verified_error_population
from src.inference.feature_builder import build_inference_features_from_payload
from src.inference.input_validation import validate_structured_order_payload
from src.inference.prediction_service import PredictionService
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def run_whatif_analysis() -> dict[str, pd.DataFrame]:
    """Run controlled structured-payload perturbations at T1 on deterministic Test cases (non-causal)."""
    wi_cfg = load_yaml_config("configs/whatif_config.yaml")["whatif"]
    err_df = load_verified_error_population()
    co = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet")).set_index("order_id")
    items_enr = pd.read_parquet(resolve_project_path("data/interim/order_items_enriched.parquet"))
    pay_raw = pd.read_csv(resolve_project_path("data/raw_data/olist_order_payments_dataset.csv"))
    svc = PredictionService()
    thr = svc.default_threshold

    # Compute Effective Train [P01, P99] support bounds for OOD detection
    fa = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet"))
    split_reg = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    tr_ids = set(split_reg.loc[split_reg["Eligible_For_Train_Fit"] == True, "order_id"].astype(str))
    fa_tr = fa[fa["order_id"].isin(tr_ids)]
    bounds = {
        "total_freight": (float(fa_tr["total_freight"].quantile(0.01)), float(fa_tr["total_freight"].quantile(0.99))),
        "total_price": (float(fa_tr["total_price"].quantile(0.01)), float(fa_tr["total_price"].quantile(0.99))),
        "remaining_promised_delivery_time_at_t1_days": (float(fa_tr["remaining_promised_delivery_time_at_t1_days"].quantile(0.01)), float(fa_tr["remaining_promised_delivery_time_at_t1_days"].quantile(0.99))),
    }

    # Deterministically select 8 representative Test orders covering TP, FP, FN, TN, near-threshold, multi-seller
    picks: list[tuple[str, str]] = []
    used: set[str] = set()

    def _pick(case_id: str, reason: str, mask: pd.Series) -> None:
        sub = err_df[mask & (~err_df["order_id"].isin(used))].sort_values("order_id")
        if len(sub) > 0:
            oid = str(sub.iloc[0]["order_id"])
            used.add(oid)
            picks.append((case_id, f"{oid}::{reason}"))

    _pick("CASE_01_TP_HIGH", "True Positive High Risk", (err_df["Error_Type_OptF1"] == "TP") & (err_df["Y_Score_Main"] >= 0.25))
    _pick("CASE_02_TP_NEAR_THR", "True Positive Near Threshold", (err_df["Error_Type_OptF1"] == "TP") & ((err_df["Y_Score_Main"] - thr).abs() <= 0.02))
    _pick("CASE_03_FP_HIGH", "False Positive High Score", (err_df["Error_Type_OptF1"] == "FP") & (err_df["Y_Score_Main"] >= 0.22))
    _pick("CASE_04_FP_NEAR_THR", "False Positive Near Threshold", (err_df["Error_Type_OptF1"] == "FP") & ((err_df["Y_Score_Main"] - thr).abs() <= 0.02))
    _pick("CASE_05_FN_LOW_SCORE", "False Negative Low Score (Post-Outcome Late)", (err_df["Error_Type_OptF1"] == "FN") & (err_df["Y_Score_Main"] <= 0.10))
    _pick("CASE_06_FN_NEAR_THR", "False Negative Near Threshold", (err_df["Error_Type_OptF1"] == "FN") & ((err_df["Y_Score_Main"] - thr).abs() <= 0.02))
    _pick("CASE_07_TN_SAFE", "True Negative Low Score Single Seller", (err_df["Error_Type_OptF1"] == "TN") & (err_df["Y_Score_Main"] <= 0.08) & (err_df["is_multi_seller"] == 0))
    _pick("CASE_08_MULTI_SELLER", "Multi-Seller Order in Test", err_df["is_multi_seller"] == 1)

    case_rows = []
    scen_reg_rows = []
    val_rows = []
    pred_rows = []

    err_idx = err_df.set_index("order_id")
    for case_id, meta_str in picks:
        oid, reason = meta_str.split("::", 1)
        co_r = co.loc[oid]
        er_r = err_idx.loc[oid]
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
                [
                    "order_item_id", "product_id", "seller_id", "price", "freight_value",
                    "product_category_clean_en", "seller_state_clean", "product_weight_g",
                    "product_volume_cm3", "zero_weight", "seller_customer_distance_km",
                ]
            ].to_dict(orient="records"),
            "payments": pay_raw[pay_raw["order_id"] == oid][
                ["payment_sequential", "payment_type", "payment_value", "payment_installments"]
            ].to_dict(orient="records"),
        }
        base_res = svc.predict_from_structured_payload(base_payload)
        case_rows.append(
            {
                "Case_ID": case_id,
                "Base_Order_ID": oid,
                "Selection_Reason": reason,
                "Error_Type_OptF1": str(er_r["Error_Type_OptF1"]),
                "Original_Score": base_res["risk_probability"],
                "Original_Pred": base_res["risk_prediction"],
                "Base_Price": float(sum(it["price"] for it in base_payload["items"])),
                "Base_Freight": float(sum(it["freight_value"] for it in base_payload["items"])),
                "Base_N_Items": len(base_payload["items"]),
                "Epistemic_Status": "POST_HOC_EXPLORATORY",
            }
        )

        # Define structured scenarios (single-variable & combined + 1 intentional invalid guard test on CASE_01)
        scenarios_spec: list[tuple[str, str, str, dict[str, Any]]] = [
            ("FREIGHT_MINUS_20", "One-at-a-time", "Freight -20% (recomputes total_freight, freight_ratio, value/payment sync)", {"freight_mult": 0.80}),
            ("FREIGHT_PLUS_20", "One-at-a-time", "Freight +20% (recomputes total_freight, freight_ratio, value/payment sync)", {"freight_mult": 1.20}),
            ("PRICE_MINUS_20", "One-at-a-time", "Item Price -20% (recomputes total_price, value_per_item, payment sync)", {"price_mult": 0.80}),
            ("PRICE_PLUS_20", "One-at-a-time", "Item Price +20% (recomputes total_price, value_per_item, payment sync)", {"price_mult": 1.20}),
            ("LEAD_TIME_MINUS_5D", "One-at-a-time", "Promised Lead Time -5 days (clamped >= T1)", {"lead_delta_days": -5}),
            ("LEAD_TIME_PLUS_5D", "One-at-a-time", "Promised Lead Time +5 days", {"lead_delta_days": 5}),
            ("INSTALLMENTS_SET_10", "One-at-a-time", "Max payment installments = 10", {"installments": 10}),
            ("COMBINED_HIGHER_FREIGHT_SHORTER_LEAD", "Multi-variable", "Freight +20% AND Lead Time -5 days", {"freight_mult": 1.20, "lead_delta_days": -5}),
        ]
        if case_id == "CASE_01_TP_HIGH":
            scenarios_spec.append(("INVALID_NEGATIVE_FREIGHT_GUARD", "Invalid_Guard", "Intentional invalid negative freight test", {"freight_mult": -0.50}))

        for sc_id, sc_kind, sc_desc, params in scenarios_spec:
            mod = json.loads(json.dumps(base_payload))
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
            if "installments" in params and len(mod["payments"]) > 0:
                for p in mod["payments"]:
                    p["payment_installments"] = int(params["installments"])

            # Keep payment total synchronized with item totals when price/freight change
            if ("freight_mult" in params or "price_mult" in params) and len(mod["payments"]) > 0:
                new_tot = sum(float(it["price"]) + float(it["freight_value"]) for it in mod["items"])
                mod["payments"][0]["payment_value"] = new_tot
                for p in mod["payments"][1:]:
                    p["payment_value"] = 0.0

            if case_id == picks[0][0]:
                scen_reg_rows.append(
                    {"Scenario_ID": sc_id, "Scenario_Kind": sc_kind, "Description": sc_desc, "Epistemic_Status": "POST_HOC_EXPLORATORY"}
                )

            try:
                validate_structured_order_payload(mod)
                feat_df = build_inference_features_from_payload(mod, event_store=None, feature_set="A")
                res = svc.predict_from_feature_frame(feat_df)
                sc_prob = float(res["risk_probability"].iloc[0])
                sc_pred = int(res["risk_prediction"].iloc[0])

                # Check P01..P99 OOD bounds
                ood_flags = []
                for chk_col in ["total_freight", "total_price", "remaining_promised_delivery_time_at_t1_days"]:
                    v = float(feat_df[chk_col].iloc[0])
                    lo, hi = bounds[chk_col]
                    if v < lo or v > hi:
                        ood_flags.append(f"{chk_col}_OOD")

                val_rows.append(
                    {"Case_ID": case_id, "Scenario_ID": sc_id, "Validation_Status": "VALID", "Out_Of_Distribution_Flag": "|".join(ood_flags) if ood_flags else "IN_SUPPORT", "Error_Message": ""}
                )
                pred_rows.append(
                    {
                        "Case_ID": case_id,
                        "Base_Order_ID": oid,
                        "Scenario_ID": sc_id,
                        "Scenario_Kind": sc_kind,
                        "Original_Score": base_res["risk_probability"],
                        "Scenario_Score": sc_prob,
                        "Delta_Score": sc_prob - base_res["risk_probability"],
                        "Original_Prediction": base_res["risk_prediction"],
                        "Scenario_Prediction": sc_pred,
                        "Alert_Flip": sc_pred != base_res["risk_prediction"],
                        "Validity_Status": "VALID",
                        "Out_Of_Distribution_Flag": "|".join(ood_flags) if ood_flags else "IN_SUPPORT",
                        "Model_SHA256": svc.lock_metadata["main_model_joblib_sha256"],
                        "Locked_Threshold": thr,
                        "Interpretation_Limitation": "Hypothetical T1 score sensitivity ONLY; NOT causal or counterfactual ground truth",
                    }
                )
            except ValueError as exc:
                val_rows.append(
                    {"Case_ID": case_id, "Scenario_ID": sc_id, "Validation_Status": "REJECTED_INVALID_INPUT", "Out_Of_Distribution_Flag": "NA", "Error_Message": str(exc)}
                )

    out_dir = resolve_project_path("artifacts/whatif")
    out_dir.mkdir(parents=True, exist_ok=True)
    case_df = pd.DataFrame(case_rows)
    scen_reg_df = pd.DataFrame(scen_reg_rows)
    val_df = pd.DataFrame(val_rows)
    pred_df = pd.DataFrame(pred_rows)

    summary_df = (
        pred_df.groupby(["Scenario_ID", "Scenario_Kind"], as_index=False)
        .agg(
            Cases_Evaluated=("Case_ID", "count"),
            Mean_Delta_Score=("Delta_Score", "mean"),
            Min_Delta_Score=("Delta_Score", "min"),
            Max_Delta_Score=("Delta_Score", "max"),
            Alert_Flips=("Alert_Flip", "sum"),
        )
    )
    flip_df = pred_df[pred_df["Alert_Flip"] == True].copy()

    case_df.to_csv(out_dir / "whatif_case_registry.csv", index=False, encoding="utf-8")
    scen_reg_df.to_csv(out_dir / "whatif_scenario_registry.csv", index=False, encoding="utf-8")
    val_df.to_csv(out_dir / "whatif_input_validation.csv", index=False, encoding="utf-8")
    pred_df.to_parquet(out_dir / "whatif_scenario_predictions.parquet", index=False)
    summary_df.to_csv(out_dir / "whatif_score_change_summary.csv", index=False, encoding="utf-8")
    flip_df.to_csv(out_dir / "whatif_alert_flip_summary.csv", index=False, encoding="utf-8")
    return {"cases": case_df, "summary": summary_df, "flips": flip_df, "validation": val_df}
