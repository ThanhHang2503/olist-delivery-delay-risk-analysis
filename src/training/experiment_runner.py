"""Shared Model Execution, Serialization & Verification Runner for TASK 06–09."""

from __future__ import annotations

import hashlib
import time
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from src.evaluation.model_evaluator import predict_positive_scores


def sha256_file(path: Path) -> str:
    """Compute SHA-256 hex digest for a serialized artifact."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fit_and_time_model(model: Any, X_train: Any, y_train: np.ndarray | pd.Series) -> tuple[Any, float]:
    """Fit estimator on training slice and measure exact wall-clock seconds."""
    t0 = time.perf_counter()
    model.fit(X_train, y_train)
    elapsed = time.perf_counter() - t0
    return model, float(elapsed)


def predict_and_time_scores(
    model: Any,
    X: Any,
    positive_label: int = 1,
) -> tuple[np.ndarray, float]:
    """Predict positive-class probabilities safely and validate finiteness + [0, 1] bounds."""
    t0 = time.perf_counter()
    scores = predict_positive_scores(model, X, positive_label=positive_label)
    elapsed = time.perf_counter() - t0

    if len(scores) != len(X):
        raise ValueError(f"Prediction length mismatch: got {len(scores)}, expected {len(X)}")
    if not np.all(np.isfinite(scores)):
        raise ValueError("Non-finite probability scores produced by model.")
    if float(np.min(scores)) < -1e-12 or float(np.max(scores)) > 1.0 + 1e-12:
        raise ValueError(f"Probabilities out of [0, 1]: min={np.min(scores)}, max={np.max(scores)}")
    scores = np.clip(scores, 0.0, 1.0)
    return scores, float(elapsed)


def save_and_verify_model_reload(
    model: Any,
    save_path: Path,
    X_sample: Any,
    expected_scores: np.ndarray,
    positive_label: int = 1,
) -> dict[str, Any]:
    """Serialize model with joblib, reload immediately, and verify 100% score parity (W35)."""
    save_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, save_path)
    reloaded = joblib.load(save_path)
    reloaded_scores = predict_positive_scores(reloaded, X_sample, positive_label=positive_label)
    max_abs_diff = float(np.max(np.abs(reloaded_scores - expected_scores)))
    exact_match = bool(np.array_equal(reloaded_scores, expected_scores))
    return {
        "Artifact_Path": str(save_path),
        "Size_Bytes": int(save_path.stat().st_size),
        "SHA256": sha256_file(save_path),
        "Reload_Row_Count": int(len(reloaded_scores)),
        "Max_Abs_Diff": max_abs_diff,
        "Exact_Parity": exact_match,
        "Status": "PASS" if max_abs_diff == 0.0 else "FAIL",
    }
