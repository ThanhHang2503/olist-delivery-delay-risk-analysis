"""Immutable Main Model Locking and Packaging before Test Unlock (TASK 08.4 / DEC-041)."""

from __future__ import annotations

import hashlib
import json
import platform
import shutil
from datetime import datetime
from typing import Any

import joblib
import lightgbm
import numpy as np
import pandas as pd
import sklearn
import yaml

from src.data_ingestion.inventory import compute_sha256
from src.evaluation.metric_definitions import extract_positive_proba
from src.preprocessing.feature_schema import prepare_X_for_sklearn
from src.training.dataset_loader import load_experimental_data
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def lock_and_package_main_model() -> dict[str, Any]:
    """Copy byte-exact Random Forest A After-Tuning pipeline into models/main_model/ and lock pre-Test."""
    mc_cfg = load_yaml_config("configs/main_model_config.yaml")["main_model"]
    src_pipe_path = resolve_project_path(mc_cfg["source_pipeline_path"])
    src_dir = src_pipe_path.parent
    out_dir = resolve_project_path("models/main_model")
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Byte-exact copy of fitted Option-A pipeline (no retraining!)
    main_pipe_path = out_dir / "main_model.joblib"
    shutil.copy2(src_pipe_path, main_pipe_path)
    src_sha = compute_sha256(src_pipe_path)
    main_sha = compute_sha256(main_pipe_path)
    if src_sha != main_sha or main_sha != mc_cfg["source_pipeline_sha256"]:
        raise RuntimeError(f"Main model SHA256 mismatch: {src_sha} vs {main_sha}")

    # 2. Reload check strictly against frozen Effective Validation predictions (allow_test=False)
    reloaded = joblib.load(main_pipe_path)
    prep = reloaded.named_steps["preprocessor"]
    clf = reloaded.named_steps["classifier"]
    joblib.dump(prep, out_dir / "preprocessor.joblib")
    joblib.dump(clf, out_dir / "classifier.joblib")

    data_a = load_experimental_data("A", allow_test=False, task_id="TASK_08")
    meta = data_a["metadata"]
    feat_cols = data_a["feature_names"]
    val_mask = meta["nominal_split"] == "Validation"
    split_reg = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    val_split_df = split_reg[split_reg["nominal_split"] == "Validation"]
    eval_cutoff = pd.Timestamp(val_split_df["prediction_timestamp"].min()) - pd.Timedelta(seconds=1)
    # Match exact Effective Validation orders from TASK 07 frozen predictions
    frozen_val = pd.read_parquet(
        resolve_project_path("artifacts/predictions/trained/random_forest_a_after_tuning_val_predictions.parquet")
    )
    X_full = prepare_X_for_sklearn(data_a["X"], feat_cols)
    X_val_map = X_full.loc[val_mask].copy()
    X_val_map["Order_ID"] = meta.loc[val_mask, "order_id"].astype(str).to_numpy()
    X_val_eff = (
        frozen_val[["Order_ID"]]
        .merge(X_val_map, on="Order_ID", how="left", validate="one_to_one")[feat_cols]
        .copy()
    )

    reloaded_scores = extract_positive_proba(reloaded, X_val_eff, positive_label=1)
    frozen_scores = frozen_val["Y_Score"].to_numpy(dtype="float64")
    val_parity_max_diff = float(np.max(np.abs(reloaded_scores - frozen_scores)))
    opt_thr = float(mc_cfg["thresholds"]["deployed_default"])
    if val_parity_max_diff >= 1e-12:
        raise RuntimeError(f"Main model Effective Validation parity failed: {val_parity_max_diff}")
    if not np.array_equal((reloaded_scores >= opt_thr).astype(int), (frozen_scores >= opt_thr).astype(int)):
        raise RuntimeError("Main model Effective Validation binary classification parity mismatch at locked threshold")

    # 3. Copy schema & metadata artifacts cleanly + create lock package docs
    schema_obj = json.loads((src_dir / "feature_schema.json").read_text(encoding="utf-8"))
    (out_dir / "feature_schema.json").write_text(json.dumps(schema_obj, indent=2), encoding="utf-8")
    shutil.copy2(src_dir / "transformed_feature_names.csv", out_dir / "transformed_feature_names.csv")
    shutil.copy2(src_dir / "model_config.yaml", out_dir / "model_config.yaml")

    src_meta = json.loads((src_dir / "model_metadata.json").read_text(encoding="utf-8"))
    prep_sha = compute_sha256(out_dir / "preprocessor.joblib")
    clf_sha = compute_sha256(out_dir / "classifier.joblib")
    schema_sha16 = hashlib.sha256((out_dir / "feature_schema.json").read_bytes()).hexdigest()[:16]

    thr_cfg = {
        "model_id": mc_cfg["model_id"],
        "dec_reference": "DEC-041",
        "reference_threshold": 0.50,
        "deployed_threshold": opt_thr,
        "optimization_criterion": "validation_max_f1_positive",
        "decision_rule": "y_pred = (positive_class_probability >= threshold).astype(int)",
        "calibration_applied": False,
        "locked_before_test": True,
        "locked_at": datetime.now().isoformat(timespec="seconds"),
    }
    (out_dir / "threshold_config.json").write_text(json.dumps(thr_cfg, indent=2), encoding="utf-8")

    lock_obj = {
        "lock_version": "1.0",
        "lock_status": "LOCKED_BEFORE_TEST_UNLOCK",
        "model_id": mc_cfg["model_id"],
        "candidate_id": mc_cfg["candidate_id"],
        "model_family": mc_cfg["model_family"],
        "feature_set": "A",
        "n_input_features": len(feat_cols),
        "n_transformed_features": int(schema_obj["n_transformed_features"]),
        "training_stage": "AFTER_TUNING",
        "weighting_mode": "unweighted",
        "refit_option": "Option A (Effective Train 62,654)",
        "hyperparameters": src_meta["Hyperparameters"],
        "locked_threshold": opt_thr,
        "reference_threshold": 0.50,
        "calibration_applied": False,
        "source_pipeline_path": mc_cfg["source_pipeline_path"],
        "source_pipeline_sha256": src_sha,
        "main_model_joblib_sha256": main_sha,
        "preprocessor_joblib_sha256": prep_sha,
        "classifier_joblib_sha256": clf_sha,
        "feature_schema_sha16": schema_sha16,
        "validation_reload_parity_max_abs_diff": val_parity_max_diff,
        "validation_n_orders": len(frozen_val),
        "validation_eval_cutoff_note": str(eval_cutoff),
        "locked_at": datetime.now().isoformat(timespec="seconds"),
    }
    (out_dir / "main_model_lock.json").write_text(json.dumps(lock_obj, indent=2), encoding="utf-8")

    meta_pkg = dict(src_meta)
    meta_pkg["Main_Model_Lock_Status"] = "LOCKED_BEFORE_TEST_UNLOCK"
    meta_pkg["Deployed_Threshold"] = opt_thr
    meta_pkg["Main_Model_SHA256"] = main_sha
    (out_dir / "model_metadata.json").write_text(json.dumps(meta_pkg, indent=2), encoding="utf-8")

    inf_contract = {
        "contract_version": "1.0",
        "model_id": mc_cfg["model_id"],
        "feature_set": "A",
        "prediction_cutoff": "T1 (order_approved_at)",
        "requires_historical_store": False,
        "required_input_features": feat_cols,
        "n_input_features": len(feat_cols),
        "positive_class_label": 1,
        "target_definition": "target_low_review (review_score <= 2, proxy negative customer experience)",
        "deployed_threshold": opt_thr,
        "reference_threshold": 0.50,
    }
    (out_dir / "inference_contract.json").write_text(json.dumps(inf_contract, indent=2), encoding="utf-8")

    deps = {
        "python": platform.python_version(),
        "scikit_learn": sklearn.__version__,
        "lightgbm": lightgbm.__version__,
        "joblib": joblib.__version__,
        "numpy": np.__version__,
        "pandas": pd.__version__,
    }
    (out_dir / "dependency_versions.json").write_text(json.dumps(deps, indent=2), encoding="utf-8")

    readme_txt = (
        f"# Main Model Package — `{mc_cfg['model_id']}`\n\n"
        f"- **Candidate ID:** `{mc_cfg['candidate_id']}` (`DEC-038` / `DEC-041`)\n"
        f"- **Feature Set:** `A` (`{len(feat_cols)}` Base Features, zero historical leakage)\n"
        f"- **Deployed Threshold:** `{opt_thr}` (`Effective Validation` max F1+ under `DEC-030`)\n"
        f"- **Option A Fit:** `Effective Train (62,654)` — byte-exact copy of `{mc_cfg['source_pipeline_path']}`\n"
        f"- **SHA-256 (`main_model.joblib`):** `{main_sha}`\n"
    )
    (out_dir / "README.md").write_text(readme_txt, encoding="utf-8")
    (out_dir / "MODEL_CARD.md").write_text(
        readme_txt
        + "\n## Validation Summary (`n=11,560`)\n"
        + f"- `Average Precision`: `{mc_cfg['validation_reference_metrics']['average_precision']:.6f}`\n"
        + f"- `ROC-AUC`: `{mc_cfg['validation_reference_metrics']['roc_auc']:.6f}`\n"
        + f"- `Brier Score`: `{mc_cfg['validation_reference_metrics']['brier_score']:.6f}`\n"
        + f"- `Opt F1+`: `{mc_cfg['validation_reference_metrics']['f1_positive_opt']:.6f}`\n",
        encoding="utf-8",
    )

    # Manifest over all files inside models/main_model except model_manifest.csv itself
    manifest_rows = []
    for p in sorted(out_dir.iterdir()):
        if p.is_file() and p.name != "model_manifest.csv":
            manifest_rows.append(
                {
                    "File_Name": p.name,
                    "Relative_Path": f"models/main_model/{p.name}",
                    "Size_Bytes": int(p.stat().st_size),
                    "SHA256": compute_sha256(p),
                }
            )
    pd.DataFrame(manifest_rows).to_csv(out_dir / "model_manifest.csv", index=False, encoding="utf-8")
    return lock_obj
