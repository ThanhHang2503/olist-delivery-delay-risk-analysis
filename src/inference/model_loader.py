"""Production Main Model Package Loader & Integrity Verifier (TASK 08.15)."""

from __future__ import annotations

import hashlib
import json
from typing import Any

import joblib
import yaml

from src.data_ingestion.inventory import compute_sha256
from src.utils.paths import resolve_project_path


def verify_main_model_package_integrity(package_dir: str = "models/main_model") -> dict[str, Any]:
    """Verify SHA-256 and contract integrity of all locked Main Model package artifacts."""
    root = resolve_project_path(package_dir)
    lock_obj = json.loads((root / "main_model_lock.json").read_text(encoding="utf-8"))
    thr_obj = json.loads((root / "threshold_config.json").read_text(encoding="utf-8"))
    schema_obj = json.loads((root / "feature_schema.json").read_text(encoding="utf-8"))
    contract_obj = json.loads((root / "inference_contract.json").read_text(encoding="utf-8"))

    actual_main_sha = compute_sha256(root / "main_model.joblib")
    actual_prep_sha = compute_sha256(root / "preprocessor.joblib")
    actual_clf_sha = compute_sha256(root / "classifier.joblib")
    actual_schema_sha16 = hashlib.sha256((root / "feature_schema.json").read_bytes()).hexdigest()[:16]

    if actual_main_sha != lock_obj["main_model_joblib_sha256"]:
        raise RuntimeError("Main model joblib SHA256 verification failed.")
    if actual_prep_sha != lock_obj["preprocessor_joblib_sha256"]:
        raise RuntimeError("Main model preprocessor joblib SHA256 verification failed.")
    if actual_clf_sha != lock_obj["classifier_joblib_sha256"]:
        raise RuntimeError("Main model classifier joblib SHA256 verification failed.")
    if actual_schema_sha16 != lock_obj["feature_schema_sha16"]:
        raise RuntimeError("Main model feature schema hash mismatch.")

    return {
        "model_id": lock_obj["model_id"],
        "main_model_sha256": actual_main_sha,
        "locked_threshold": float(thr_obj["deployed_threshold"]),
        "n_input_features": int(schema_obj["n_input_features"]),
        "input_features": list(schema_obj["input_features"]),
        "contract_version": contract_obj["contract_version"],
        "integrity_status": "PASS",
    }


def load_main_model_package(package_dir: str = "models/main_model", verify_integrity: bool = True) -> dict[str, Any]:
    """Load the immutable locked Main Model pipeline, schema, threshold, and metadata."""
    info = verify_main_model_package_integrity(package_dir) if verify_integrity else {}
    root = resolve_project_path(package_dir)
    pipeline = joblib.load(root / "main_model.joblib")
    thr_obj = json.loads((root / "threshold_config.json").read_text(encoding="utf-8"))
    schema_obj = json.loads((root / "feature_schema.json").read_text(encoding="utf-8"))
    lock_obj = json.loads((root / "main_model_lock.json").read_text(encoding="utf-8"))
    return {
        "pipeline": pipeline,
        "threshold_config": thr_obj,
        "feature_schema": schema_obj,
        "lock_metadata": lock_obj,
        "integrity": info,
    }
