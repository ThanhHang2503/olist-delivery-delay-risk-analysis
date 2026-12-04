"""300-DPI Vietnamese Explainability Visualization Suite (Groups A-G) (TASK 10.24)."""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.data_ingestion.inventory import compute_sha256
from src.explainability.explainability_config import load_task10_configs
from src.utils.paths import resolve_project_path


def generate_explainability_figures() -> pd.DataFrame:
    """Render 300-DPI Vietnamese PNG figures across Groups A-G directly from verified artifacts."""
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial"]
    plt.rcParams["axes.unicode_minus"] = False

    cfgs = load_task10_configs()
    fig_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["figures_dir"])
    fig_dir.mkdir(parents=True, exist_ok=True)
    glob_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["global_dir"])
    perm_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["permutation_dir"])
    comp_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["comparison_dir"])
    loc_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["local_dir"])
    stab_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["stability_dir"])
    wi_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["whatif_dir"])
    bus_dir = resolve_project_path("artifacts/business/advanced_insights")
    thr = float(cfgs["explainability"]["main_model"]["locked_threshold"])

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
                "Relative_Path": f"artifacts/figures/explainability/{fname}",
                "Title": title,
                "Population_Scope": scope,
                "Artifact_Source": src,
                "DPI": 300,
                "Size_Bytes": int(out_p.stat().st_size),
                "SHA256": compute_sha256(out_p),
            }
        )

    raw_imp = pd.read_csv(glob_dir / "global_shap_raw_importance.csv")
    trans_imp = pd.read_csv(glob_dir / "global_shap_transformed_importance.csv")
    grp_imp = pd.read_csv(glob_dir / "global_shap_group_importance.csv")
    dep_df = pd.read_parquet(glob_dir / "shap_dependence_data.parquet")

    # Group A01: Top 15 Raw Net SHAP vs Top 15 Transformed SHAP (Validation, n=1,000)
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.4))
    r_val = raw_imp[raw_imp["Population"] == "Effective_Validation"].head(15).iloc[::-1]
    axes[0].barh(r_val["Vietnamese_Label"], r_val["Net_Raw_Mean_Abs_SHAP"], color="#1f77b4", label="Net Raw Mean |SHAP|")
    axes[0].set_title("Nhóm A — Top 15 Đặc trưng Gốc (66 Raw Features)\nEffective Validation (n=1,000, Probability Space)")
    axes[0].set_xlabel("Mean(|SHAP|) (Đơn vị xác suất lớp 1)")

    t_val = trans_imp[trans_imp["Population"] == "Effective_Validation"].head(15).iloc[::-1]
    axes[1].barh(t_val["Transformed_Feature_Name"], t_val["Mean_Abs_SHAP"], color="#2ca02c")
    axes[1].set_title("Top 15 Đặc trưng Sau Biến đổi (563 Transformed)\nRF A (RAND_A_19, Non-Causal)")
    axes[1].set_xlabel("Mean(|SHAP|)")
    _save("A01", "A_Global_SHAP", "figA01_global_shap_raw_and_transformed.png", "Top 15 Raw & Transformed Global SHAP", "Effective Validation (1,000)", "global_shap_raw_importance.csv")

    # Group A02: Beeswarm (Top 12 Raw Features, Aggregated Signed SHAP) & Feature Group Importance (8 Groups)
    fig, axes = plt.subplots(1, 2, figsize=(14.8, 5.5))
    top12_names = raw_imp[raw_imp["Population"] == "Effective_Validation"].head(12)["Raw_Feature_Name"].tolist()[::-1]
    val_dep = dep_df[dep_df["Population"] == "Effective_Validation"]
    rng = np.random.default_rng(42)
    for yi, cname in enumerate(top12_names):
        sv = val_dep[f"shap__{cname}"].to_numpy()
        vraw = pd.to_numeric(val_dep[f"val__{cname}"], errors="coerce")
        if vraw.notna().sum() > 5 and vraw.nunique() > 1:
            q = vraw.rank(pct=True).fillna(0.5).to_numpy()
        else:
            q = np.full(len(sv), 0.5)
        jitter = rng.uniform(-0.22, 0.22, size=len(sv))
        axes[0].scatter(sv, np.full(len(sv), yi) + jitter, c=q, cmap="coolwarm", s=8, alpha=0.65)
    axes[0].axvline(0.0, color="#111111", ls="--", lw=1.0)
    axes[0].set_yticks(range(len(top12_names)))
    axes[0].set_yticklabels(top12_names, fontsize=8.5)
    axes[0].set_title("SHAP Beeswarm (Tổng hợp 66 Raw Features)\nĐỏ=Giá trị cao, Xanh=Giá trị thấp (Val n=1,000)")
    axes[0].set_xlabel("SHAP Contribution lên P(review_score <= 2)")

    g_val = grp_imp[grp_imp["Population"] == "Effective_Validation"].iloc[::-1]
    yg = np.arange(len(g_val))
    axes[1].barh(yg - 0.18, g_val["Net_Group_Mean_Abs_SHAP"], height=0.35, color="#1f77b4", label="Net Group Mean |Sum(SHAP)|")
    axes[1].barh(yg + 0.18, g_val["Gross_Transformed_Mean_Abs_SHAP"], height=0.35, color="#ff7f0e", label="Gross Sum(|Component SHAP|)")
    axes[1].set_yticks(yg); axes[1].set_yticklabels(g_val["Feature_Group"], fontsize=8.5)
    axes[1].set_title("Đóng góp SHAP theo 8 Nhóm Đặc trưng (Net vs Gross)")
    axes[1].set_xlabel("Mean |SHAP|"); axes[1].legend(fontsize=8)
    _save("A02", "A_Global_SHAP", "figA02_global_shap_beeswarm_and_groups.png", "SHAP Beeswarm & 8 Feature Group Importance", "Effective Validation (1,000)", "shap_dependence_data.parquet; global_shap_group_importance.csv")

    # Group B01: Dependence Plots for 6 Key Business Features
    dep_feats = [
        ("total_freight", "Tổng phí vận chuyển (BRL)", "primary_seller_distance_km"),
        ("primary_seller_distance_km", "Khoảng cách seller->khách (km)", "total_freight"),
        ("total_price", "Tổng tiền hàng (BRL)", "n_items"),
        ("n_items", "Số mặt hàng (n_items)", "is_multi_seller"),
        ("remaining_promised_delivery_time_at_t1_days", "Thời hạn hứa giao tại T1 (ngày)", "primary_seller_distance_km"),
        ("freight_ratio", "Tỷ lệ phí ship / giá hàng", "total_price"),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(15.0, 8.6))
    for ax, (feat, xlab, cfeat) in zip(axes.ravel(), dep_feats):
        if f"val__{feat}" not in val_dep.columns:
            continue
        xvals = pd.to_numeric(val_dep[f"val__{feat}"], errors="coerce").to_numpy()
        yvals = val_dep[f"shap__{feat}"].to_numpy()
        cvals = pd.to_numeric(val_dep[f"val__{cfeat}"], errors="coerce").rank(pct=True).fillna(0.5).to_numpy()
        hi = np.nanpercentile(xvals, 98) if np.isfinite(xvals).any() else 1.0
        mask = np.isfinite(xvals) & (xvals <= hi)
        ax.scatter(xvals[mask], yvals[mask], c=cvals[mask], cmap="viridis", s=10, alpha=0.6)
        ax.axhline(0.0, color="#111111", ls="--", lw=0.9)
        ax.set_title(f"{feat}\n(Màu={cfeat})", fontsize=9.5)
        ax.set_xlabel(xlab, fontsize=8.5); ax.set_ylabel("Raw SHAP (P lớp 1)", fontsize=8.5)
    fig.suptitle("Nhóm B — SHAP Dependence Plots (Validation n=1,000 | Mô tả Model Attribution, KHÔNG suy diễn nhân quả)", fontsize=11.5)
    _save("B01", "B_Dependence", "figB01_shap_dependence_top_features.png", "SHAP Dependence Top 6 Business Features", "Effective Validation (1,000)", "shap_dependence_data.parquet")

    # Group C01: 3-Method Comparison (SHAP vs Permutation AP vs RF Native) + Grouped Permutation
    comp_df = pd.read_csv(comp_dir / "importance_method_comparison.csv")
    c_val = comp_df[comp_df["Population"] == "Effective_Validation"].head(15).iloc[::-1]
    p_grp = pd.read_csv(perm_dir / "permutation_group_importance.csv")
    pg_val = p_grp[p_grp["Population"] == "Effective_Validation"].iloc[::-1]

    fig, axes = plt.subplots(1, 2, figsize=(15.0, 5.6))
    yc = np.arange(len(c_val))
    s_norm = c_val["Net_Raw_Mean_Abs_SHAP"] / max(c_val["Net_Raw_Mean_Abs_SHAP"].max(), 1e-12)
    p_pos = c_val["Permutation_Mean_Delta_AP"] / max(c_val["Permutation_Mean_Delta_AP"].abs().max(), 1e-12)
    n_norm = c_val["RF_Native_MDI_Importance"] / max(c_val["RF_Native_MDI_Importance"].max(), 1e-12)
    axes[0].barh(yc - 0.25, s_norm, height=0.25, label="Global SHAP (Chuẩn hóa max=1)", color="#1f77b4")
    axes[0].barh(yc, p_pos, height=0.25, label="Permutation ΔAP (Chuẩn hóa max=1)", color="#d62728")
    axes[0].barh(yc + 0.25, n_norm, height=0.25, label="RF Native MDI (Chuẩn hóa max=1)", color="#2ca02c")
    axes[0].axvline(0.0, color="#111111", ls="--", lw=0.8)
    axes[0].set_yticks(yc); axes[0].set_yticklabels(c_val["Raw_Feature_Name"], fontsize=8.5)
    axes[0].set_title("Nhóm C — Đối chiếu Top 15: SHAP vs Permutation AP vs RF Native\n(Effective Validation = 11,560 / 1,000)")
    axes[0].legend(fontsize=7.5)

    axes[1].barh(pg_val["Feature_Group"], pg_val["Mean_Delta_AP"], xerr=pg_val["Std_Delta_AP"].fillna(0), color="#9467bd", capsize=3)
    axes[1].axvline(0.0, color="#111111", ls="--", lw=0.9)
    axes[1].set_title("Grouped Permutation Importance (AP, 5 repeats)\n(Cảnh báo: xáo trộn nhóm mang tính diagnostic reliance)")
    axes[1].set_xlabel("Mean ΔAP = Baseline_AP - Permuted_AP")
    _save("C01", "C_Method_Comparison", "figC01_importance_methods_comparison.png", "3-Method Feature & Grouped Permutation Comparison", "Effective Validation", "importance_method_comparison.csv; permutation_group_importance.csv")

    # Group D01: Local SHAP Waterfalls for TP, TN, FP, FN representative cases
    loc_sum = pd.read_csv(loc_dir / "local_case_summary.csv")
    loc_raw = pd.read_csv(loc_dir / "local_raw_contributions.csv")
    target_cids = []
    for et in ["TP", "TN", "FP", "FN"]:
        target_cids.append(str(loc_sum[loc_sum["Error_Type"] == et].iloc[0]["Case_ID"]))

    fig, axes = plt.subplots(2, 2, figsize=(15.0, 8.8))
    for ax, cid in zip(axes.ravel(), target_cids):
        sr = loc_sum[loc_sum["Case_ID"] == cid].iloc[0]
        rc = loc_raw[loc_raw["Case_ID"] == cid].sort_values("Abs_SHAP_Contribution", ascending=False).head(8).iloc[::-1]
        vals = rc["SHAP_Contribution"].to_numpy()
        labels = [f"{fn}={fv}"[:28] for fn, fv in zip(rc["Raw_Feature_Name"], rc["Feature_Value"])]
        colors = ["#d62728" if v > 0 else "#1f77b4" for v in vals]
        ax.barh(labels, vals, color=colors)
        ax.axvline(0.0, color="#111111", ls="--", lw=0.9)
        ax.set_title(f"{cid} ({sr['Error_Type']}) | Score={sr['Probability_Score']:.4f} (Base={sr['Base_Value']:.4f}, Alert={int(sr['Alert'])})", fontsize=9.5)
        ax.set_xlabel("Đóng góp SHAP (Probability Space)")
    fig.suptitle(f"Nhóm D — Giải thích Cục bộ TreeSHAP (4 nhóm TP / TN / FP / FN | Ngưỡng khóa={thr:.4f})", fontsize=11.5)
    _save("D01", "D_Local_SHAP", "figD01_local_shap_waterfalls_tp_tn_fp_fn.png", "Local SHAP Waterfalls (TP, TN, FP, FN)", "Nominal Test Local Cases", "local_case_summary.csv; local_raw_contributions.csv")

    # Group E01: Stability Validation vs Test & Monthly Diagnostics (2018-06..08)
    vt_df = pd.read_csv(stab_dir / "validation_test_shap_comparison.csv").head(12).iloc[::-1]
    m_df = pd.read_csv(stab_dir / "monthly_shap_stability.csv")
    top6_m = vt_df["Raw_Feature_Name"].tail(6).tolist()

    fig, axes = plt.subplots(1, 2, figsize=(14.8, 5.2))
    ye = np.arange(len(vt_df))
    axes[0].barh(ye - 0.18, vt_df["Val_Mean_Abs_SHAP"], height=0.35, label="Effective Validation (1,000)", color="#1f77b4")
    axes[0].barh(ye + 0.18, vt_df["Test_Mean_Abs_SHAP"], height=0.35, label="Nominal Test (1,000)", color="#ff7f0e")
    axes[0].set_yticks(ye); axes[0].set_yticklabels(vt_df["Raw_Feature_Name"], fontsize=8.5)
    axes[0].set_title(f"Nhóm E — Ổn định SHAP Val vs Test (Spearman ρ={vt_df['Spearman_Rank_Agreement_Val_vs_Test'].iloc[0]:.3f})")
    axes[0].legend(fontsize=8)

    m_sub = m_df[m_df["Raw_Feature_Name"].isin(top6_m)]
    piv_m = m_sub.pivot(index="Raw_Feature_Name", columns="Month_T1", values="Mean_Abs_SHAP")
    piv_m.plot(kind="barh", ax=axes[1])
    axes[1].set_title("Biến động Mean |SHAP| theo Tháng Test (2018-06..2018-08)\n(Khác biệt SHAP != chứng minh Concept Drift)")
    axes[1].set_xlabel("Mean |SHAP|")
    _save("E01", "E_Stability", "figE01_shap_stability_val_test_and_monthly.png", "Validation vs Test & Monthly SHAP Stability", "Validation & Test", "validation_test_shap_comparison.csv; monthly_shap_stability.csv")

    # Group F01: What-If Local Score & SHAP Delta Changes
    wi_cmp = pd.read_csv(wi_dir / "original_scenario_shap_comparison.csv")
    wi_chg = pd.read_csv(wi_dir / "whatif_contribution_changes.csv")
    fig, axes = plt.subplots(1, 2, figsize=(14.8, 5.0))
    yw = np.arange(len(wi_cmp))
    lbls_w = [f"{c}\n({s})" for c, s in zip(wi_cmp["Case_ID"], wi_cmp["Scenario_ID"])]
    axes[0].barh(yw - 0.18, wi_cmp["Original_Score"], height=0.35, label="Original Score", color="#4c72b0")
    axes[0].barh(yw + 0.18, wi_cmp["Scenario_Score"], height=0.35, label="Scenario Score", color="#d62728")
    axes[0].axvline(thr, color="#111111", ls="--", lw=1.2, label=f"Threshold ({thr:.4f})")
    axes[0].set_yticks(yw); axes[0].set_yticklabels(lbls_w, fontsize=8)
    axes[0].set_title("Nhóm F — What-If Local SHAP: Score Gốc vs Kịch bản (Non-Causal)")
    axes[0].legend(fontsize=7.5)

    first_wi = wi_cmp.iloc[0]
    chg_sub = wi_chg[(wi_chg["Case_ID"] == first_wi["Case_ID"]) & (wi_chg["Scenario_ID"] == first_wi["Scenario_ID"])].head(8).iloc[::-1]
    axes[1].barh(chg_sub["Raw_Feature_Name"], chg_sub["Delta_SHAP"], color=["#d62728" if v > 0 else "#2ca02c" for v in chg_sub["Delta_SHAP"]])
    axes[1].axvline(0.0, color="#111111", ls="--", lw=0.9)
    axes[1].set_title(f"ΔSHAP từng Feature: {first_wi['Case_ID']} ({first_wi['Scenario_ID']})\nΔScore={first_wi['Delta_Score']:+.4f}")
    axes[1].set_xlabel("Scenario SHAP - Original SHAP")
    _save("F01", "F_WhatIf_Explainability", "figF01_whatif_shap_contribution_changes.png", "What-If Original vs Scenario SHAP Contributions", "6 What-If Scenarios", "original_scenario_shap_comparison.csv; whatif_contribution_changes.csv")

    # Group G01: Business Insights Actionability & Operational Summary
    act_df = pd.read_csv(bus_dir / "actionability_matrix.csv")
    rec_df = pd.read_csv(bus_dir / "business_recommendation_registry.csv")
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 4.9))
    act_counts = act_df["Actionability_Class"].value_counts().iloc[::-1]
    axes[0].barh(act_counts.index, act_counts.values, color="#17becf")
    axes[0].set_title("Nhóm G — Phân loại Khả năng Can thiệp Nghiệp vụ tại T1")
    axes[0].set_xlabel("Số hạng mục / giải pháp")

    prio_counts = rec_df.groupby(["Horizon", "Priority"]).size().unstack(fill_value=0)
    prio_counts.plot(kind="bar", stacked=True, ax=axes[1], rot=0)
    axes[1].set_title("Đề xuất Nghiệp vụ theo Chân trời & Độ ưu tiên\n(Chính sách Binary Alert khóa — không thay thế threshold)")
    axes[1].set_ylabel("Số khuyến nghị")
    _save("G01", "G_Business_Insights", "figG01_business_insights_and_recommendations.png", "Actionability Matrix & Business Recommendations Summary", "Project-wide Synthesis", "actionability_matrix.csv; business_recommendation_registry.csv")

    man_df = pd.DataFrame(rows)
    man_df.to_csv(fig_dir / "figure_manifest.csv", index=False, encoding="utf-8")
    return man_df
