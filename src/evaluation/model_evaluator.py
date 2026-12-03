"""Unified Model Evaluator for all 5 models across TASK 06–09 (TASK 06.6 & 06.14)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.evaluation.classification_metrics import build_classification_report, compute_threshold_metrics
from src.evaluation.metric_definitions import extract_positive_proba
from src.evaluation.probability_evaluation import (
    build_calibration_data,
    build_precision_recall_curve,
    build_roc_curve,
    compute_probability_metrics,
)
from src.evaluation.threshold_selection import search_optimal_threshold_f1


LONG_METRIC_COLUMNS = [
    "Experiment_ID",
    "Model_ID",
    "Model_Name",
    "Model_Family",
    "Feature_Set",
    "Dataset_Version",
    "Split_Version",
    "Evaluation_Population",
    "Fold_ID",
    "Threshold_Protocol",
    "Threshold",
    "Metric_Name",
    "Metric_Value",
    "Metric_Status",
    "Sample_Size",
    "Positive_Count",
    "Negative_Count",
    "Evaluation_Cutoff",
    "Source_Artifact",
]


def evaluate_binary_classifier(
    y_true: np.ndarray | pd.Series,
    y_score: np.ndarray | pd.Series,
    *,
    experiment_id: str,
    model_id: str,
    model_name: str,
    model_family: str,
    feature_set: str,
    evaluation_population: str,
    evaluation_cutoff: str,
    fold_id: str = "OUTER",
    threshold_protocol: str = "reference_0.50",
    threshold: float = 0.50,
    fit_time_sec: float | None = None,
    inference_time_sec: float | None = None,
    model_size_bytes: int | None = None,
    peak_rss_mb: float | None = None,
    n_input_features: int | None = None,
    n_transformed_features: int | None = None,
    source_artifact: str = "",
    dataset_version: str = "Olist_v2_FE_v1",
    split_version: str = "SPLIT_T1_V1",
) -> dict[str, Any]:
    """Compute unified probability, threshold, confusion, report, curve, and long-format metric records."""
    prob_m = compute_probability_metrics(y_true, y_score)
    thr_m = compute_threshold_metrics(y_true, y_score, threshold=threshold)

    yt = np.asarray(y_true, dtype="int64")
    ys = np.asarray(y_score, dtype="float64")
    yp = (ys >= float(threshold)).astype("int64")

    clf_report = build_classification_report(yt, yp)
    pr_df = build_precision_recall_curve(yt, ys)
    roc_df = build_roc_curve(yt, ys)
    cal_df = build_calibration_data(yt, ys)

    metric_items: list[tuple[str, float, str]] = [
        ("average_precision", prob_m["average_precision"], "DEFINED" if not np.isnan(prob_m["average_precision"]) else "UNDEFINED"),
        ("roc_auc", prob_m["roc_auc"], "DEFINED" if not np.isnan(prob_m["roc_auc"]) else "UNDEFINED_SINGLE_CLASS"),
        ("brier_score", prob_m["brier_score"], "DEFINED"),
        ("log_loss", prob_m["log_loss"], "DEFINED" if not np.isnan(prob_m["log_loss"]) else "UNDEFINED_SINGLE_CLASS"),
        ("abs_calibration_gap", prob_m["abs_calibration_gap"], "DEFINED"),
        ("accuracy", thr_m["accuracy"], "DEFINED"),
        ("balanced_accuracy", thr_m["balanced_accuracy"], "DEFINED" if not np.isnan(thr_m["balanced_accuracy"]) else "UNDEFINED"),
        ("precision_positive", thr_m["precision_positive"], "DEFINED" if not np.isnan(thr_m["precision_positive"]) else "UNDEFINED_ZERO_PRED_POS"),
        ("recall_positive", thr_m["recall_positive"], "DEFINED" if not np.isnan(thr_m["recall_positive"]) else "UNDEFINED_ZERO_ACTUAL_POS"),
        ("f1_positive", thr_m["f1_positive"], "DEFINED"),
        ("macro_f1", thr_m["macro_f1"], "DEFINED"),
        ("weighted_f1", thr_m["weighted_f1"], "DEFINED"),
        ("specificity", thr_m["specificity"], "DEFINED" if not np.isnan(thr_m["specificity"]) else "UNDEFINED"),
        ("false_positive_rate", thr_m["false_positive_rate"], "DEFINED" if not np.isnan(thr_m["false_positive_rate"]) else "UNDEFINED"),
        ("false_negative_rate", thr_m["false_negative_rate"], "DEFINED" if not np.isnan(thr_m["false_negative_rate"]) else "UNDEFINED"),
        ("npv", thr_m["npv"], "DEFINED" if not np.isnan(thr_m["npv"]) else "UNDEFINED_ZERO_PRED_NEG"),
        ("mcc", thr_m["mcc"], "DEFINED" if not np.isnan(thr_m["mcc"]) else "UNDEFINED_ZERO_PRED_MARGIN"),
        ("tn", float(thr_m["tn"]), "DEFINED"),
        ("fp", float(thr_m["fp"]), "DEFINED"),
        ("fn", float(thr_m["fn"]), "DEFINED"),
        ("tp", float(thr_m["tp"]), "DEFINED"),
    ]
    for opt_name, opt_val in [
        ("training_time_sec", fit_time_sec),
        ("inference_time_sec", inference_time_sec),
        ("model_size_bytes", float(model_size_bytes) if model_size_bytes is not None else None),
        ("peak_rss_mb", peak_rss_mb),
        ("n_input_features", float(n_input_features) if n_input_features is not None else None),
        ("n_transformed_features", float(n_transformed_features) if n_transformed_features is not None else None),
    ]:
        if opt_val is not None:
            metric_items.append((opt_name, float(opt_val), "DEFINED"))

    long_rows = [
        {
            "Experiment_ID": experiment_id,
            "Model_ID": model_id,
            "Model_Name": model_name,
            "Model_Family": model_family,
            "Feature_Set": feature_set,
            "Dataset_Version": dataset_version,
            "Split_Version": split_version,
            "Evaluation_Population": evaluation_population,
            "Fold_ID": str(fold_id),
            "Threshold_Protocol": threshold_protocol,
            "Threshold": float(threshold),
            "Metric_Name": m_name,
            "Metric_Value": m_val,
            "Metric_Status": m_stat,
            "Sample_Size": thr_m["n_samples"],
            "Positive_Count": thr_m["n_positive"],
            "Negative_Count": thr_m["n_negative"],
            "Evaluation_Cutoff": evaluation_cutoff,
            "Source_Artifact": source_artifact,
        }
        for m_name, m_val, m_stat in metric_items
    ]

    summary = {**prob_m, **thr_m}
    return {
        "summary": summary,
        "long_df": pd.DataFrame(long_rows, columns=LONG_METRIC_COLUMNS),
        "classification_report": clf_report,
        "pr_curve": pr_df,
        "roc_curve": roc_df,
        "calibration_bins": cal_df,
    }


def predict_positive_scores(model: Any, X: Any, positive_label: int = 1) -> np.ndarray:
    """Delegate safely to verified positive-class probability extractor."""
    return extract_positive_proba(model, X, positive_label=positive_label)
