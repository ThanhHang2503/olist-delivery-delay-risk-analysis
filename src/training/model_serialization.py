"""Complete Pipeline Serialization, Reload Parity & Inference Smoke Test (TASK 07.24)."""

from __future__ import annotations

import hashlib
import json
import platform
from datetime import datetime
from pathlib import Path
from typing import Any

import joblib
import lightgbm
import numpy as np
import pandas as pd
import sklearn
import yaml

from src.evaluation.metric_definitions import extract_positive_proba
from src.feature_engineering.base_features import BASE_FEATURE_LIST
from src.feature_engineering.historical_events import build_historical_event_store
from src.inference.feature_builder import build_inference_features_from_payload
from src.inference.input_validation import validate_structured_order_payload
from src.preprocessing.feature_schema import prepare_X_for_sklearn
from src.utils.paths import resolve_project_path


def _sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def serialize_and_verify_pipeline(
    *,
    pipeline: Any,
    model_family: str,
    feature_set: str,
    training_stage: str,
    hyperparameters: dict[str, Any],
    weighting_mode: str,
    train_id_hash: str,
    train_cutoff: str,
    input_features: list[str],
    X_val_raw: pd.DataFrame,
    expected_val_scores: np.ndarray,
    opt_threshold: float,
    fit_time_sec: float,
    val_summary_ref: dict[str, Any],
    val_summary_opt: dict[str, Any],
    complexity_meta: dict[str, Any],
) -> dict[str, Any]:
    """Serialize full fitted Pipeline (preprocessor + classifier) and verify immediate reload parity."""
    stage_dir_name = "before_tuning" if training_stage == "BEFORE_TUNING" else "after_tuning"
    out_dir = resolve_project_path(f"models/trained/{model_family}/feature_set_{feature_set.lower()}/{stage_dir_name}")
    out_dir.mkdir(parents=True, exist_ok=True)

    pipe_path = out_dir / "pipeline.joblib"
    joblib.dump(pipeline, pipe_path)
    size_bytes = int(pipe_path.stat().st_size)
    pipe_sha = _sha256(pipe_path)

    # Reload verification on Effective Validation
    reloaded = joblib.load(pipe_path)
    reloaded_scores = extract_positive_proba(reloaded, X_val_raw, positive_label=1)
    max_abs_diff = float(np.max(np.abs(reloaded_scores - expected_val_scores)))
    pred_ref_match = bool(np.array_equal((reloaded_scores >= 0.50).astype(int), (expected_val_scores >= 0.50).astype(int)))
    pred_opt_match = bool(np.array_equal((reloaded_scores >= opt_threshold).astype(int), (expected_val_scores >= opt_threshold).astype(int)))
    clf_classes = reloaded.named_steps["classifier"].classes_.tolist()

    # Transformed feature names + preprocessor hash
    prep = reloaded.named_steps["preprocessor"]
    try:
        tf_names = prep.get_feature_names_out().tolist()
    except Exception:
        tf_names = [f"f_{i}" for i in range(int(prep.transform(X_val_raw.head(2)).shape[1]))]

    tf_df = pd.DataFrame({"Transformed_Index": range(len(tf_names)), "Transformed_Feature_Name": tf_names})
    tf_df.to_csv(out_dir / "transformed_feature_names.csv", index=False, encoding="utf-8")

    schema_obj = {
        "feature_set": feature_set,
        "n_input_features": len(input_features),
        "input_features": input_features,
        "n_transformed_features": len(tf_names),
    }
    schema_txt = json.dumps(schema_obj, indent=2)
    (out_dir / "feature_schema.json").write_text(schema_txt, encoding="utf-8")
    schema_sha = hashlib.sha256(schema_txt.encode("utf-8")).hexdigest()[:16]

    prep_bytes = joblib.dumps(prep) if hasattr(joblib, "dumps") else str(prep).encode("utf-8")
    prep_hash = hashlib.sha256(prep_bytes if isinstance(prep_bytes, bytes) else prep_bytes.encode()).hexdigest()[:16]

    model_id = f"{model_family}_{feature_set.lower()}_{stage_dir_name}"
    meta_obj = {
        "Model_ID": model_id,
        "Model_Family": model_family,
        "Feature_Set": feature_set,
        "Training_Stage": training_stage,
        "Hyperparameters": hyperparameters,
        "Weighting_Mode": weighting_mode,
        "Dataset_Version": "Olist_v2_FE_v1",
        "Split_Version": "SPLIT_T1_V1",
        "CV_Version": "EXPANDING_5FOLD_V1",
        "Training_Population": "Effective Train (62,654 orders)",
        "Training_ID_Hash": train_id_hash,
        "Training_Cutoff": train_cutoff,
        "Feature_Schema_Hash": schema_sha,
        "Preprocessor_Hash": prep_hash,
        "Model_Classes": clf_classes,
        "Random_Seed": 42,
        "Library_Versions": {
            "python": platform.python_version(),
            "scikit_learn": sklearn.__version__,
            "lightgbm": lightgbm.__version__,
        },
        "Fit_Runtime_Sec": float(fit_time_sec),
        "Model_Size_Bytes": size_bytes,
        "Complexity": complexity_meta,
        "Candidate_Thresholds": {
            "reference": 0.50,
            "optimized_f1_positive": float(opt_threshold),
            "status": "CANDIDATE_THRESHOLD_ONLY",
        },
        "Validation_Metrics_Reference": {
            "average_precision": float(val_summary_ref["average_precision"]),
            "roc_auc": float(val_summary_ref["roc_auc"]),
            "brier_score": float(val_summary_ref["brier_score"]),
            "log_loss": float(val_summary_ref["log_loss"]),
            "f1_positive_ref050": float(val_summary_ref["f1_positive"]),
            "f1_positive_opt": float(val_summary_opt["f1_positive"]),
        },
        "Model_Artifact_SHA256": pipe_sha,
        "Created_At": datetime.now().isoformat(timespec="seconds"),
    }
    (out_dir / "model_metadata.json").write_text(json.dumps(meta_obj, indent=2, default=str), encoding="utf-8")

    with open(out_dir / "model_config.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(
            {
                "model_id": model_id,
                "model_family": model_family,
                "feature_set": feature_set,
                "training_stage": training_stage,
                "hyperparameters": hyperparameters,
                "weighting_mode": weighting_mode,
                "reference_threshold": 0.50,
                "optimized_threshold": float(opt_threshold),
            },
            f,
            allow_unicode=True,
            sort_keys=False,
        )

    card = f"""# Model Card — {model_id}

- **Model Family:** `{model_family}` (`{training_stage}`, Feature Set `{feature_set}`)
- **Training Scope:** Effective Train (`62,654` orders, cutoff `{train_cutoff}`, Option A)
- **Weighting Mode:** `{weighting_mode}`
- **Validation Metrics (`11,560` orders):**
  - `Average Precision`: `{val_summary_ref['average_precision']:.6f}`
  - `ROC-AUC`: `{val_summary_ref['roc_auc']:.6f}`
  - `Brier Score`: `{val_summary_ref['brier_score']:.6f}`
  - `Threshold 0.50`: `F1+ = {val_summary_ref['f1_positive']:.6f}`, `Recall+ = {val_summary_ref['recall_positive']:.6f}`
  - `Threshold Opt ({opt_threshold:.6f}, CANDIDATE_THRESHOLD_ONLY)`: `F1+ = {val_summary_opt['f1_positive']:.6f}`, `Recall+ = {val_summary_opt['recall_positive']:.6f}`
- **Status:** `ELIGIBLE_FOR_TASK_08` (NOT main model selection)
"""
    (out_dir / "model_card.md").write_text(card, encoding="utf-8")

    man_rows = []
    for p in sorted(out_dir.glob("*")):
        if p.is_file() and p.name != "model_manifest.csv":
            man_rows.append(
                {
                    "File_Name": p.name,
                    "Relative_Path": p.relative_to(resolve_project_path(".")).as_posix(),
                    "Size_Bytes": int(p.stat().st_size),
                    "SHA256": _sha256(p),
                }
            )
    pd.DataFrame(man_rows).to_csv(out_dir / "model_manifest.csv", index=False, encoding="utf-8")

    return {
        "model_id": model_id,
        "pipeline_rel_path": pipe_path.relative_to(resolve_project_path(".")).as_posix(),
        "size_bytes": size_bytes,
        "sha256": pipe_sha,
        "schema_sha": schema_sha,
        "prep_hash": prep_hash,
        "n_transformed_features": len(tf_names),
        "reload_max_abs_diff": max_abs_diff,
        "reload_exact_zero_diff": max_abs_diff == 0.0,
        "pred_ref_match": pred_ref_match,
        "pred_opt_match": pred_opt_match,
        "positive_class_last_verified": clf_classes == [0, 1],
        "reload_status": "PASS" if (max_abs_diff < 1e-12 and pred_ref_match and pred_opt_match) else "FAIL",
    }


