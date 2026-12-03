"""300-DPI Vietnamese Baseline Visualization Generator & Figure Manifest (TASK 06.10)."""

from __future__ import annotations

import hashlib
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.utils.paths import resolve_project_path


def _file_sha256(p) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def generate_baseline_figures(
    *,
    y_train: np.ndarray,
    y_val: np.ndarray,
    score_val: np.ndarray,
    eval_ref: dict[str, Any],
    eval_opt: dict[str, Any],
    threshold_sweep_df: pd.DataFrame,
    opt_threshold: float,
    cv_fold_df: pd.DataFrame,
) -> pd.DataFrame:
    """Create 12 real-data 300-DPI Vietnamese figures F01..F12 in artifacts/figures/baseline/ and figure_manifest.csv."""
    fig_dir = resolve_project_path("artifacts/figures/baseline")
    fig_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    manifest_rows: list[dict[str, Any]] = []

    def _save(fig_id: str, fname: str, title: str, pop: str) -> None:
        p = fig_dir / fname
        plt.tight_layout()
        plt.savefig(p, dpi=300)
        plt.close()
        manifest_rows.append(
            {
                "Figure_ID": fig_id,
                "File_Name": fname,
                "Relative_Path": f"artifacts/figures/baseline/{fname}",
                "Title": title,
                "Population_Scope": pop,
                "DPI": 300,
                "Size_Bytes": p.stat().st_size,
                "SHA256": _file_sha256(p),
            }
        )

    # F01: Class Distribution Effective Train vs Effective Validation
    fig, ax = plt.subplots(figsize=(8.8, 4.5))
    tr_pos, tr_neg = int(y_train.sum()), int(len(y_train) - y_train.sum())
    va_pos, va_neg = int(y_val.sum()), int(len(y_val) - y_val.sum())
    x = np.arange(2)
    ax.bar(x - 0.18, [tr_neg, va_neg], width=0.35, label="Negative (Review > 2)", color="#4c72b0")
    ax.bar(x + 0.18, [tr_pos, va_pos], width=0.35, label="Positive (Review <= 2)", color="#c44e52")
    ax.text(0 - 0.18, tr_neg + 700, f"{tr_neg:,}\n({tr_neg/len(y_train):.2%})", ha="center", fontsize=8.5)
    ax.text(0 + 0.18, tr_pos + 700, f"{tr_pos:,}\n({tr_pos/len(y_train):.2%})", ha="center", fontsize=8.5)
    ax.text(1 - 0.18, va_neg + 700, f"{va_neg:,}\n({va_neg/len(y_val):.2%})", ha="center", fontsize=8.5)
    ax.text(1 + 0.18, va_pos + 700, f"{va_pos:,}\n({va_pos/len(y_val):.2%})", ha="center", fontsize=8.5)
    ax.set_xticks(x)
    ax.set_xticklabels(["Effective Train (n=62,654)", "Effective Validation (n=11,560)"])
    ax.set_ylabel("Số đơn hàng (order_id)")
    ax.set_ylim(0, max(tr_neg, va_neg) + 7500)
    ax.set_title("F01 — Phân bố lớp mục tiêu Effective Train vs Effective Validation", fontweight="bold")
    ax.legend()
    _save("F01", "f01_train_validation_class_distribution.png", "Phân bố target Train và Validation", "Effective Train & Effective Validation")

    # Helper for Confusion Matrix plots (F02 & F03)
    def _plot_cm(summary: dict[str, Any], thr_lbl: str, fig_id: str, fname: str) -> None:
        mat = np.array([[summary["tn"], summary["fp"]], [summary["fn"], summary["tp"]]])
        fig, ax = plt.subplots(figsize=(6.2, 4.8))
        im = ax.imshow(mat, cmap="Blues")
        plt.colorbar(im, ax=ax)
        for i in range(2):
            for j in range(2):
                val = mat[i, j]
                color = "white" if val > mat.max() * 0.5 else "black"
                lbl = [["TN", "FP"], ["FN", "TP"]][i][j]
                ax.text(j, i, f"{lbl}\n{val:,}\n({val/mat.sum():.2%})", ha="center", va="center", color=color, fontweight="bold")
        ax.set_xticks([0, 1])
        ax.set_yticks([0, 1])
        ax.set_xticklabels(["Dự đoán 0 (>2 sao)", "Dự đoán 1 (<=2 sao)"])
        ax.set_yticklabels(["Thực tế 0 (>2 sao)", "Thực tế 1 (<=2 sao)"])
        ax.set_title(f"{fig_id} — Confusion Matrix Dummy Baseline ({thr_lbl}, n={mat.sum():,})", fontsize=10, fontweight="bold")
        _save(fig_id, fname, f"Confusion Matrix ({thr_lbl})", "Effective Validation (n=11,560)")

    _plot_cm(eval_ref["summary"], "Threshold tham chiếu = 0.50", "F02", "f02_confusion_matrix_ref_050.png")
    _plot_cm(eval_opt["summary"], f"Threshold tối ưu F1+ = {opt_threshold:.6f}", "F03", "f03_confusion_matrix_opt_f1.png")

    # F04: Precision-Recall Curve
    pr = eval_ref["pr_curve"]
    prev_val = float(y_val.mean())
    ap_val = eval_ref["summary"]["average_precision"]
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    ax.plot(pr["recall"], pr["precision"], lw=2.2, color="#2b5c8f", label=f"Dummy Classifier (AP = {ap_val:.6f})")
    ax.axhline(prev_val, color="#c44e52", ls="--", lw=1.5, label=f"Baseline ngẫu nhiên = Tỷ lệ dương Val ({prev_val:.6f})")
    ax.set_xlabel("Recall (Lớp dương = 1)")
    ax.set_ylabel("Precision (Lớp dương = 1)")
    ax.set_xlim(0, 1.02)
    ax.set_ylim(0, 1.05)
    ax.set_title("F04 — Precision–Recall Curve của Dummy Classifier (Constant Score)", fontweight="bold")
    ax.legend(loc="upper right")
    _save("F04", "f04_precision_recall_curve.png", "Precision-Recall Curve Dummy Classifier", "Effective Validation (n=11,560)")

    # F05: ROC Curve
    roc = eval_ref["roc_curve"]
    auc_val = eval_ref["summary"]["roc_auc"]
    fig, ax = plt.subplots(figsize=(7.0, 4.8))
    ax.plot(roc["fpr"], roc["tpr"], lw=2.2, color="#2b5c8f", label=f"Dummy Classifier (ROC-AUC = {auc_val:.4f})")
    ax.plot([0, 1], [0, 1], color="#888888", ls="--", label="Đường chéo phân hạng ngẫu nhiên (0.50)")
    ax.set_xlabel("False Positive Rate (FPR)")
    ax.set_ylabel("True Positive Rate (Recall+)")
    ax.set_title("F05 — ROC Curve của Dummy Classifier trên Effective Validation", fontweight="bold")
    ax.legend(loc="lower right")
    _save("F05", "f05_roc_curve.png", "ROC Curve Dummy Classifier", "Effective Validation (n=11,560)")

    # F06: Probability Score Distribution
    fig, ax = plt.subplots(figsize=(7.5, 4.3))
    p_prior = float(score_val[0])
    ax.axvline(p_prior, color="#c44e52", lw=3.0, label=f"Toàn bộ 11,560 đơn nhận xác suất P(y=1) = {p_prior:.6f}")
    ax.bar([p_prior], [len(score_val)], width=0.04, color="#4c72b0", alpha=0.8)
    ax.set_xlim(0, 0.55)
    ax.set_xlabel("Xác suất dự đoán lớp dương P(review_score <= 2)")
    ax.set_ylabel("Số đơn hàng (n = 11,560)")
    ax.set_title("F06 — Phân bố xác suất dự đoán đồng nhất (Strategy = 'prior')", fontweight="bold")
    ax.legend()
    _save("F06", "f06_probability_score_distribution.png", "Probability Score Distribution", "Effective Validation (n=11,560)")

    # F07: Reliability Diagram (Strictly single observed bin!)
    cal = eval_ref["calibration_bins"]
    brier_val = eval_ref["summary"]["brier_score"]
    fig, ax = plt.subplots(figsize=(7.0, 4.8))
    ax.plot([0, 0.3], [0, 0.3], "k--", label="Hiệu chuẩn lý tưởng (y = x)")
    ax.scatter(cal["Mean_Predicted_Prob"], cal["Observed_Positive_Fraction"], s=140, color="#c44e52", zorder=5,
               label=f"Bin thực tế duy nhất (n={int(cal['Sample_Count'].iloc[0]):,})\nPredicted={cal['Mean_Predicted_Prob'].iloc[0]:.4f} vs Observed={cal['Observed_Positive_Fraction'].iloc[0]:.4f}\nBrier Score = {brier_val:.6f}")
    ax.set_xlim(0, 0.25)
    ax.set_ylim(0, 0.25)
    ax.set_xlabel("Xác suất dự đoán trung bình (Train Prior)")
    ax.set_ylabel("Tỷ lệ dương thực tế (Validation Prevalence)")
    ax.set_title("F07 — Reliability Diagram của Dummy Classifier (Chỉ có 1 bin quan sát)", fontweight="bold")
    ax.legend(loc="upper left")
    _save("F07", "f07_reliability_diagram.png", "Reliability Diagram (Single Bin)", "Effective Validation (n=11,560)")

    # F08: Threshold Trade-off
    fig, ax = plt.subplots(figsize=(9.0, 4.8))
    sw = threshold_sweep_df.sort_values("Threshold")
    ax.plot(sw["Threshold"], sw["Precision_Positive"], label="Precision+", lw=1.8, color="#2b5c8f")
    ax.plot(sw["Threshold"], sw["Recall_Positive"], label="Recall+", lw=1.8, color="#55a868")
    ax.plot(sw["Threshold"], sw["F1_Positive"], label="F1+", lw=2.2, color="#c44e52")
    ax.plot(sw["Threshold"], sw["Accuracy"], label="Accuracy", lw=1.5, ls=":", color="#8c564b")
    ax.axvline(0.50, color="gray", ls="--", label="Reference Threshold = 0.50")
    ax.axvline(opt_threshold, color="#dd8452", ls="-.", label=f"Optimized F1+ Threshold = {opt_threshold:.4f}")
    ax.axvline(p_prior, color="black", ls=":", alpha=0.6, label=f"Train Prior = {p_prior:.4f}")
    ax.set_xlabel("Decision Threshold (score >= threshold)")
    ax.set_ylabel("Giá trị Metric")
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.05)
    ax.set_title("F08 — Đánh đổi Precision / Recall / F1 / Accuracy theo Threshold (Effective Validation)", fontweight="bold")
    ax.legend(loc="center right", fontsize=8)
    _save("F08", "f08_threshold_tradeoff.png", "Threshold Trade-off Baseline", "Effective Validation (n=11,560)")

    # F09 & F10: CV AP per fold + Prior vs Val Prevalence
    fig, ax = plt.subplots(figsize=(8.8, 4.6))
    fids = cv_fold_df["Fold_ID"].to_numpy()
    aps = cv_fold_df["Average_Precision"].to_numpy()
    mean_ap = float(np.mean(aps))
    std_ap = float(np.std(aps, ddof=1)) if len(aps) > 1 else 0.0
    ax.bar(fids, aps, width=0.5, color="#4c72b0", label="Fold Validation AP (= Validation Prevalence)")
    ax.axhline(mean_ap, color="#c44e52", ls="--", lw=1.8, label=f"Mean CV AP = {mean_ap:.6f} ± {std_ap:.6f}")
    for fid, apv, n_v in zip(fids, aps, cv_fold_df["Val_Effective_Count"]):
        ax.text(fid, apv + 0.004, f"{apv:.4f}\n(n={n_v:,})", ha="center", fontsize=8)
    ax.set_xticks(fids)
    ax.set_xticklabels([f"Fold {k}" for k in fids])
    ax.set_ylabel("Average Precision (AP)")
    ax.set_ylim(0, max(aps) + 0.045)
    ax.set_title("F09 — Average Precision của Dummy Classifier qua 5 Expanding CV Folds", fontweight="bold")
    ax.legend()
    _save("F09", "f09_cv_ap_per_fold.png", "CV AP qua 5 Fold", "Nominal Train 5-Fold Expanding CV")

    fig, ax = plt.subplots(figsize=(8.8, 4.6))
    x10 = np.arange(len(fids))
    ax.bar(x10 - 0.18, cv_fold_df["Train_Class_Prior"] * 100.0, width=0.35, label="Fold Train Class Prior (%)", color="#4c72b0")
    ax.bar(x10 + 0.18, cv_fold_df["Val_Positive_Rate"] * 100.0, width=0.35, label="Fold Val Positive Rate (%)", color="#dd8452")
    for i, (tp_r, vp_r) in enumerate(zip(cv_fold_df["Train_Class_Prior"], cv_fold_df["Val_Positive_Rate"])):
        ax.text(i - 0.18, tp_r * 100 + 0.3, f"{tp_r:.2%}", ha="center", fontsize=8)
        ax.text(i + 0.18, vp_r * 100 + 0.3, f"{vp_r:.2%}", ha="center", fontsize=8)
    ax.set_xticks(x10)
    ax.set_xticklabels([f"Fold {k}" for k in fids])
    ax.set_ylabel("Tỷ lệ lớp dương (%)")
    ax.set_ylim(0, max(cv_fold_df["Val_Positive_Rate"].max(), cv_fold_df["Train_Class_Prior"].max()) * 100 + 4)
    ax.set_title("F10 — So sánh Fold Train Prior vs Fold Validation Prevalence qua 5 Folds", fontweight="bold")
    ax.legend()
    _save("F10", "f10_cv_prior_vs_prevalence.png", "CV Prior vs Fold Val Prevalence", "Nominal Train 5-Fold Expanding CV")

    # F11: Metric Overview across Reference vs Optimized Threshold
    fig, ax = plt.subplots(figsize=(9.2, 4.8))
    m_keys = ["accuracy", "recall_positive", "f1_positive", "average_precision", "roc_auc"]
    m_lbls = ["Accuracy", "Recall+", "F1+", "Average Precision", "ROC-AUC"]
    v_ref = [eval_ref["summary"][k] for k in m_keys]
    v_opt = [eval_opt["summary"][k] for k in m_keys]
    x11 = np.arange(len(m_keys))
    ax.bar(x11 - 0.18, v_ref, width=0.35, label="Reference Threshold = 0.50", color="#4c72b0")
    ax.bar(x11 + 0.18, v_opt, width=0.35, label=f"Optimized F1+ Threshold = {opt_threshold:.4f}", color="#dd8452")
    for i, (vr, vo) in enumerate(zip(v_ref, v_opt)):
        ax.text(i - 0.18, vr + 0.02, f"{vr:.3f}", ha="center", fontsize=8)
        ax.text(i + 0.18, vo + 0.02, f"{vo:.3f}", ha="center", fontsize=8)
    ax.set_xticks(x11)
    ax.set_xticklabels(m_lbls)
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("Giá trị Metric")
    ax.set_title("F11 — Tổng quan Metric của Dummy Baseline theo hai giao thức Threshold (Effective Validation)", fontsize=10, fontweight="bold")
    ax.legend()
    _save("F11", "f11_baseline_metric_overview.png", "Tổng quan Metrics Baseline theo 2 Threshold", "Effective Validation (n=11,560)")

    # F12: Baseline Error Distribution (TN/FP/FN/TP)
    fig, ax = plt.subplots(figsize=(8.8, 4.6))
    err_lbls = ["TN (Đúng âm)", "FP (Cảnh báo nhầm)", "FN (Bỏ sót rủi ro)", "TP (Đúng dương)"]
    c_ref = [eval_ref["summary"]["tn"], eval_ref["summary"]["fp"], eval_ref["summary"]["fn"], eval_ref["summary"]["tp"]]
    c_opt = [eval_opt["summary"]["tn"], eval_opt["summary"]["fp"], eval_opt["summary"]["fn"], eval_opt["summary"]["tp"]]
    x12 = np.arange(4)
    ax.bar(x12 - 0.18, c_ref, width=0.35, label="Threshold = 0.50 (Toàn bộ dự đoán 0)", color="#4c72b0")
    ax.bar(x12 + 0.18, c_opt, width=0.35, label=f"Threshold = {opt_threshold:.4f} (Toàn bộ dự đoán 1)", color="#c44e52")
    for i, (cr, co) in enumerate(zip(c_ref, c_opt)):
        ax.text(i - 0.18, cr + 150, f"{cr:,}", ha="center", fontsize=8)
        ax.text(i + 0.18, co + 150, f"{co:,}", ha="center", fontsize=8)
    ax.set_xticks(x12)
    ax.set_xticklabels(err_lbls)
    ax.set_ylim(0, len(y_val) + 1200)
    ax.set_ylabel("Số đơn hàng")
    ax.set_title("F12 — Phân bố lỗi TN/FP/FN/TP minh họa tính bất lực phân biệt rủi ro của Baseline", fontsize=10, fontweight="bold")
    ax.legend()
    _save("F12", "f12_baseline_error_distribution.png", "Phân bố lỗi Baseline", "Effective Validation (n=11,560)")

    man_df = pd.DataFrame(manifest_rows)
    man_df.to_csv(fig_dir / "figure_manifest.csv", index=False, encoding="utf-8")
    return man_df
