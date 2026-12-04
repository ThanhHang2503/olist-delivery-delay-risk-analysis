"""Main Model Prediction Service & Inference Parity/Contract Verification (TASK 08.15)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.evaluation.metric_definitions import extract_positive_proba
from src.inference.feature_builder import build_inference_features_from_payload
from src.inference.input_validation import validate_structured_order_payload
from src.inference.model_loader import load_main_model_package
from src.preprocessing.feature_schema import prepare_X_for_sklearn
from src.utils.paths import resolve_project_path


class PredictionService:
    """Stateless inference wrapper around locked models/main_model package (66 Set A features, DEC-047 binary policy)."""

    def __init__(self, package_dir: str = "models/main_model", verify_integrity: bool = True) -> None:
        pkg = load_main_model_package(package_dir=package_dir, verify_integrity=verify_integrity)
        self.pipeline = pkg["pipeline"]
        self.threshold_config = pkg["threshold_config"]
        self.feature_schema = pkg["feature_schema"]
        self.lock_metadata = pkg["lock_metadata"]
        self.feature_cols: list[str] = list(self.feature_schema["input_features"])
        self.default_threshold: float = float(self.threshold_config["deployed_threshold"])
        self.reference_threshold: float = float(self.threshold_config["reference_threshold"])

    def predict_from_feature_frame(self, X_df: pd.DataFrame, threshold: float | None = None) -> pd.DataFrame:
        """Predict negative-review risk scores and locked binary alerts from a feature DataFrame (DEC-047)."""
        missing_cols = [c for c in self.feature_cols if c not in X_df.columns]
        if missing_cols:
            raise ValueError(f"Missing required model feature columns ({len(missing_cols)}): {missing_cols[:8]}")
        thr = float(self.default_threshold if threshold is None else threshold)
        X_clean = prepare_X_for_sklearn(X_df, self.feature_cols)
        probs = extract_positive_proba(self.pipeline, X_clean, positive_label=1)
        preds = (probs >= thr).astype("int64")
        return pd.DataFrame(
            {
                "probability_score": probs.astype("float64"),
                "alert": preds,
                "risk_probability": probs.astype("float64"),
                "risk_prediction": preds,
                "threshold": thr,
                "threshold_used": thr,
                "model_id": self.lock_metadata["model_id"],
                "official_risk_policy": "BINARY_ALERT_WITH_PROBABILITY_SCORE",
            }
        )

    def predict_from_structured_payload(self, payload: dict[str, Any], threshold: float | None = None) -> dict[str, Any]:
        """Validate T1 structured Order+Items+Payments payload, build 66 Set A features, and score."""
        validate_structured_order_payload(payload)
        feat_df = build_inference_features_from_payload(payload, event_store=None, feature_set="A")
        pred_df = self.predict_from_feature_frame(feat_df, threshold=threshold)
        row = pred_df.iloc[0]
        alert_val = int(row["alert"])
        return {
            "order_id": payload.get("order_info", {}).get("order_id", "NEW_ORDER"),
            "model_id": str(row["model_id"]),
            "feature_set": "A",
            "n_input_features": len(self.feature_cols),
            "probability_score": float(row["probability_score"]),
            "alert": alert_val,
            "risk_probability": float(row["risk_probability"]),
            "risk_prediction": alert_val,
            "binary_decision_label": "Có cảnh báo nguy cơ review thấp" if alert_val == 1 else "Không có cảnh báo nguy cơ review thấp",
            "threshold": float(row["threshold"]),
            "threshold_used": float(row["threshold_used"]),
            "reference_threshold": self.reference_threshold,
            "official_risk_policy": "BINARY_ALERT_WITH_PROBABILITY_SCORE",
            "safety_disclaimer": "Không có cảnh báo không đồng nghĩa đơn hàng chắc chắn an toàn; vẫn cần theo dõi vận hành hậu kiểm.",
            "target_interpretation": "Tín hiệu trải nghiệm tiêu cực (review_score <= 2, proxy đại diện rủi ro trải nghiệm khách hàng; không phải xác suất hoàn trả thực tế đã hiệu chuẩn)",
        }


def run_inference_package_verification() -> dict[str, Any]:
    """Verify PredictionService end-to-end across Train/Val/Test payloads + schema validation guards."""
    svc = PredictionService()
    clean_orders = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))
    feat_a = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet"))
    split_reg = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    items_enr = pd.read_parquet(resolve_project_path("data/interim/order_items_enriched.parquet"))
    pay_raw = pd.read_csv(resolve_project_path("data/raw_data/olist_order_payments_dataset.csv"))

    # Sample 4 Train + 4 Validation + 4 Test orders cleanly without refitting or altering thresholds
    sample_rows = []
    for sp in ["Train", "Validation", "Test"]:
        ids = split_reg.loc[split_reg["nominal_split"] == sp, "order_id"].astype(str).head(4).tolist()
        for oid in ids:
            sample_rows.append((sp, oid))

    sel_ids = [oid for _, oid in sample_rows]
    co_idx = clean_orders[clean_orders["order_id"].isin(sel_ids)].set_index("order_id")
    fa_idx = feat_a[feat_a["order_id"].isin(sel_ids)].set_index("order_id")
    items_sub = items_enr[items_enr["order_id"].isin(sel_ids)]
    pay_sub = pay_raw[pay_raw["order_id"].isin(sel_ids)]

    ver_rows = []
    for sp, oid in sample_rows:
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
        res_payload = svc.predict_from_structured_payload(payload)
        row_df = fa_idx.loc[[oid], svc.feature_cols]
        res_batch = svc.predict_from_feature_frame(row_df).iloc[0]
        score_diff = abs(float(res_payload["risk_probability"]) - float(res_batch["risk_probability"]))
        label_match = int(res_payload["risk_prediction"]) == int(res_batch["risk_prediction"])
        if score_diff >= 1e-12 or not label_match:
            raise RuntimeError(f"Inference payload-vs-batch mismatch on {oid}: diff={score_diff}")
        ver_rows.append(
            {
                "Nominal_Split": sp,
                "order_id": oid,
                "Payload_Prob": res_payload["risk_probability"],
                "Batch_Prob": float(res_batch["risk_probability"]),
                "Abs_Score_Diff": score_diff,
                "Pred_Match": label_match,
                "Binary_Decision_Label": res_payload["binary_decision_label"],
                "Status": "PASS",
            }
        )

    # Edge-case contract rejection tests
    bad_cases = {
        "forbidden_is_late": {
            "order_info": {
                "order_purchase_timestamp": "2018-07-01 10:00:00",
                "order_approved_at": "2018-07-01 10:15:00",
                "order_estimated_delivery_date": "2018-07-10 00:00:00",
                "customer_state_clean": "SP",
                "is_late": 1,
            },
            "items": [{"order_item_id": 1, "product_id": "p", "seller_id": "s", "price": 50.0, "freight_value": 10.0}],
            "payments": [],
        },
        "zero_items": {
            "order_info": {
                "order_purchase_timestamp": "2018-07-01 10:00:00",
                "order_approved_at": "2018-07-01 10:15:00",
                "order_estimated_delivery_date": "2018-07-10 00:00:00",
                "customer_state_clean": "SP",
            },
            "items": [],
            "payments": [],
        },
        "t1_before_t0": {
            "order_info": {
                "order_purchase_timestamp": "2018-07-02 10:00:00",
                "order_approved_at": "2018-07-01 10:15:00",
                "order_estimated_delivery_date": "2018-07-10 00:00:00",
                "customer_state_clean": "SP",
            },
            "items": [{"order_item_id": 1, "product_id": "p", "seller_id": "s", "price": 50.0, "freight_value": 10.0}],
            "payments": [],
        },
    }
    for case_name, bad_payload in bad_cases.items():
        rejected = False
        try:
            svc.predict_from_structured_payload(bad_payload)
        except ValueError:
            rejected = True
        if not rejected:
            raise RuntimeError(f"Bad payload was NOT rejected: {case_name}")
        ver_rows.append(
            {
                "Nominal_Split": "CONTRACT_GUARD",
                "order_id": case_name,
                "Payload_Prob": np.nan,
                "Batch_Prob": np.nan,
                "Abs_Score_Diff": 0.0,
                "Pred_Match": True,
                "Binary_Decision_Label": "REJECTED_AS_EXPECTED",
                "Status": "PASS",
            }
        )

    out_df = pd.DataFrame(ver_rows)
    out_p = resolve_project_path("artifacts/metrics/final_evaluation/main_model_inference_verification.csv")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(out_p, index=False, encoding="utf-8")
    return {
        "n_parity_samples": len(sample_rows),
        "max_score_diff": float(out_df["Abs_Score_Diff"].max()),
        "bad_payloads_rejected": len(bad_cases),
        "status": "PASS",
    }
