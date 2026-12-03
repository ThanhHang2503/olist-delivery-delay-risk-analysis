"""Shared Confusion Matrix, Threshold-Dependent Metrics & Classification Report utilities (TASK 06.6)."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    matthews_corrcoef,
    precision_score,
    recall_score,
)


def compute_confusion_metrics(
    y_true: np.ndarray | pd.Series,
    y_pred: np.ndarray | pd.Series,
) -> dict[str, Any]:
    """Compute confusion counts using strict labels=[0, 1] order [[TN, FP], [FN, TP]]."""
    yt = np.asarray(y_true, dtype="int64")
    yp = np.asarray(y_pred, dtype="int64")
    cm = confusion_matrix(yt, yp, labels=[0, 1])
    tn, fp, fn, tp = int(cm[0, 0]), int(cm[0, 1]), int(cm[1, 0]), int(cm[1, 1])

    spec = float(tn / (tn + fp)) if (tn + fp) > 0 else np.nan
    fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else np.nan
    fnr = float(fn / (fn + tp)) if (fn + tp) > 0 else np.nan
    npv = float(tn / (tn + fn)) if (tn + fn) > 0 else np.nan

    return {
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
        "specificity": spec,
        "false_positive_rate": fpr,
        "false_negative_rate": fnr,
        "npv": npv,
    }


def compute_threshold_metrics(
    y_true: np.ndarray | pd.Series,
    y_score: np.ndarray | pd.Series,
    threshold: float = 0.50,
    positive_label: int = 1,
) -> dict[str, Any]:
    """Compute threshold-dependent metrics using strict y_score >= threshold without masking undefined precision."""
    yt = np.asarray(y_true, dtype="int64")
    ys = np.asarray(y_score, dtype="float64")
    if len(yt) != len(ys):
        raise ValueError(f"Alignment mismatch: len(y_true)={len(yt)} vs len(y_score)={len(ys)}")
    if np.isnan(ys).any() or np.isinf(ys).any():
        raise ValueError("y_score contains NaN or Inf values.")

    yp = (ys >= float(threshold)).astype("int64")
    cm_dict = compute_confusion_metrics(yt, yp)
    tn, fp, fn, tp = cm_dict["tn"], cm_dict["fp"], cm_dict["fn"], cm_dict["tp"]

    n_tot = int(len(yt))
    n_pos = int((yt == positive_label).sum())
    n_neg = n_tot - n_pos
    has_both = (n_pos > 0) and (n_neg > 0)

    prec_pos = float(precision_score(yt, yp, pos_label=positive_label, zero_division=np.nan)) if (tp + fp) > 0 else np.nan
    rec_pos = float(recall_score(yt, yp, pos_label=positive_label, zero_division=np.nan)) if (tp + fn) > 0 else np.nan
    f1_pos = float(f1_score(yt, yp, pos_label=positive_label, zero_division=np.nan)) if (2 * tp + fp + fn) > 0 else np.nan

    prec_neg = float(tn / (tn + fn)) if (tn + fn) > 0 else np.nan
    rec_neg = cm_dict["specificity"]
    f1_neg = float(2 * tn / (2 * tn + fp + fn)) if (2 * tn + fp + fn) > 0 else np.nan

    macro_prec = float(np.nanmean([prec_neg, prec_pos])) if not (np.isnan(prec_neg) and np.isnan(prec_pos)) else np.nan
    macro_rec = float(np.nanmean([rec_neg, rec_pos])) if not (np.isnan(rec_neg) and np.isnan(rec_pos)) else np.nan
    macro_f1 = float(f1_score(yt, yp, average="macro", zero_division=0.0)) if n_tot > 0 else np.nan
    weighted_f1 = float(f1_score(yt, yp, average="weighted", zero_division=0.0)) if n_tot > 0 else np.nan

    denom_mcc = math.sqrt(float((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)))
    mcc = float(matthews_corrcoef(yt, yp)) if denom_mcc > 0 else np.nan

    undef_notes: list[str] = []
    if (tp + fp) == 0:
        undef_notes.append("precision_positive_undefined_zero_pred_pos")
    if (tn + fn) == 0:
        undef_notes.append("npv_undefined_zero_pred_neg")
    if denom_mcc == 0:
        undef_notes.append("mcc_undefined_zero_pred_margin")

    return {
        "n_samples": n_tot,
        "n_positive": n_pos,
        "n_negative": n_neg,
        "threshold": float(threshold),
        "accuracy": float(accuracy_score(yt, yp)) if n_tot > 0 else np.nan,
        "balanced_accuracy": float(balanced_accuracy_score(yt, yp)) if has_both else np.nan,
        "precision_positive": prec_pos,
        "recall_positive": rec_pos,
        "f1_positive": f1_pos,
        "macro_precision": macro_prec,
        "macro_recall": macro_rec,
        "macro_f1": macro_f1,
        "weighted_f1": weighted_f1,
        "mcc": mcc,
        "undefined_metric_flag": len(undef_notes) > 0,
        "undefined_metric_details": "; ".join(undef_notes) if undef_notes else "ALL_DEFINED",
        **cm_dict,
    }


def build_classification_report(
    y_true: np.ndarray | pd.Series,
    y_pred: np.ndarray | pd.Series,
) -> pd.DataFrame:
    """Build structured classification report DataFrame matching Class 0 (Review > 2) & Class 1 (Review <= 2)."""
    yt = np.asarray(y_true, dtype="int64")
    yp = np.asarray(y_pred, dtype="int64")
    cm = compute_confusion_metrics(yt, yp)
    tn, fp, fn, tp = cm["tn"], cm["fp"], cm["fn"], cm["tp"]
    n_tot = len(yt)
    n0 = tn + fp
    n1 = fn + tp

    p0 = tn / (tn + fn) if (tn + fn) > 0 else np.nan
    r0 = tn / n0 if n0 > 0 else np.nan
    f0 = (2 * tn) / (2 * tn + fp + fn) if (2 * tn + fp + fn) > 0 else 0.0

    p1 = tp / (tp + fp) if (tp + fp) > 0 else np.nan
    r1 = tp / n1 if n1 > 0 else np.nan
    f1 = (2 * tp) / (2 * tp + fp + fn) if (2 * tp + fp + fn) > 0 else 0.0

    acc = (tn + tp) / n_tot if n_tot > 0 else np.nan
    return pd.DataFrame(
        [
            {"Class_Label": "Class 0 (Review > 2)", "Precision": p0, "Recall": r0, "F1_Score": f0, "Support": n0, "Status": "UNDEFINED_PRECISION" if np.isnan(p0) else "DEFINED"},
            {"Class_Label": "Class 1 (Review <= 2 Proxy Positive)", "Precision": p1, "Recall": r1, "F1_Score": f1, "Support": n1, "Status": "UNDEFINED_PRECISION" if np.isnan(p1) else "DEFINED"},
            {"Class_Label": "Accuracy", "Precision": acc, "Recall": acc, "F1_Score": acc, "Support": n_tot, "Status": "DEFINED"},
            {"Class_Label": "Macro Average", "Precision": np.nanmean([p0, p1]), "Recall": np.nanmean([r0, r1]), "F1_Score": (f0 + f1) / 2.0, "Support": n_tot, "Status": "PARTIAL_UNDEFINED" if (np.isnan(p0) or np.isnan(p1)) else "DEFINED"},
            {"Class_Label": "Weighted Average", "Precision": np.nansum([(p0 if not np.isnan(p0) else 0.0) * n0, (p1 if not np.isnan(p1) else 0.0) * n1]) / n_tot, "Recall": (r0 * n0 + r1 * n1) / n_tot, "F1_Score": (f0 * n0 + f1 * n1) / n_tot, "Support": n_tot, "Status": "DEFINED_WITH_ZERO_WEIGHTED_FOR_UNDEF" if (np.isnan(p0) or np.isnan(p1)) else "DEFINED"},
        ]
    )
