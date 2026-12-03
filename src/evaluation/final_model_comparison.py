"""Final Test Visualization Suite (Groups A-F, 300 DPI Vietnamese) & Figure Manifest (TASK 08.14 / W48)."""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.data_ingestion.inventory import compute_sha256
from src.evaluation.probability_evaluation import (
    build_calibration_data,
    build_precision_recall_curve,
    build_roc_curve,
)
from src.utils.paths import resolve_project_path


def _plot_confusion_grid(cm_df: pd.DataFrame, fs: str, out_path) -> None:
    """Render 2x4 confusion matrices (Ref 0.50 vs Opt F1+) on Nominal Test for Feature Set A or B."""
    fams = ["logistic_regression", "decision_tree", "random_forest", "lightgbm"]
    sub = cm_df[(cm_df["Feature_Set"] == fs) & (cm_df["Training_Stage"] == "AFTER_TUNING")].copy()
    fig, axes = plt.subplots(2, 4, figsize=(15.5, 7.2))
    for i, fam in enumerate(fams):
        r_ref = sub[(sub["Model_Family"] == fam) & (sub["Threshold_Protocol"] == "reference_0.50")].iloc[0]
        r_opt = sub[(sub["Model_Family"] == fam) & (sub["Threshold_Protocol"] == "opt_f1_positive")].iloc[0]
        for j, (row, tag) in enumerate([(r_ref, "@0.50"), (r_opt, f"@Opt={float(r_opt['Threshold']):.3f}")]):
            ax = axes[j, i]
            mat = np.array([[int(row["TN"]), int(row["FP"])], [int(row["FN"]), int(row["TP"])]])
            ax.imshow(mat, cmap="Blues")
            for rr in range(2):
                for cc in range(2):
                    ax.text(
                        cc,
                        rr,
                        f"{mat[rr, cc]:,}",
                        ha="center",
                        va="center",
                        color="white" if mat[rr, cc] > mat.max() * 0.5 else "black",
                        fontsize=8.5,
                        fontweight="bold",
                    )
            ax.set_xticks([0, 1])
            ax.set_yticks([0, 1])
            ax.set_xticklabels(["Pred 0", "Pred 1"], fontsize=7.5)
            ax.set_yticklabels(["True 0", "True 1"], fontsize=7.5)
            main_mark = " ★" if bool(row["Is_Locked_Main_Model"]) else ""
            ax.set_title(
                f"{fam} ({fs}){main_mark} {tag}\nAlert={float(row['Alert_Rate']):.1%} | F1+={float(row['F1_Pos']):.3f}",
                fontsize=8.2,
            )
    fig.suptitle(
        f"Nhóm C — Confusion Matrices trên Nominal Test (n=14,171) — Feature Set {fs} (After-Tuning)",
        fontweight="bold",
        y=1.01,
    )
    plt.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def generate_final_evaluation_figures() -> pd.DataFrame:
    """Render all 300 DPI Vietnamese evaluation figures (Groups A-F) for TASK 08."""
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial"]
    plt.rcParams["axes.unicode_minus"] = False

    met_dir = resolve_project_path("artifacts/metrics/final_evaluation")
    pred_dir = resolve_project_path("artifacts/predictions/final_evaluation")
    fig_dir = resolve_project_path("artifacts/figures/final_evaluation")
    fig_dir.mkdir(parents=True, exist_ok=True)

    off17 = pd.read_csv(met_dir / "test_official_17_states_metrics.csv")
    opt17 = off17[off17["Threshold_Protocol"] == "opt_f1_positive"].sort_values("Test_AP", ascending=True).reset_index(drop=True)
    ref17 = off17[off17["Threshold_Protocol"] == "reference_0.50"].copy()
    cm_df = pd.read_csv(met_dir / "test_confusion_matrices.csv")
    ba_df = pd.read_csv(met_dir / "test_before_after_tuning.csv")
    abl_df = pd.read_csv(met_dir / "test_controlled_ablation_summary.csv")
    abl_val_df = pd.read_csv(met_dir / "controlled_ablation_validation_summary.csv")
    gen_df = pd.read_csv(met_dir / "train_cv_val_test_generalization.csv")
    cal_bins = pd.read_csv(met_dir / "main_model_test_calibration_bins.csv")
    monthly_df = pd.read_csv(met_dir / "main_model_monthly_test_stability.csv")
    drift_df = pd.read_csv(met_dir / "target_prevalence_and_score_drift.csv")

    manifest_rows = []

    def _save(fig_id: str, fname: str, title: str, scope: str, group: str) -> None:
        out_p = fig_dir / fname
        plt.tight_layout()
        plt.savefig(out_p, dpi=300, bbox_inches="tight")
        plt.close()
        manifest_rows.append(
            {
                "Figure_ID": fig_id,
                "Group": group,
                "File_Name": fname,
                "Relative_Path": f"artifacts/figures/final_evaluation/{fname}",
                "Title": title,
                "Population_Scope": scope,
                "DPI": 300,
                "Size_Bytes": int(out_p.stat().st_size),
                "SHA256": compute_sha256(out_p),
            }
        )

    # F01: Group A - All 17 Official States Descriptive Test AP Ranking
    fig, ax = plt.subplots(figsize=(11.5, 6.8))
    labels = [
        f"{r['Model_Family']} ({r['Feature_Set']}, {r['Training_Stage']})" + (" ★ MAIN" if bool(r["Is_Locked_Main_Model"]) else "")
        for _, r in opt17.iterrows()
    ]
    colors = [
        "#c44e52" if bool(r["Is_Locked_Main_Model"]) else ("#7f7f7f" if r["Model_ID"] == "dummy_prior" else ("#4c72b0" if r["Training_Stage"] == "AFTER_TUNING" else "#9ecae1"))
        for _, r in opt17.iterrows()
    ]
    bars = ax.barh(labels, opt17["Test_AP"], color=colors)
    dummy_ap = float(opt17.loc[opt17["Model_ID"] == "dummy_prior", "Test_AP"].iloc[0])
    ax.axvline(dummy_ap, color="#333333", ls="--", lw=1.2, label=f"Dummy Baseline / Test Prevalence ({dummy_ap:.4f})")
    for b, val in zip(bars, opt17["Test_AP"]):
        ax.text(val + 0.002, b.get_y() + b.get_height() / 2, f"{val:.4f}", va="center", fontsize=8)
    ax.set_xlabel("Average Precision (PR-AUC)")
    ax.set_xlim(0, float(opt17["Test_AP"].max()) * 1.18)
    ax.set_title("Nhóm A — Xếp hạng mô tả 17 trạng thái trên Nominal Test (n=14,171 | DESCRIPTIVE ONLY)", fontweight="bold")
    ax.legend(loc="lower right")
    _save("F01", "fig01_groupA_test_ap_ranking_17_states.png", "Xếp hạng mô tả Test AP 17 trạng thái", "Nominal Test (14,171)", "A_Test_Ranking")

    # F02: Group A - After-Tuning ROC-AUC, Brier Score & Test Prevalence vs Val Comparison (Set A + B)
    after_opt = opt17[opt17["Training_Stage"] == "AFTER_TUNING"].copy()
    after_opt["Short_Label"] = [f"{r['Model_Family'][:4]}({r['Feature_Set']})" for _, r in after_opt.iterrows()]
    fig, axes = plt.subplots(1, 3, figsize=(15.0, 4.8))
    x = np.arange(len(after_opt))
    axes[0].bar(x, after_opt["Test_AP"], color=["#c44e52" if m else "#4c72b0" for m in after_opt["Is_Locked_Main_Model"]])
    axes[0].axhline(dummy_ap, color="#333333", ls="--", label=f"Dummy ({dummy_ap:.4f})")
    axes[0].set_xticks(x); axes[0].set_xticklabels(after_opt["Short_Label"], rotation=40, ha="right", fontsize=8)
    axes[0].set_title("Test Average Precision (After-Tuning)"); axes[0].legend(fontsize=8)

    axes[1].bar(x, after_opt["Test_ROC_AUC"], color="#55a868")
    axes[1].axhline(0.50, color="#c44e52", ls="--", label="Dummy (0.5000)")
    axes[1].set_xticks(x); axes[1].set_xticklabels(after_opt["Short_Label"], rotation=40, ha="right", fontsize=8)
    axes[1].set_ylim(0.45, max(float(after_opt["Test_ROC_AUC"].max()) + 0.05, 0.70))
    axes[1].set_title("Test ROC-AUC (After-Tuning)"); axes[1].legend(fontsize=8)

    d_brier = float(opt17.loc[opt17["Model_ID"] == "dummy_prior", "Test_Brier_Score"].iloc[0])
    axes[2].bar(x, after_opt["Test_Brier_Score"], color="#8172b3")
    axes[2].axhline(d_brier, color="#c44e52", ls="--", label=f"Dummy ({d_brier:.4f})")
    axes[2].set_xticks(x); axes[2].set_xticklabels(after_opt["Short_Label"], rotation=40, ha="right", fontsize=8)
    axes[2].set_title("Test Brier Score (Thấp hơn = Tốt hơn)"); axes[2].legend(fontsize=8)
    _save("F02", "fig02_groupA_test_roc_brier_after_tuning.png", "Test AP, ROC-AUC và Brier After-Tuning (Set A & B)", "Nominal Test (14,171)", "A_Test_Ranking")

    # F03: Group A - Threshold Comparison (0.50 vs Locked Opt F1+) on Test (Set A & B)
    after_ref = ref17[ref17["Training_Stage"] == "AFTER_TUNING"].set_index("Model_ID").loc[after_opt["Model_ID"]].reset_index()
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 4.8))
    w = 0.25
    axes[0].bar(x - w, after_opt["Test_Precision_Pos"], width=w, label="Precision+ (@Opt)")
    axes[0].bar(x, after_opt["Test_Recall_Pos"], width=w, label="Recall+ (@Opt)")
    axes[0].bar(x + w, after_opt["Test_F1_Pos"], width=w, label="F1+ (@Opt)")
    axes[0].set_xticks(x); axes[0].set_xticklabels(after_opt["Short_Label"], rotation=40, ha="right", fontsize=8)
    axes[0].set_title("Precision+ / Recall+ / F1+ tại Locked Opt Threshold"); axes[0].legend(fontsize=8)

    axes[1].bar(x - 0.18, after_ref["Test_F1_Pos"], width=0.35, label="F1+ (@0.50)", color="#9ecae1")
    axes[1].bar(x + 0.18, after_opt["Test_F1_Pos"], width=0.35, label="F1+ (@Locked Opt)", color="#2b5c8f")
    axes[1].set_xticks(x); axes[1].set_xticklabels(after_opt["Short_Label"], rotation=40, ha="right", fontsize=8)
    axes[1].set_title("Ảnh hưởng Threshold: Ref 0.50 vs Locked Opt trên Test"); axes[1].legend(fontsize=8)
    _save("F03", "fig03_groupA_test_threshold_metrics_ab.png", "Chỉ số phân loại theo ngưỡng 0.50 vs Opt trên Test", "Nominal Test (14,171)", "A_Test_Ranking")

    # F04: Group B - ROC & PR Curve Overlays on Nominal Test (Dummy + 8 After-Tuning A & B)
    fig, axes = plt.subplots(1, 2, figsize=(14.0, 5.6))
    axes[0].plot([0, 1], [0, 1], "k--", lw=1.2, label="Dummy (ROC-AUC = 0.5000)")
    axes[1].axhline(dummy_ap, color="k", ls="--", lw=1.2, label=f"Dummy (AP = {dummy_ap:.4f})")
    for _, row in after_opt.sort_values("Test_AP", ascending=False).iterrows():
        p_df = pd.read_parquet(pred_dir / f"{row['Model_ID']}_test_predictions.parquet")
        yt_v = p_df["y_true"].to_numpy()
        ys_v = p_df["Y_Score"].to_numpy()
        roc_c = build_roc_curve(yt_v, ys_v)
        pr_c = build_precision_recall_curve(yt_v, ys_v)
        lw = 2.4 if bool(row["Is_Locked_Main_Model"]) else 1.3
        tag = f"{row['Short_Label']} ★" if bool(row["Is_Locked_Main_Model"]) else row["Short_Label"]
        axes[0].plot(roc_c["fpr"], roc_c["tpr"], lw=lw, label=f"{tag} ({row['Test_ROC_AUC']:.4f})")
        axes[1].plot(pr_c["recall"], pr_c["precision"], lw=lw, label=f"{tag} ({row['Test_AP']:.4f})")
    axes[0].set_title("Nhóm B — ROC Curve trên Nominal Test (n=14,171)", fontweight="bold")
    axes[0].set_xlabel("FPR"); axes[0].set_ylabel("TPR (Recall+)"); axes[0].legend(fontsize=7.5, loc="lower right")
    axes[1].set_title("Nhóm B — Precision–Recall Curve trên Nominal Test", fontweight="bold")
    axes[1].set_xlabel("Recall+"); axes[1].set_ylabel("Precision+"); axes[1].legend(fontsize=7.5, loc="upper right")
    _save("F04", "fig04_groupB_test_roc_pr_curves_overlay.png", "ROC và PR Curve Overlay trên Test", "Nominal Test (14,171)", "B_ROC_PR_Curves")

    # F05a & F05b: Group C - Complete Set A and Set B Confusion Matrices on Test (W48)
    for fs_code, fig_id in [("A", "F05a"), ("B", "F05b")]:
        fname = f"fig05_groupC_test_confusion_matrices_set{fs_code}.png"
        out_p = fig_dir / fname
        _plot_confusion_grid(cm_df, fs_code, out_p)
        manifest_rows.append(
            {
                "Figure_ID": fig_id,
                "Group": "C_Confusion_Matrices",
                "File_Name": fname,
                "Relative_Path": f"artifacts/figures/final_evaluation/{fname}",
                "Title": f"Confusion Matrices Test Set {fs_code} (Ref 0.50 vs Opt F1+)",
                "Population_Scope": "Nominal Test (14,171)",
                "DPI": 300,
                "Size_Bytes": int(out_p.stat().st_size),
                "SHA256": compute_sha256(out_p),
            }
        )

    # F05c: Main Model Descriptive Threshold Sensitivity Curve on Frozen Test (NO RETUNE)
    main_pred = pd.read_parquet(pred_dir / "random_forest_a_after_tuning_test_predictions.parquet")
    yt_m = main_pred["y_true"].to_numpy()
    ys_m = main_pred["Y_Score"].to_numpy()
    locked_thr = 0.1547673640213468
    thrs = np.linspace(0.05, 0.55, 51)
    precs, recs, f1s, alerts = [], [], [], []
    for t in thrs:
        yp_t = (ys_m >= t).astype(int)
        tp = int(np.sum((yt_m == 1) & (yp_t == 1)))
        fp = int(np.sum((yt_m == 0) & (yp_t == 1)))
        fn = int(np.sum((yt_m == 1) & (yp_t == 0)))
        precs.append(tp / (tp + fp) if (tp + fp) > 0 else np.nan)
        recs.append(tp / (tp + fn) if (tp + fn) > 0 else 0.0)
        f1s.append((2 * tp) / (2 * tp + fp + fn) if (2 * tp + fp + fn) > 0 else 0.0)
        alerts.append(float(yp_t.mean()))
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.plot(thrs, recs, label="Recall+", lw=2)
    ax.plot(thrs, precs, label="Precision+", lw=2)
    ax.plot(thrs, f1s, label="F1+", lw=2.2)
    ax.plot(thrs, alerts, ls=":", lw=1.8, label="Alert Rate")
    ax.axvline(locked_thr, color="#c44e52", ls="--", lw=1.8, label=f"Locked Pre-Test Threshold = {locked_thr:.4f}")
    ax.axvline(0.50, color="#555555", ls="-.", lw=1.3, label="Reference = 0.50")
    ax.set_xlabel("Threshold"); ax.set_ylabel("Metric / Rate")
    ax.set_title("Nhóm C — Độ nhạy ngưỡng mô tả của Main Model trên Test (KHÔNG hiệu chỉnh lại)", fontweight="bold")
    ax.legend(fontsize=8)
    _save("F05c", "fig05c_groupC_main_model_threshold_sensitivity.png", "Độ nhạy ngưỡng mô tả Main Model trên Test", "Nominal Test (14,171)", "C_Confusion_Matrices")

    # F06 & F07: Group D - Before vs After Tuning on Test & Train->CV->Val->Test Trajectory
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    xb = np.arange(len(ba_df))
    ax.bar(xb - 0.18, ba_df["Before_Test_AP"], width=0.35, label="Before Tuning (Test AP)", color="#9ecae1")
    ax.bar(xb + 0.18, ba_df["After_Test_AP"], width=0.35, label="After Tuning (Test AP)", color="#2b5c8f")
    ax.set_xticks(xb); ax.set_xticklabels([f"{r['Model_Family'][:4]}({r['Feature_Set']})" for _, r in ba_df.iterrows()], rotation=35, ha="right")
    ax.set_ylabel("Test Average Precision"); ax.set_title("Nhóm D — Before vs After Tuning trên Nominal Test (8 cặp)", fontweight="bold")
    ax.legend()
    _save("F06", "fig06_groupD_test_before_vs_after_tuning.png", "Before vs After Tuning Test AP", "Nominal Test (14,171)", "D_Generalization_Trajectory")

    gen_after = gen_df[gen_df["Training_Stage"].isin(["AFTER_TUNING", "BASELINE"])].copy()
    fig, ax = plt.subplots(figsize=(11.5, 5.2))
    stages = ["Train_AP", "CV_Mean_AP", "Val_AP", "Test_AP"]
    for _, row in gen_after.iterrows():
        lbl = f"{row['Model_Family'][:4]}({row['Feature_Set']})" if row["Model_ID"] != "dummy_prior" else "Dummy"
        lw = 2.8 if bool(row["Is_Locked_Main_Model"]) else 1.4
        ls = "--" if row["Model_ID"] == "dummy_prior" else "-"
        ax.plot(["Effective Train", "5-Fold CV", "Effective Val", "Nominal Test"], [row[s] for s in stages], marker="o", lw=lw, ls=ls, label=lbl)
    ax.set_ylabel("Average Precision (AP)"); ax.set_title("Nhóm D — Quỹ đạo tổng quát hóa: Train → CV → Validation → Test", fontweight="bold")
    ax.legend(ncol=2, fontsize=8)
    _save("F07", "fig07_groupD_train_cv_val_test_generalization.png", "Quỹ đạo tổng quát hóa Train-CV-Val-Test", "Train / CV / Val / Test", "D_Generalization_Trajectory")

    # F08: Group E - Controlled Ablation A -> B1 -> B2 -> B3 (Val vs Test)
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    xa = np.arange(len(abl_df))
    ax.bar(xa - 0.18, abl_val_df["Val_AP"], width=0.35, label="Effective Validation (11,560)", color="#8c96c6")
    ax.bar(xa + 0.18, abl_df["Test_AP"], width=0.35, label="Nominal Test (14,171)", color="#c44e52")
    ax.set_xticks(xa)
    ax.set_xticklabels([f"{r['Ablation_Variant']} ({r['Feature_Count']} feat)" for _, r in abl_df.iterrows()])
    ax.set_ylabel("Average Precision (AP)")
    ax.set_title("Nhóm E — EXP-PROP-02 Controlled Ablation (A / B1 / B2 / B3) trên Validation vs Test", fontweight="bold")
    ax.legend()
    _save("F08", "fig08_groupE_controlled_ablation_ab1b2b3.png", "Controlled Ablation A/B1/B2/B3 Val vs Test", "Val & Test", "E_Controlled_Ablation")

    # F09 & F10: Group F - Calibration Reliability & Score Drift + Monthly Test Stability
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.8))
    axes[0].plot([0, 1], [0, 1], "k--", lw=1.2, label="Perfect Calibration")
    valid_bins = cal_bins[cal_bins["Sample_Count"] > 0]
    axes[0].plot(valid_bins["Mean_Predicted_Prob"], valid_bins["Observed_Positive_Fraction"], marker="o", lw=2, color="#c44e52", label="Main Model (RF A)")
    axes[0].set_xlim(0, max(0.55, float(valid_bins["Mean_Predicted_Prob"].max()) + 0.05))
    axes[0].set_ylim(0, max(0.55, float(valid_bins["Observed_Positive_Fraction"].max()) + 0.05))
    axes[0].set_xlabel("Mean Predicted Probability"); axes[0].set_ylabel("Fraction Positives")
    axes[0].set_title("Reliability Diagram Main Model trên Test"); axes[0].legend()

    val_pred_main = pd.read_parquet(resolve_project_path("artifacts/predictions/trained/random_forest_a_after_tuning_val_predictions.parquet"))
    psi_main = float(drift_df.loc[drift_df["Model_ID"] == "random_forest_a_after_tuning", "Score_PSI_Val_to_Test"].iloc[0])
    axes[1].hist(val_pred_main["Y_Score"], bins=30, density=True, alpha=0.5, label="Effective Val", color="#4c72b0")
    axes[1].hist(ys_m, bins=30, density=True, alpha=0.5, label="Nominal Test", color="#c44e52")
    axes[1].axvline(locked_thr, color="#111111", ls="--", label=f"Threshold ({locked_thr:.4f})")
    axes[1].set_title(f"Phân phối điểm rủi ro Main Model (PSI Val→Test = {psi_main:.4f})")
    axes[1].set_xlabel("Predicted Probability"); axes[1].legend()
    _save("F09", "fig09_groupF_main_model_calibration_and_drift.png", "Calibration và Score Drift Main Model (Val vs Test)", "Validation & Test", "F_Calibration_Stability")

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.6))
    xm = np.arange(len(monthly_df))
    axes[0].plot(xm, monthly_df["Prevalence"], marker="o", label="Actual Positive Rate", color="#333333")
    axes[0].plot(xm, monthly_df["Mean_Score"], marker="s", label="Mean Pred Probability", color="#4c72b0")
    axes[0].plot(xm, monthly_df["Alert_Rate_OptF1"], marker="^", label="Alert Rate (@Opt)", color="#c44e52")
    axes[0].set_xticks(xm); axes[0].set_xticklabels(monthly_df["Year_Month"], rotation=25)
    axes[0].set_title("Tỷ lệ thực tế, Mean Score & Alert Rate theo tháng Test"); axes[0].legend(fontsize=8)

    axes[1].plot(xm, monthly_df["AP"], marker="o", lw=2, label="AP", color="#c44e52")
    axes[1].plot(xm, monthly_df["ROC_AUC"], marker="s", lw=1.8, label="ROC-AUC", color="#55a868")
    axes[1].plot(xm, monthly_df["F1_OptF1"], marker="^", lw=1.8, label="F1+ (@Opt)", color="#2b5c8f")
    axes[1].set_xticks(xm); axes[1].set_xticklabels(monthly_df["Year_Month"], rotation=25)
    axes[1].set_title("Độ ổn định AP / ROC-AUC / F1+ của Main Model theo tháng Test"); axes[1].legend(fontsize=8)
    _save("F10", "fig10_groupF_monthly_test_stability.png", "Độ ổn định Main Model theo tháng trên Test", "Nominal Test Months", "F_Calibration_Stability")

    man_df = pd.DataFrame(manifest_rows)
    man_df.to_csv(fig_dir / "figure_manifest.csv", index=False, encoding="utf-8")
    return man_df
