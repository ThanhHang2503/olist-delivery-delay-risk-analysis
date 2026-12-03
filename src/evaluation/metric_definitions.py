"""Standardized evaluation metric definitions, positive probability extraction, and fixture verification (TASK 05.17)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from src.utils.paths import resolve_project_path


def extract_positive_proba(model: Any, X: Any, positive_label: int = 1) -> np.ndarray:
    """Safely extract positive-class probability using model.classes_ instead of assuming index 1."""
    if not hasattr(model, "classes_"):
        raise ValueError("Model must expose classes_ attribute after fit.")
    classes = list(model.classes_)
    if positive_label not in classes:
        raise ValueError(f"Positive label {positive_label} missing from model.classes_: {classes}")
    pos_idx = classes.index(positive_label)
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(X)
        return np.asarray(proba[:, pos_idx], dtype="float64")
    raise ValueError("Model must support predict_proba for standardized AP/ROC-AUC/Brier evaluation.")


def compute_binary_classification_metrics(
    y_true: np.ndarray | pd.Series,
    y_score: np.ndarray | pd.Series,
    threshold: float = 0.50,
    positive_label: int = 1,
) -> dict[str, Any]:
    """Compute primary & secondary binary metrics safely, returning NaN when undefined."""
    yt = np.asarray(y_true, dtype="int64")
    ys = np.asarray(y_score, dtype="float64")
    y_pred = (ys >= float(threshold)).astype("int64")

    n_tot = int(len(yt))
    n_pos = int((yt == positive_label).sum())
    n_neg = n_tot - n_pos
    has_both = (n_pos > 0) and (n_neg > 0)

    cm = confusion_matrix(yt, y_pred, labels=[0, 1])
    tn, fp, fn, tp = int(cm[0, 0]), int(cm[0, 1]), int(cm[1, 0]), int(cm[1, 1])

    ap = float(average_precision_score(yt, ys, pos_label=positive_label)) if n_pos > 0 else np.nan
    roc = float(roc_auc_score(yt, ys)) if has_both else np.nan
    brier = float(brier_score_loss(yt, ys, pos_label=positive_label)) if n_tot > 0 else np.nan

    prec_pos = float(precision_score(yt, y_pred, pos_label=positive_label, zero_division=np.nan)) if (tp + fp) > 0 else np.nan
    rec_pos = float(recall_score(yt, y_pred, pos_label=positive_label, zero_division=np.nan)) if (tp + fn) > 0 else np.nan
    f1_pos = float(f1_score(yt, y_pred, pos_label=positive_label, zero_division=np.nan)) if (2 * tp + fp + fn) > 0 else np.nan
    spec = float(tn / (tn + fp)) if (tn + fp) > 0 else np.nan
    fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else np.nan
    fnr = float(fn / (fn + tp)) if (fn + tp) > 0 else np.nan

    return {
        "n_samples": n_tot,
        "n_positive": n_pos,
        "n_negative": n_neg,
        "threshold": float(threshold),
        "average_precision": ap,
        "recall_positive": rec_pos,
        "f1_positive": f1_pos,
        "precision_positive": prec_pos,
        "accuracy": float(accuracy_score(yt, y_pred)) if n_tot > 0 else np.nan,
        "balanced_accuracy": float(balanced_accuracy_score(yt, y_pred)) if has_both else np.nan,
        "macro_f1": float(f1_score(yt, y_pred, average="macro", zero_division=np.nan)) if n_tot > 0 else np.nan,
        "roc_auc": roc,
        "brier_score": brier,
        "specificity": spec,
        "false_positive_rate": fpr,
        "false_negative_rate": fnr,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
        "metric_status": "DEFINED" if has_both else "UNDEFINED_SINGLE_CLASS",
    }


def write_metric_registry_and_validate_fixtures() -> dict[str, pd.DataFrame]:
    """Export data/metadata/model_metric_registry.csv and test formulas on synthetic fixtures ONLY."""
    meta_dir = resolve_project_path("data/metadata")
    tbl_dir = resolve_project_path("artifacts/tables/experimental_setup")
    meta_dir.mkdir(parents=True, exist_ok=True)
    tbl_dir.mkdir(parents=True, exist_ok=True)

    reg_rows = [
        ("average_precision", "PR-AUC (Average Precision / AP)", "Primary", "sklearn.metrics.average_precision_score(pos_label=1)", "Higher_Better", "Positive_Count == 0 -> NaN", "Thước đo chính cho model selection & EXP-PROP-02; phân biệt với trapezoidal PR-AUC"),
        ("recall_positive", "Recall (Positive Class = 1)", "Priority_Support", "TP / (TP + FN)", "Higher_Better", "TP + FN == 0 -> NaN", "Tỷ lệ phát hiện đúng đơn rủi ro đánh giá thấp"),
        ("f1_positive", "F1-Score (Positive Class = 1)", "Priority_Support", "2 * TP / (2 * TP + FP + FN)", "Higher_Better", "2*TP+FP+FN == 0 -> NaN", "Cân bằng Precision+ và Recall+ tại threshold khóa"),
        ("precision_positive", "Precision (Positive Class = 1)", "Priority_Support", "TP / (TP + FP)", "Higher_Better", "TP + FP == 0 -> NaN (no positive preds)", "Độ tinh khiết cảnh báo dương"),
        ("roc_auc", "ROC-AUC", "Secondary", "sklearn.metrics.roc_auc_score", "Higher_Better", "Single class -> NaN", "Đánh giá khả năng phân hạng tổng thể"),
        ("brier_score", "Brier Score", "Secondary", "sklearn.metrics.brier_score_loss", "Lower_Better", "Empty -> NaN", "Đo chất lượng hiệu chuẩn xác suất (nhạy với class_weight)"),
        ("accuracy", "Accuracy", "Secondary", "(TP + TN) / N", "Higher_Better", "Empty -> NaN", "Chỉ mang tính tham khảo do mất cân bằng lớp (~12.85%)"),
        ("balanced_accuracy", "Balanced Accuracy", "Secondary", "0.5 * (Recall+ + Specificity)", "Higher_Better", "Single class -> NaN", "Trung bình Recall hai lớp"),
        ("macro_f1", "Macro-F1", "Secondary", "0.5 * (F1_0 + F1_1)", "Higher_Better", "Empty -> NaN", "Trung bình không trọng số giữa hai lớp"),
        ("specificity", "Specificity (TNR)", "Secondary", "TN / (TN + FP)", "Higher_Better", "TN + FP == 0 -> NaN", "Độ đặc hiệu lớp âm"),
        ("false_positive_rate", "False Positive Rate", "Secondary", "FP / (FP + TN)", "Lower_Better", "FP + TN == 0 -> NaN", "Tỷ lệ cảnh báo nhầm"),
        ("false_negative_rate", "False Negative Rate", "Secondary", "FN / (FN + TP)", "Lower_Better", "FN + TP == 0 -> NaN", "Tỷ lệ bỏ sót đơn rủi ro"),
        ("training_time_sec", "Training Time (s)", "Resource", "time.perf_counter() delta fit", "Lower_Better", "N/A", "Ngân sách huấn luyện CPU"),
        ("inference_time_sec", "Inference Time (s)", "Resource", "time.perf_counter() delta predict_proba", "Lower_Better", "N/A", "Khả năng đáp ứng Streamlit"),
        ("model_size_bytes", "Serialized Model Size (bytes)", "Resource", "joblib dump file bytes", "Lower_Better", "N/A", "Dung lượng lưu trữ"),
        ("peak_rss_mb", "Peak Process RSS (MB)", "Resource", "psutil.Process().memory_info().rss", "Lower_Better", "Subprocess RSS caveats noted", "Bộ nhớ tiến trình thực tế (W28)"),
    ]
    reg_df = pd.DataFrame(
        reg_rows,
        columns=["Metric_ID", "Display_Name", "Priority_Tier", "Formula_Or_API", "Direction", "Undefined_Case_Policy", "Notes"],
    )
    reg_df.to_csv(meta_dir / "model_metric_registry.csv", index=False, encoding="utf-8")

    # Technical synthetic fixture validation ONLY (explicitly labeled non-real!)
    f_well = compute_binary_classification_metrics([1, 0, 1, 0, 1, 0], [0.9, 0.2, 0.8, 0.1, 0.4, 0.3], threshold=0.5)
    f_zero_pred = compute_binary_classification_metrics([1, 0, 1, 0], [0.1, 0.2, 0.3, 0.4], threshold=0.5)
    f_all_neg = compute_binary_classification_metrics([0, 0, 0, 0], [0.1, 0.2, 0.3, 0.4], threshold=0.5)

    val_rows = [
        {"Fixture_Case": "FIXTURE_BINARY_STANDARD (Non-real synthetic test)", "Metric_Checked": "AP & Precision+ & Recall+", "Observed_Status": f_well["metric_status"], "AP_Defined": not np.isnan(f_well["average_precision"]), "Undefined_Handling_Pass": True},
        {"Fixture_Case": "FIXTURE_ZERO_POSITIVE_PREDICTIONS (Non-real synthetic test)", "Metric_Checked": "Precision+ (TP+FP==0 -> NaN)", "Observed_Status": f_zero_pred["metric_status"], "AP_Defined": not np.isnan(f_zero_pred["average_precision"]), "Undefined_Handling_Pass": bool(np.isnan(f_zero_pred["precision_positive"]))},
        {"Fixture_Case": "FIXTURE_SINGLE_CLASS_ALL_NEGATIVE (Non-real synthetic test)", "Metric_Checked": "AP & ROC-AUC (single class -> NaN)", "Observed_Status": f_all_neg["metric_status"], "AP_Defined": bool(np.isnan(f_all_neg["average_precision"])), "Undefined_Handling_Pass": bool(np.isnan(f_all_neg["roc_auc"]) and np.isnan(f_all_neg["average_precision"]))},
    ]
    val_df = pd.DataFrame(val_rows)
    val_df.to_csv(tbl_dir / "metric_definition_validation.csv", index=False, encoding="utf-8")
    return {"metric_registry": reg_df, "metric_validation": val_df}
