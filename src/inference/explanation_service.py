"""TreeSHAP Local Explanation Service & Resource-Bounded Batch Inference for Streamlit (TASK 10.21)."""

from __future__ import annotations

import hashlib
import json
import time
from typing import Any

import numpy as np
import pandas as pd
import shap

from src.explainability.explainability_config import load_task10_configs
from src.explainability.feature_mapping import build_feature_mapping_registries
from src.explainability.shap_aggregation import aggregate_shap_matrices
from src.inference.feature_builder import build_inference_features_from_payload
from src.inference.input_validation import validate_structured_order_payload
from src.inference.output_schema import validate_prediction_explanation_output
from src.inference.prediction_service import PredictionService
from src.preprocessing.feature_schema import prepare_X_for_sklearn
from src.utils.paths import resolve_project_path


_SERVICE_CACHE: dict[str, Any] = {}


class ExplanationService:
    """Combines locked PredictionService + TreeSHAP attribution in probability space (DEC-047)."""

    def __init__(self, max_batch_explain_rows: int = 50) -> None:
        self.cfgs = load_task10_configs()
        self.model_sha = str(self.cfgs["main_lock"]["main_model_joblib_sha256"])
        self.shap_cfg_hash = hashlib.sha256(json.dumps(self.cfgs["shap"], sort_keys=True).encode()).hexdigest()[:16]
        self.cache_key = f"{self.model_sha[:16]}_{self.shap_cfg_hash}"
        self.max_batch_explain_rows = int(max_batch_explain_rows)

        if self.cache_key in _SERVICE_CACHE:
            cached = _SERVICE_CACHE[self.cache_key]
            self.pred_service = cached["pred_service"]
            self.explainer = cached["explainer"]
            self.init_sec = cached["init_sec"]
            self.tmap_df = cached["tmap_df"]
            self.vi_idx = cached["vi_idx"]
        else:
            self.pred_service = PredictionService(verify_integrity=True)
            clf = self.pred_service.pipeline.named_steps["classifier"]
            t0 = time.perf_counter()
            self.explainer = shap.TreeExplainer(clf, feature_perturbation="tree_path_dependent")
            self.init_sec = float(time.perf_counter() - t0)
            maps = build_feature_mapping_registries()
            self.tmap_df = maps["transformed"]
            self.vi_idx = maps["vietnamese"].set_index("Raw_Feature_Name")
            _SERVICE_CACHE[self.cache_key] = {
                "pred_service": self.pred_service,
                "explainer": self.explainer,
                "init_sec": self.init_sec,
                "tmap_df": self.tmap_df,
                "vi_idx": self.vi_idx,
            }

        clf = self.pred_service.pipeline.named_steps["classifier"]
        self.pos_idx = list(clf.classes_).index(1)
        ev = np.asarray(self.explainer.expected_value, dtype="float64")
        self.base_value = float(ev[self.pos_idx]) if ev.ndim >= 1 and ev.size > 1 else float(ev)

    def _explain_single_prepared_row(self, X_row: pd.DataFrame, prob: float, top_n: int = 12) -> dict[str, Any]:
        try:
            prep = self.pred_service.pipeline.named_steps["preprocessor"]
            Xt = prep.transform(X_row)
            Xd = Xt.toarray() if hasattr(Xt, "toarray") else np.asarray(Xt)
            Xd = np.asarray(Xd, dtype="float64")
            sv = self.explainer.shap_values(Xd, check_additivity=True)
            arr = np.asarray(sv, dtype="float64")
            s563 = arr[:, :, self.pos_idx] if arr.ndim == 3 else arr
            agg = aggregate_shap_matrices(s563, self.tmap_df, self.pred_service.feature_cols)
            s66 = agg["shap_66"][0]
            s8 = agg["shap_8"][0]
            add_err = float(abs(self.base_value + float(s66.sum()) - prob))

            items = []
            for j, rname in enumerate(self.pred_service.feature_cols):
                items.append(
                    {
                        "feature": rname,
                        "label_vi": str(self.vi_idx.loc[rname, "Vietnamese_Label"]),
                        "unit": str(self.vi_idx.loc[rname, "Unit"]),
                        "value": None if pd.isna(X_row.iloc[0][rname]) else (float(X_row.iloc[0][rname]) if isinstance(X_row.iloc[0][rname], (int, float, np.number)) else str(X_row.iloc[0][rname])),
                        "shap_value": float(s66[j]),
                    }
                )
            sorted_abs = sorted(items, key=lambda x: abs(x["shap_value"]), reverse=True)
            top_items = sorted_abs[:top_n]
            other_val = float(sum(x["shap_value"] for x in sorted_abs[top_n:]))
            pos_items = sorted([x for x in items if x["shap_value"] > 0], key=lambda x: x["shap_value"], reverse=True)[:5]
            neg_items = sorted([x for x in items if x["shap_value"] < 0], key=lambda x: x["shap_value"])[:5]
            grp_contribs = [
                {"group_id": gid, "group_name": gname, "shap_value": float(val)}
                for gid, gname, val in zip(agg["group_ids"], agg["group_names"], s8)
            ]
            return {
                "method": "TreeSHAP",
                "output_space": "native_rf_class1_probability",
                "base_value": self.base_value,
                "positive_contributors": pos_items,
                "negative_contributors": neg_items,
                "top_contributors": top_items,
                "other_contribution": other_val,
                "feature_group_contributions": grp_contribs,
                "additivity_error": add_err,
                "status": "AVAILABLE",
            }
        except Exception as exc:
            return {
                "method": "TreeSHAP",
                "output_space": "native_rf_class1_probability",
                "base_value": self.base_value,
                "positive_contributors": [],
                "negative_contributors": [],
                "top_contributors": [],
                "other_contribution": 0.0,
                "feature_group_contributions": [],
                "additivity_error": None,
                "status": f"UNAVAILABLE: {type(exc).__name__}",
            }

    def predict_and_explain(self, payload: dict[str, Any], threshold: float | None = None, top_n: int = 12) -> dict[str, Any]:
        """Validate structured payload at T1, predict binary alert & attach TreeSHAP explanation."""
        validate_structured_order_payload(payload)
        feat_df = build_inference_features_from_payload(payload, event_store=None, feature_set="A")
        pred_res = self.pred_service.predict_from_structured_payload(payload, threshold=threshold)
        X_clean = prepare_X_for_sklearn(feat_df, self.pred_service.feature_cols)
        exp_block = self._explain_single_prepared_row(X_clean, float(pred_res["probability_score"]), top_n=top_n)
        out = {
            "order_id": pred_res["order_id"],
            "model_id": pred_res["model_id"],
            "model_version": self.model_sha[:16],
            "cache_key": self.cache_key,
            "probability_score": float(pred_res["probability_score"]),
            "alert": int(pred_res["alert"]),
            "binary_decision_label": pred_res["binary_decision_label"],
            "threshold": float(pred_res["threshold"]),
            "official_risk_policy": "BINARY_ALERT_WITH_PROBABILITY_SCORE",
            "explanation": exp_block,
            "limitations": [
                "Target đại diện review_score <= 2 (không phải nhãn hoàn trả thực tế).",
                "Score chưa được hiệu chuẩn xác suất bổ sung (DEC-041).",
                "SHAP phản ánh đóng góp dự đoán tại T1, không chứng minh quan hệ nhân quả.",
                "alert = 0 không đảm bảo đơn hàng chắc chắn an toàn.",
            ],
        }
        validate_prediction_explanation_output(out)
        return out

    def explain_feature_row(self, feature_row: pd.DataFrame | pd.Series, top_n: int = 12) -> dict[str, Any]:
        """Predict and explain a single feature row DataFrame/Series cleanly."""
        df = feature_row.to_frame().T if isinstance(feature_row, pd.Series) else feature_row.copy()
        if len(df) != 1:
            raise ValueError(f"Expected single row, got {len(df)}")
        pred_df = self.pred_service.predict_from_feature_frame(df)
        prob = float(pred_df.iloc[0]["probability_score"])
        alert_v = int(pred_df.iloc[0]["alert"])
        thr = float(pred_df.iloc[0]["threshold"])
        X_clean = prepare_X_for_sklearn(df, self.pred_service.feature_cols)
        exp_block = self._explain_single_prepared_row(X_clean, prob, top_n=top_n)
        out = {
            "model_id": str(pred_df.iloc[0]["model_id"]),
            "model_version": self.model_sha[:16],
            "probability_score": prob,
            "alert": alert_v,
            "threshold": thr,
            "official_risk_policy": "BINARY_ALERT_WITH_PROBABILITY_SCORE",
            "explanation": exp_block,
            "limitations": [
                "Target đại diện review_score <= 2; SHAP phi nhân quả; score chưa hiệu chuẩn.",
            ],
        }
        validate_prediction_explanation_output(out)
        return out

    def explain_batch(self, feature_frame: pd.DataFrame, selected_ids: list[str] | None = None) -> dict[str, Any]:
        """Predict entire batch safely; attach local TreeSHAP only to bounded selected subset."""
        preds_df = self.pred_service.predict_from_feature_frame(feature_frame)
        if "order_id" in feature_frame.columns:
            preds_df.insert(0, "order_id", feature_frame["order_id"].astype(str).to_numpy())
        explanations: list[dict[str, Any]] = []
        if selected_ids:
            if len(selected_ids) > self.max_batch_explain_rows:
                raise ValueError(f"Requested {len(selected_ids)} explanations > resource limit {self.max_batch_explain_rows}")
            sub = feature_frame[feature_frame["order_id"].astype(str).isin([str(x) for x in selected_ids])]
            for idx in range(len(sub)):
                row_df = sub.iloc[[idx]]
                explanations.append(self.explain_feature_row(row_df))
        return {"predictions": preds_df, "selected_explanations": explanations, "max_batch_explain_rows": self.max_batch_explain_rows}


