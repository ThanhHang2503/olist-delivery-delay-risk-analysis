"""Advanced Analysis 300-DPI Vietnamese Visualization Suite (Groups A-H) (TASK 09.22)."""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.data_ingestion.inventory import compute_sha256
from src.evaluation.frozen_prediction_loader import load_verified_error_population
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def generate_advanced_analysis_figures() -> pd.DataFrame:
    """Render 300 DPI Vietnamese PNG figures covering Groups A-H and emit figure_manifest.csv."""
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial"]
    plt.rcParams["axes.unicode_minus"] = False

    adv_cfg = load_yaml_config("configs/advanced_analysis_config.yaml")["advanced_analysis"]
    thr = float(adv_cfg["locked_threshold"])

    fig_dir = resolve_project_path("artifacts/figures/advanced_analysis")
    fig_dir.mkdir(parents=True, exist_ok=True)
    rows = []

    def _save(fid: str, grp: str, fname: str, title: str, scope: str, src: str) -> None:
        out_p = fig_dir / fname
        plt.tight_layout()
        plt.savefig(out_p, dpi=300, bbox_inches="tight")
        plt.close()
        rows.append(
            {
                "Figure_ID": fid,
                "Group": grp,
                "File_Name": fname,
                "Relative_Path": f"artifacts/figures/advanced_analysis/{fname}",
                "Title": title,
                "Population_Scope": scope,
                "Artifact_Source": src,
                "DPI": 300,
                "Size_Bytes": int(out_p.stat().st_size),
                "SHA256": compute_sha256(out_p),
            }
        )

    err_df = load_verified_error_population()
    seg_df = pd.read_csv(resolve_project_path("artifacts/error_analysis/advanced/segment_error_metrics.csv"))
    thr_t = pd.read_csv(resolve_project_path("artifacts/sensitivity/threshold_sensitivity_test.csv"))
    cap_df = pd.read_csv(resolve_project_path("artifacts/sensitivity/capacity_sensitivity.csv"))
    cost_cmp = pd.read_csv(resolve_project_path("artifacts/business/cost_analysis/business_cost_comparison.csv"))
    monthly_df = pd.read_csv(resolve_project_path("artifacts/drift/monthly_performance_diagnostics.csv"))
    num_drift = pd.read_csv(resolve_project_path("artifacts/drift/numerical_feature_drift.csv"))
    cal_shift = pd.read_csv(resolve_project_path("artifacts/drift/calibration_shift_analysis.csv"))
    abl_pe = pd.read_csv(resolve_project_path("artifacts/experiments/exp_prop_02/controlled_ablation_point_estimates.csv"))
    boot_reps = pd.read_parquet(resolve_project_path("artifacts/experiments/exp_prop_02/bootstrap_replicates.parquet"))
    ci_df = pd.read_csv(resolve_project_path("artifacts/experiments/exp_prop_02/bootstrap_ci_summary.csv"))
    cs_df = pd.read_csv(resolve_project_path("artifacts/experiments/exp_prop_02/cold_start_segment_metrics.csv"))
    hist_pol = pd.read_csv(resolve_project_path("artifacts/sensitivity/history_policy_sensitivity.csv"))
    snap_df = pd.read_csv(resolve_project_path("artifacts/sensitivity/snapshot_sensitivity_results.csv"))
    wi_df = pd.read_csv(resolve_project_path("artifacts/whatif/whatif_score_change_summary.csv"))

    # A01: Group A - TP/FP/FN/TN Score Distributions & Margin
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.8))
    order_et = ["TP", "FP", "FN", "TN"]
    data_et = [err_df.loc[err_df["Error_Type_OptF1"] == e, "Y_Score_Main"].to_numpy() for e in order_et]
    bp = axes[0].boxplot(data_et, tick_labels=order_et, patch_artist=True)
    for patch, c in zip(bp["boxes"], ["#2ca02c", "#ff7f0e", "#d62728", "#4c72b0"]):
        patch.set_facecolor(c)
        patch.set_alpha(0.7)
    axes[0].axhline(thr, color="#111111", ls="--", label=f"Locked Thr ({thr:.4f})")
    axes[0].set_title("Phân phối Score theo nhóm TP / FP / FN / TN (Test, n=14,171)")
    axes[0].set_ylabel("Predicted Risk Score"); axes[0].legend()

    counts = [len(d) for d in data_et]
    axes[1].bar(order_et, counts, color=["#2ca02c", "#ff7f0e", "#d62728", "#4c72b0"])
    for i, cnt in enumerate(counts):
        axes[1].text(i, cnt + 150, f"{cnt:,}\n({cnt/14171:.1%})", ha="center", fontsize=8.5)
    axes[1].set_ylim(0, max(counts) * 1.16)
    axes[1].set_title("Quy mô các nhóm lỗi @ Threshold khóa 0.1548")
    axes[1].set_ylabel("Số đơn hàng (order_id)")
    _save("A01", "A_Error_Analysis", "figA01_error_population_and_scores.png", "Nhóm A — Phân phối Score & Số lượng TP/FP/FN/TN", "Nominal Test (14,171)", "main_model_test_error_population.parquet")

    # B01: Group B - Geography, Distance & Retrospective Delay Bands Error Rates
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.2))
    st_sub = seg_df[(seg_df["Segment_Type"] == "Geography_Customer_State") & (seg_df["Meets_Min_N30"] == True)].sort_values("FN", ascending=False).head(10)
    x_s = np.arange(len(st_sub))
    axes[0].bar(x_s - 0.18, st_sub["FNR"], width=0.35, label="FNR (Miss Rate)", color="#d62728")
    axes[0].bar(x_s + 0.18, st_sub["FPR"], width=0.35, label="FPR (False Alarm Rate)", color="#ff7f0e")
    axes[0].set_xticks(x_s); axes[0].set_xticklabels(st_sub["Segment_Label"], rotation=25)
    axes[0].set_title("FNR & FPR theo Top 10 Bang (n>=30)"); axes[0].set_ylabel("Rate"); axes[0].legend()

    del_sub = seg_df[(seg_df["Segment_Type"] == "Post_Outcome_Delay_Severity_Retrospective") & (seg_df["Meets_Min_N30"] == True)]
    x_d = np.arange(len(del_sub))
    axes[1].bar(x_d, del_sub["FN_Contribution"], color="#8c564b")
    axes[1].set_xticks(x_d); axes[1].set_xticklabels(del_sub["Segment_Label"], rotation=30, ha="right", fontsize=8)
    axes[1].set_title("Đóng góp FN tuyệt đối theo nhóm Độ trễ hậu nghiệm (Post-Outcome)"); axes[1].set_ylabel("Share of Total FN (n=984)")
    _save("B01", "B_Segment_Analysis", "figB01_segment_error_rates_and_delay_fn.png", "Nhóm B — FNR/FPR theo Bang & Đóng góp FN theo Độ trễ hậu nghiệm", "Nominal Test (14,171)", "segment_error_metrics.csv")

    # C01: Group C - Threshold Trade-off & Capacity Lift@K
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.8))
    sw = thr_t[(thr_t["Threshold"] >= 0.05) & (thr_t["Threshold"] <= 0.55)]
    axes[0].plot(sw["Threshold"], sw["Recall_Pos"], lw=2, label="Recall+")
    axes[0].plot(sw["Threshold"], sw["Precision_Pos"], lw=2, label="Precision+")
    axes[0].plot(sw["Threshold"], sw["F1_Pos"], lw=2.2, label="F1+")
    axes[0].plot(sw["Threshold"], sw["Alert_Rate"], ls=":", lw=1.8, label="Alert Rate")
    axes[0].axvline(thr, color="#d62728", ls="--", label=f"Locked ({thr:.4f})")
    axes[0].set_title("Đánh đổi Threshold (ANALYSIS ONLY, KHÔNG chọn lại)"); axes[0].set_xlabel("Threshold"); axes[0].legend(fontsize=8)

    axes[1].bar([f"{r:.0%}" for r in cap_df["Capacity_Rate"]], cap_df["Lift_At_K"], color="#4c72b0")
    axes[1].axhline(1.0, color="#333333", ls="--", label="Random Baseline (Lift=1.0)")
    axes[1].set_title("Lift@K theo Mức Năng lực Top-K (POST_HOC_EXPLORATORY)"); axes[1].set_ylabel("Lift Ratio"); axes[1].legend()
    _save("C01", "C_Threshold_Capacity", "figC01_threshold_tradeoff_and_capacity_lift.png", "Nhóm C — Threshold Sensitivity & Lift@K", "Nominal Test (14,171)", "threshold_sensitivity_test.csv; capacity_sensitivity.csv")

    # D01: Group D - Assumed Business Cost Curves & Break-Even (DEC-045)
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.8))
    for pid, lbl, ls in [
        ("A_NO_ALERT", "No-Alert (FP=0, FN=1358)", "--"),
        ("C_RF_LOCKED_OPT", "Main Model @ 0.1548 (FP=1724, FN=984)", "-"),
        ("D_ALL_ALERT", "All-Alert (FP=12813, FN=0)", ":"),
    ]:
        sub_p = cost_cmp[cost_cmp["Policy_ID"] == pid].sort_values("Cost_Ratio_FN_Over_FP")
        axes[0].plot(sub_p["Cost_Ratio_FN_Over_FP"], sub_p["Total_Relative_Cost"], marker="o", ls=ls, lw=2, label=lbl)
    axes[0].set_xlabel("Giả định Tỷ lệ Cost_FN / Cost_FP (Relative Units)")
    axes[0].set_ylabel("Tổng chi phí tương đối giả định")
    axes[0].set_title("So sánh Chi phí Giả định theo Kịch bản (DEC-045)"); axes[0].legend(fontsize=8)

    r_grid = np.linspace(1.0, 15.0, 100)
    c_main = 1724 + 984 * r_grid
    c_no = 1358 * r_grid
    c_all = np.full_like(r_grid, 12813.0)
    axes[1].plot(r_grid, c_main, label="Main Model @ Locked", lw=2.2, color="#d62728")
    axes[1].plot(r_grid, c_no, label="No-Alert", ls="--", color="#333333")
    axes[1].plot(r_grid, c_all, label="All-Alert", ls=":", color="#4c72b0")
    axes[1].axvline(1724 / 374, color="#2ca02c", ls="-.", label=f"Hòa vốn vs No-Alert (r={1724/374:.2f})")
    axes[1].axvline(11089 / 984, color="#9467bd", ls="-.", label=f"Hòa vốn vs All-Alert (r={11089/984:.2f})")
    axes[1].set_title("Miền lợi thế Break-Even của Main Model (4.61 < r < 11.27)")
    axes[1].set_xlabel("Cost_FN / Cost_FP"); axes[1].legend(fontsize=7.5)
    _save("D01", "D_Business_Cost", "figD01_business_cost_and_breakeven.png", "Nhóm D — Chi phí giả định & Phân tích Hòa vốn (DEC-045)", "Nominal Test (14,171)", "business_cost_comparison.csv")

    # E01: Group E - Monthly AP/F1 Stability & Top Feature Drift (Val->Test PSI)
    fig, axes = plt.subplots(1, 2, figsize=(13.8, 4.8))
    m_only = monthly_df[monthly_df["Granularity"] == "Monthly"].sort_values("Period")
    xm = np.arange(len(m_only))
    axes[0].plot(xm, m_only["AP"], marker="o", lw=2.2, label="AP")
    axes[0].plot(xm, m_only["F1_Pos"], marker="s", lw=2, label="F1+ (@Locked)")
    axes[0].plot(xm, m_only["Positive_Prevalence"], marker="^", ls="--", label="Prevalence")
    axes[0].set_xticks(xm); axes[0].set_xticklabels([f"{p}\n(n={n})" for p, n in zip(m_only["Period"], m_only["N_Orders"])])
    axes[0].set_title("Ổn định theo Tháng Test (Tháng 06 chỉ tính từ 19/06)"); axes[0].legend(fontsize=8)

    top_psi = num_drift[num_drift["Pair"] == "Val_to_Test"].head(12).iloc[::-1]
    axes[1].barh(top_psi["Feature"], top_psi["PSI_Fixed_Ref_Bins"], color=["#d62728" if s == "Set_B_History_Only" else "#4c72b0" for s in top_psi["Feature_Set_Scope"]])
    axes[1].axvline(0.10, color="#ff7f0e", ls="--", label="0.10 Heuristic")
    axes[1].axvline(0.25, color="#d62728", ls="--", label="0.25 Heuristic")
    axes[1].set_title("Top 12 Feature PSI (Val -> Test; đỏ=Set B History)"); axes[1].legend(fontsize=8)
    _save("E01", "E_Temporal_Drift", "figE01_monthly_stability_and_feature_psi.png", "Nhóm E — Ổn định theo tháng & Feature PSI Val->Test", "Validation & Test", "monthly_performance_diagnostics.csv; numerical_feature_drift.csv")

    # F01: Group F - EXP-PROP-02 Bootstrap Distribution (B3 - A) & Forest Plot All Contrasts
    fig, axes = plt.subplots(1, 2, figsize=(14.0, 4.9))
    d_b3_a = boot_reps["Delta_B3_A"].to_numpy()
    prim_r = ci_df[ci_df["Contrast_ID"] == "B3_minus_A"].iloc[0]
    axes[0].hist(d_b3_a, bins=40, color="#4c72b0", alpha=0.75, edgecolor="white")
    axes[0].axvline(0.0, color="#111111", ls="--", lw=1.5, label="Zero line (0.000)")
    axes[0].axvline(0.005, color="#2ca02c", ls="-.", lw=1.8, label="Practical Threshold (+0.005)")
    axes[0].axvline(float(prim_r["Original_Point_Estimate"]), color="#d62728", lw=2, label=f"Point Est ({prim_r['Original_Point_Estimate']:.4f})")
    axes[0].axvline(float(prim_r["CI95_Lower"]), color="#d62728", ls=":", lw=1.5, label=f"95% CI [{prim_r['CI95_Lower']:.4f}, {prim_r['CI95_Upper']:.4f}]")
    axes[0].axvline(float(prim_r["CI95_Upper"]), color="#d62728", ls=":", lw=1.5)
    axes[0].set_title("EXP-PROP-02 Paired Day-Cluster Bootstrap (2,000 reps): ΔAP (B3 - A)")
    axes[0].set_xlabel("Delta AP = AP(B3) - AP(A)"); axes[0].legend(fontsize=7.5)

    ci_rev = ci_df.iloc[::-1].reset_index(drop=True)
    y_c = np.arange(len(ci_rev))
    pts = ci_rev["Original_Point_Estimate"].to_numpy()
    err_lo = pts - ci_rev["CI95_Lower"].to_numpy()
    err_hi = ci_rev["CI95_Upper"].to_numpy() - pts
    axes[1].errorbar(pts, y_c, xerr=[err_lo, err_hi], fmt="o", color="#d62728", ecolor="#333333", capsize=4)
    axes[1].axvline(0.0, color="#111111", ls="--", lw=1.3)
    axes[1].axvline(0.005, color="#2ca02c", ls="-.", lw=1.5, label="+0.005 Practical")
    axes[1].set_yticks(y_c); axes[1].set_yticklabels(ci_rev["Contrast_ID"])
    axes[1].set_title("Forest Plot 95% Percentile CI (Primary & Secondary Contrasts)")
    axes[1].set_xlabel("Delta AP"); axes[1].legend(fontsize=8)
    _save("F01", "F_Controlled_Ablation_Bootstrap", "figF01_exp02_bootstrap_dist_and_forest.png", "Nhóm F — Bootstrap ΔAP (B3-A) & Forest Plot 95% CI", "Nominal Test (70 ngày / 14,171 đơn)", "bootstrap_replicates.parquet; bootstrap_ci_summary.csv")

    # G01: Group G - Cold-Start / Thin-History Segment AP & Rolling vs Frozen History
    fig, axes = plt.subplots(1, 2, figsize=(14.0, 4.9))
    sub_cs = cs_df[cs_df["Dimension"].isin(["Seller_History", "Route_History"])].copy()
    xg = np.arange(len(sub_cs))
    axes[0].bar(xg - 0.18, sub_cs["AP_A"], width=0.35, label="Variant A (Base 66)", color="#4c72b0")
    axes[0].bar(xg + 0.18, sub_cs["AP_B3"], width=0.35, label="Variant B3 (Base+Hist 93)", color="#d62728")
    axes[0].set_xticks(xg); axes[0].set_xticklabels([f"{d[:6]}\n{s.split(' ')[0]}\n(n={n})" for d, s, n in zip(sub_cs["Dimension"], sub_cs["Segment_Label"], sub_cs["N_Orders"])], fontsize=7.5)
    axes[0].set_title("Cold-Start / Thin / Sufficient History: AP(A) vs AP(B3)"); axes[0].legend(fontsize=8)

    xh = np.arange(len(hist_pol))
    axes[1].bar(xh - 0.18, hist_pol["AP_Rolling"], width=0.35, label="Rolling As-of History", color="#2ca02c")
    axes[1].bar(xh + 0.18, hist_pol["AP_Frozen_History"], width=0.35, label="Frozen History (<=2018-06-19)", color="#9467bd")
    axes[1].set_xticks(xh); axes[1].set_xticklabels([f"Variant {v}" for v in hist_pol["Ablation_Variant"]])
    axes[1].set_title("Rolling vs Frozen History Sensitivity (Variant A bất biến)"); axes[1].legend(fontsize=8)
    _save("G01", "G_ColdStart_History", "figG01_coldstart_and_history_sensitivity.png", "Nhóm G — Cold-start / Thin-history & Rolling vs Frozen History", "Nominal Test (14,171)", "cold_start_segment_metrics.csv; history_policy_sensitivity.csv")

    # H01: Group H - Fixed-Model Snapshot Sensitivity & What-If Delta Score Summary
    fig, axes = plt.subplots(1, 2, figsize=(14.0, 4.9))
    axes[0].barh(snap_df["Scenario_ID"], snap_df["Alert_Flip_Rate"] * 100, color="#ff7f0e")
    axes[0].set_title("Snapshot Masking Sensitivity: Tỷ lệ Alert Flip (%) (FIXED MODEL)"); axes[0].set_xlabel("Alert Flip Rate (%)")

    wi_plot = wi_df[wi_df["Scenario_Kind"] != "Invalid_Guard"].sort_values("Mean_Delta_Score")
    axes[1].barh(wi_plot["Scenario_ID"], wi_plot["Mean_Delta_Score"], color="#4c72b0")
    axes[1].axvline(0.0, color="#111111", ls="--")
    axes[1].set_title("What-if T1 Scenarios (POST_HOC_EXPLORATORY): Mean Delta Score"); axes[1].set_xlabel("Mean Δ Score")
    _save("H01", "H_Snapshot_WhatIf", "figH01_snapshot_and_whatif_sensitivity.png", "Nhóm H — Snapshot Sensitivity & What-if Perturbation (Non-Causal)", "Nominal Test / 8 Case", "snapshot_sensitivity_results.csv; whatif_score_change_summary.csv")

    man_df = pd.DataFrame(rows)
    man_df.to_csv(fig_dir / "figure_manifest.csv", index=False, encoding="utf-8")
    return man_df