def run_inference_smoke_test(after_tuning_models: list[dict[str, Any]]) -> pd.DataFrame:
    """Smoke-test all 8 after-tuning pipelines through real payload -> feature builder -> reloaded model."""
    sr = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    tr_ids = set(sr.loc[sr["nominal_split"] == "Train", "order_id"].astype(str))
    clean_orders = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))
    clean_orders = clean_orders[clean_orders["order_id"].astype(str).isin(tr_ids)].copy()
    seller_bridge = pd.read_parquet(resolve_project_path("data/interim/order_seller_bridge.parquet"))
    seller_bridge = seller_bridge[seller_bridge["order_id"].astype(str).isin(tr_ids)].copy()
    items = pd.read_parquet(resolve_project_path("data/interim/order_items_enriched.parquet"))
    event_store = build_historical_event_store(clean_orders, seller_bridge)

    sample_payloads = [
        (
            "Single_Item_Established",
            {
                "order_info": {
                    "order_id": "SMOKE_TEST_ORDER_01",
                    "order_purchase_timestamp": "2018-03-15 10:00:00",
                    "order_approved_at": "2018-03-15 10:30:00",
                    "order_estimated_delivery_date": "2018-03-30 00:00:00",
                    "customer_state_clean": "SP",
                    "customer_has_valid_geo": True,
                    "customer_geo_high_dispersion": False,
                },
                "items": [
                    {
                        "order_item_id": 1,
                        "product_id": "SMOKE_P1",
                        "seller_id": str(items["seller_id"].iloc[0]),
                        "price": 149.9,
                        "freight_value": 19.2,
                        "product_category_clean_en": "bed_bath_table",
                        "seller_state_clean": "SP",
                        "product_weight_g": 950.0,
                        "product_volume_cm3": 4500.0,
                        "seller_customer_distance_km": 65.0,
                    }
                ],
                "payments": [{"payment_sequential": 1, "payment_type": "credit_card", "payment_installments": 3, "payment_value": 169.1}],
            },
        ),
        (
            "Cold_Start_Multi_Item",
            {
                "order_info": {
                    "order_id": "SMOKE_TEST_ORDER_02",
                    "order_purchase_timestamp": "2018-03-18 14:15:00",
                    "order_approved_at": "2018-03-18 14:45:00",
                    "order_estimated_delivery_date": "2018-04-08 00:00:00",
                    "customer_state_clean": "BA",
                    "customer_has_valid_geo": True,
                    "customer_geo_high_dispersion": True,
                },
                "items": [
                    {
                        "order_item_id": 1,
                        "product_id": "SMOKE_P2",
                        "seller_id": "UNSEEN_COLD_SELLER_999",
                        "price": 80.0,
                        "freight_value": 34.0,
                        "product_category_clean_en": "UNKNOWN_NEW_CAT",
                        "seller_state_clean": "SC",
                        "product_weight_g": np.nan,
                        "product_volume_cm3": np.nan,
                        "seller_customer_distance_km": 1850.0,
                    },
                    {
                        "order_item_id": 2,
                        "product_id": "SMOKE_P3",
                        "seller_id": "UNSEEN_COLD_SELLER_999",
                        "price": 60.0,
                        "freight_value": 24.0,
                        "product_category_clean_en": "UNKNOWN_NEW_CAT",
                        "seller_state_clean": "SC",
                        "product_weight_g": 500.0,
                        "product_volume_cm3": 2000.0,
                        "seller_customer_distance_km": 1850.0,
                    },
                ],
                "payments": [{"payment_sequential": 1, "payment_type": "boleto", "payment_installments": 1, "payment_value": 198.0}],
            },
        ),
    ]

    # Build Feature Set A & B rows once
    built_rows: dict[tuple[str, str], pd.DataFrame] = {}
    for pname, pl in sample_payloads:
        validate_structured_order_payload(pl)
        fa = build_inference_features_from_payload(pl, feature_set="A")
        fb = build_inference_features_from_payload(pl, event_store=event_store, feature_set="B")
        built_rows[("A", pname)] = prepare_X_for_sklearn(fa, BASE_FEATURE_LIST)
        b_cols = [c for c in fb.columns if c != "order_id"]
        built_rows[("B", pname)] = prepare_X_for_sklearn(fb, b_cols)

    smoke_rows = []
    for rec in after_tuning_models:
        fs = rec["feature_set"]
        pipe = joblib.load(resolve_project_path(rec["pipeline_rel_path"]))
        schema = json.loads(resolve_project_path(rec["pipeline_rel_path"]).with_name("feature_schema.json").read_text(encoding="utf-8"))
        req_cols = schema["input_features"]
        for pname, _ in sample_payloads:
            X_in = built_rows[(fs, pname)][req_cols]
            prob = float(extract_positive_proba(pipe, X_in, positive_label=1)[0])
            valid = bool(np.isfinite(prob) and 0.0 <= prob <= 1.0)
            smoke_rows.append(
                {
                    "Model_ID": rec["model_id"],
                    "Feature_Set": fs,
                    "Payload_Case": pname,
                    "Predicted_Score": prob,
                    "In_Valid_Prob_Range": valid,
                    "Status": "PASS" if valid else "FAIL",
                    "Scope_Note": "Inference smoke test PASS (W35 full historical parity & UI remain TASK 09-12)",
                }
            )
    out_df = pd.DataFrame(smoke_rows)
    out_p = resolve_project_path("artifacts/metrics/trained/inference_smoke_test_results.csv")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(out_p, index=False, encoding="utf-8")
    return out_df