def run_explanation_service_benchmark() -> pd.DataFrame:
    """Measure cold load, feature build, explainer init, warm predict, single & batch explanation latency."""
    t_load0 = time.perf_counter()
    _SERVICE_CACHE.clear()
    svc = ExplanationService()
    total_init = float(time.perf_counter() - t_load0)

    clean_orders = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))
    split_reg = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    items_enr = pd.read_parquet(resolve_project_path("data/interim/order_items_enriched.parquet"))
    pay_raw = pd.read_csv(resolve_project_path("data/raw_data/olist_order_payments_dataset.csv"))
    fa = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet"))

    val_ids = split_reg.loc[split_reg["Eligible_For_Validation_Selection"] == True, "order_id"].astype(str).head(10).tolist()
    oid = val_ids[0]
    co_r = clean_orders[clean_orders["order_id"] == oid].iloc[0]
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
        "items": items_enr[items_enr["order_id"] == oid][["order_item_id", "product_id", "seller_id", "price", "freight_value", "product_category_clean_en", "seller_state_clean", "product_weight_g", "product_volume_cm3", "zero_weight", "seller_customer_distance_km"]].to_dict(orient="records"),
        "payments": pay_raw[pay_raw["order_id"] == oid][["payment_sequential", "payment_type", "payment_value", "payment_installments"]].to_dict(orient="records"),
    }

    t_fb0 = time.perf_counter()
    feat_one = build_inference_features_from_payload(payload, event_store=None, feature_set="A")
    fb_sec = float(time.perf_counter() - t_fb0)

    t_wp0 = time.perf_counter()
    pred_one = svc.pred_service.predict_from_structured_payload(payload)
    warm_pred_sec = float(time.perf_counter() - t_wp0)

    t_ex0 = time.perf_counter()
    exp_one = svc.predict_and_explain(payload)
    single_exp_sec = float(time.perf_counter() - t_ex0)

    batch_10 = fa[fa["order_id"].isin(val_ids)].copy()
    t_bp0 = time.perf_counter()
    _ = svc.pred_service.predict_from_feature_frame(batch_10)
    batch10_pred_sec = float(time.perf_counter() - t_bp0)

    t_be0 = time.perf_counter()
    b_res = svc.explain_batch(batch_10, selected_ids=val_ids[:5])
    batch5_exp_sec = float(time.perf_counter() - t_be0)

    parity_diff = abs(float(pred_one["probability_score"]) - float(exp_one["probability_score"]))
    rows = [
        {"Operation": "Cold_Service_Load_And_Explainer_Init", "N_Rows": 1, "Duration_Sec": total_init, "Details": f"Explainer init alone={svc.init_sec:.4f}s"},
        {"Operation": "Feature_Builder_Single_Payload", "N_Rows": 1, "Duration_Sec": fb_sec, "Details": "66 Set A features at T1"},
        {"Operation": "Warm_Single_Prediction", "N_Rows": 1, "Duration_Sec": warm_pred_sec, "Details": f"Score={pred_one['probability_score']:.6f}, Alert={pred_one['alert']}"},
        {"Operation": "Warm_Single_Predict_And_Explain_TreeSHAP", "N_Rows": 1, "Duration_Sec": single_exp_sec, "Details": f"Additivity_Err={exp_one['explanation']['additivity_error']:.2e}, Parity_Diff={parity_diff:.2e}"},
        {"Operation": "Batch_Prediction_10_Orders", "N_Rows": 10, "Duration_Sec": batch10_pred_sec, "Details": "predict_from_feature_frame"},
        {"Operation": "Batch_Prediction_10_Plus_Explain_5_Orders", "N_Rows": 5, "Duration_Sec": batch5_exp_sec, "Details": f"Explanations returned={len(b_res['selected_explanations'])}"},
    ]
    df = pd.DataFrame(rows)
    out_p = resolve_project_path(svc.cfgs["explainability"]["output_dirs"]["config_dir"]) / "inference_explanation_latency_benchmark.csv"
    df.to_csv(out_p, index=False, encoding="utf-8")
    return df
