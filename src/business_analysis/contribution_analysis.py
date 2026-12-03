"""Reusable Diagnostic Analytics and Kitagawa Contribution Analysis (TASK 03.8 & Streamlit)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.business_analysis.kpi import compute_kpis
from src.utils.paths import resolve_project_path


def compare_periods(
    df: pd.DataFrame,
    reference_period: str,
    current_period: str,
) -> dict[str, Any]:
    """Compare all core delivery & review KPIs between two purchase months."""
    ref_df = df[df["purchase_year_month"] == reference_period]
    cur_df = df[df["purchase_year_month"] == current_period]
    k_ref = compute_kpis(ref_df)
    k_cur = compute_kpis(cur_df)

    rate_a = k_ref["late_rate"]
    rate_b = k_cur["late_rate"]
    diff_pp = (rate_b - rate_a) * 100.0 if (pd.notna(rate_a) and pd.notna(rate_b)) else np.nan
    rel_pct = ((rate_b - rate_a) / rate_a * 100.0) if (pd.notna(rate_a) and rate_a > 0 and pd.notna(rate_b)) else np.nan

    return {
        "Reference_Period": reference_period,
        "Current_Period": current_period,
        "Reference_Orders": k_ref["total_orders"],
        "Current_Orders": k_cur["total_orders"],
        "Reference_Eligible_Orders": k_ref["eligible_delivery_kpi_orders"],
        "Current_Eligible_Orders": k_cur["eligible_delivery_kpi_orders"],
        "Reference_Late_Orders": k_ref["late_orders"],
        "Current_Late_Orders": k_cur["late_orders"],
        "Reference_Rate": rate_a,
        "Current_Rate": rate_b,
        "Rate_Change_PP": diff_pp,
        "Rate_Relative_Change_Pct": rel_pct,
        "Ref_Processing_Hours": k_ref["median_processing_hours"],
        "Cur_Processing_Hours": k_cur["median_processing_hours"],
        "Ref_Transit_Hours": k_ref["median_transit_hours"],
        "Cur_Transit_Hours": k_cur["median_transit_hours"],
        "Ref_Est_Window_Days": k_ref["median_estimated_window_days"],
        "Cur_Est_Window_Days": k_cur["median_estimated_window_days"],
        "Ref_Distance_Km": k_ref["median_primary_distance_km"],
        "Cur_Distance_Km": k_cur["median_primary_distance_km"],
        "Ref_Low_Review_Rate": k_ref["low_review_rate"],
        "Cur_Low_Review_Rate": k_cur["low_review_rate"],
    }


def decompose_rate_change(
    df: pd.DataFrame,
    reference_period: str,
    current_period: str,
    dimension: str = "customer_state_clean",
    min_group_sample: int = 30,
) -> pd.DataFrame:
    """Decompose overall late-rate change into Composition Effect and Within-Group Rate Effect."""
    kpi_df = df[df["eligible_for_delivery_kpi"]].copy()
    if dimension not in kpi_df.columns:
        raise KeyError(f"Dimension column '{dimension}' not found in dataframe")

    kpi_df[dimension] = kpi_df[dimension].astype("string").fillna("unknown")

    sub_a = kpi_df[kpi_df["purchase_year_month"] == reference_period]
    sub_b = kpi_df[kpi_df["purchase_year_month"] == current_period]
    n_a_tot = len(sub_a)
    n_b_tot = len(sub_b)

    if n_a_tot == 0 or n_b_tot == 0:
        return pd.DataFrame(
            columns=[
                "Reference_Period", "Current_Period", "Dimension", "Group",
                "Reference_Eligible_Orders", "Current_Eligible_Orders",
                "Reference_Late_Orders", "Current_Late_Orders",
                "Reference_Rate", "Current_Rate", "Rate_Change_PP",
                "Reference_Weight", "Current_Weight",
                "Composition_Effect_PP", "Rate_Effect_PP",
                "Boundary_Group_Effect_PP", "Total_Contribution_PP",
                "Group_Presence", "Sample_Quality", "Limitation",
            ]
        )

    grp_a = sub_a.groupby(dimension).agg(n_a=("order_id", "size"), late_a=("is_late", lambda s: int((s == 1).sum())))
    grp_b = sub_b.groupby(dimension).agg(n_b=("order_id", "size"), late_b=("is_late", lambda s: int((s == 1).sum())))
    all_groups = sorted(set(grp_a.index) | set(grp_b.index))

    rows = []
    for g in all_groups:
        n_a = int(grp_a.loc[g, "n_a"]) if g in grp_a.index else 0
        late_a = int(grp_a.loc[g, "late_a"]) if g in grp_a.index else 0
        n_b = int(grp_b.loc[g, "n_b"]) if g in grp_b.index else 0
        late_b = int(grp_b.loc[g, "late_b"]) if g in grp_b.index else 0

        w_a = n_a / n_a_tot
        w_b = n_b / n_b_tot
        r_a = (late_a / n_a) if n_a > 0 else np.nan
        r_b = (late_b / n_b) if n_b > 0 else np.nan

        if n_a > 0 and n_b > 0:
            presence = "BOTH"
            comp_pp = (w_b - w_a) * ((r_a + r_b) / 2.0) * 100.0
            rate_pp = (r_b - r_a) * ((w_a + w_b) / 2.0) * 100.0
            boundary_pp = 0.0
            tot_pp = comp_pp + rate_pp
            rate_chg_pp = (r_b - r_a) * 100.0
        elif n_a == 0 and n_b > 0:
            presence = "APPEARING_IN_CURRENT"
            comp_pp = 0.0
            rate_pp = 0.0
            boundary_pp = w_b * r_b * 100.0
            tot_pp = boundary_pp
            rate_chg_pp = np.nan
        else:
            presence = "EXITING_FROM_REFERENCE"
            comp_pp = 0.0
            rate_pp = 0.0
            boundary_pp = -w_a * r_a * 100.0
            tot_pp = boundary_pp
            rate_chg_pp = np.nan

        sample_q = "SUFFICIENT" if (n_a >= min_group_sample and n_b >= min_group_sample) else "LOW_SAMPLE"
        lim = (
            "Nhóm mới/rời khỏi quần thể, tách riêng khỏi Rate Effect"
            if presence != "BOTH"
            else ("Cỡ mẫu < 30 ở ít nhất một kỳ, biến động tỷ lệ dễ nhiễu" if sample_q == "LOW_SAMPLE" else "Đủ mẫu so sánh")
        )

        rows.append(
            {
                "Reference_Period": reference_period,
                "Current_Period": current_period,
                "Dimension": dimension,
                "Group": str(g),
                "Reference_Eligible_Orders": n_a,
                "Current_Eligible_Orders": n_b,
                "Reference_Late_Orders": late_a,
                "Current_Late_Orders": late_b,
                "Reference_Rate": r_a,
                "Current_Rate": r_b,
                "Rate_Change_PP": rate_chg_pp,
                "Reference_Weight": w_a,
                "Current_Weight": w_b,
                "Composition_Effect_PP": comp_pp,
                "Rate_Effect_PP": rate_pp,
                "Boundary_Group_Effect_PP": boundary_pp,
                "Total_Contribution_PP": tot_pp,
                "Group_Presence": presence,
                "Sample_Quality": sample_q,
                "Limitation": lim,
            }
        )

    out = pd.DataFrame(rows).sort_values("Total_Contribution_PP", key=lambda s: s.abs(), ascending=False).reset_index(drop=True)
    return out


def calculate_group_contributions(
    df: pd.DataFrame,
    reference_period: str,
    current_period: str,
    dimension: str = "customer_state_clean",
) -> pd.DataFrame:
    """Alias wrapper returning decomposed group contributions sorted by absolute impact."""
    return decompose_rate_change(df, reference_period, current_period, dimension=dimension)


def analyze_period_drivers(
    df: pd.DataFrame,
    reference_period: str,
    current_period: str,
    dimensions: list[str] | None = None,
) -> dict[str, Any]:
    """Analyze overall KPI shift and Kitagawa decompositions across multiple order-level partitions."""
    dims = dimensions or [
        "customer_state_clean",
        "primary_seller_state",
        "primary_category_english",
        "distance_group",
        "order_size_group",
    ]
    comp = compare_periods(df, reference_period, current_period)
    decompositions: dict[str, pd.DataFrame] = {}
    reconciliations: list[dict[str, Any]] = []

    for dim in dims:
        if dim not in df.columns:
            continue
        dec = decompose_rate_change(df, reference_period, current_period, dimension=dim)
        decompositions[dim] = dec
        sum_comp = float(dec["Composition_Effect_PP"].sum())
        sum_rate = float(dec["Rate_Effect_PP"].sum())
        sum_bound = float(dec["Boundary_Group_Effect_PP"].sum())
        sum_tot = float(dec["Total_Contribution_PP"].sum())
        reconciliations.append(
            {
                "Reference_Period": reference_period,
                "Current_Period": current_period,
                "Dimension": dim,
                "Observed_Delta_PP": comp["Rate_Change_PP"],
                "Sum_Composition_PP": sum_comp,
                "Sum_Rate_PP": sum_rate,
                "Sum_Boundary_PP": sum_bound,
                "Sum_Total_Contribution_PP": sum_tot,
                "Reconciliation_Diff_PP": abs(sum_tot - comp["Rate_Change_PP"]) if pd.notna(comp["Rate_Change_PP"]) else np.nan,
            }
        )

    return {
        "comparison": comp,
        "decompositions": decompositions,
        "reconciliations": reconciliations,
    }


def generate_evidence_based_summary(
    df: pd.DataFrame,
    reference_period: str,
    current_period: str,
    dimension: str = "customer_state_clean",
) -> str:
    """Generate a deterministic, evidence-backed Vietnamese diagnostic summary without LLM APIs."""
    comp = compare_periods(df, reference_period, current_period)
    if comp["Reference_Eligible_Orders"] == 0 or comp["Current_Eligible_Orders"] == 0:
        return (
            f"Không đủ dữ liệu đủ điều kiện KPI giao hàng để so sánh {reference_period} "
            f"(n={comp['Reference_Eligible_Orders']}) và {current_period} (n={comp['Current_Eligible_Orders']})."
        )

    dec = decompose_rate_change(df, reference_period, current_period, dimension=dimension)
    sum_comp = float(dec["Composition_Effect_PP"].sum())
    sum_rate = float(dec["Rate_Effect_PP"].sum())
    delta_pp = float(comp["Rate_Change_PP"])
    direction = "tăng" if delta_pp >= 0 else "giảm"

    top_rows = dec.head(3)
    top_desc = "; ".join(
        f"{r['Group']} (đóng góp {r['Total_Contribution_PP']:+.2f} pp; tỷ lệ {r['Reference_Rate']*100:.2f}% -> {r['Current_Rate']*100:.2f}%, n={r['Current_Eligible_Orders']:,})"
        if pd.notna(r["Reference_Rate"]) and pd.notna(r["Current_Rate"])
        else f"{r['Group']} (nhóm biến động biên {r['Total_Contribution_PP']:+.2f} pp, n={r['Current_Eligible_Orders']:,})"
        for _, r in top_rows.iterrows()
    )

    low_warn = ""
    if comp["Reference_Eligible_Orders"] < 500 or comp["Current_Eligible_Orders"] < 500:
        low_warn = " [CẢNH BÁO: Ít nhất một kỳ có < 500 đơn đủ điều kiện KPI theo DEC-012]."

    proc_diff = comp["Cur_Processing_Hours"] - comp["Ref_Processing_Hours"]
    tran_diff = comp["Cur_Transit_Hours"] - comp["Ref_Transit_Hours"]
    est_diff = comp["Cur_Est_Window_Days"] - comp["Ref_Est_Window_Days"]

    return (
        f"So với {reference_period} (tỷ lệ trễ {comp['Reference_Rate']*100:.2f}%, n={comp['Reference_Eligible_Orders']:,}), "
        f"tháng {current_period} có tỷ lệ trễ {comp['Current_Rate']*100:.2f}% (n={comp['Current_Eligible_Orders']:,}), "
        f"{direction} {abs(delta_pp):.2f} điểm phần trăm.{low_warn} "
        f"Theo phân rã Kitagawa trên chiều `{dimension}`, hiệu ứng cơ cấu (Composition Effect) đóng góp {sum_comp:+.2f} pp "
        f"và hiệu ứng tỷ lệ nội nhóm (Within-group Rate Effect) đóng góp {sum_rate:+.2f} pp. "
        f"Các nhóm đóng góp lớn nhất: {top_desc}. "
        f"Cùng giai đoạn, trung vị thời gian xử lý thay đổi {proc_diff:+.1f} giờ, thời gian vận chuyển thay đổi {tran_diff:+.1f} giờ "
        f"và cửa sổ giao dự kiến thay đổi {est_diff:+.1f} ngày. "
        f"Giới hạn: đây là bằng chứng phân rã thống kê trong dữ liệu Olist, chưa xác nhận tác động ngoại sinh (thời tiết, hãng vận chuyển, khuyến mãi)."
    )


def run_contribution_analysis(df: pd.DataFrame, monthly_kpis: pd.DataFrame) -> dict[str, Any]:
    """Identify key monthly case studies dynamically and save all contribution artifacts."""
    out_dir = resolve_project_path("artifacts/tables/eda")
    insights_dir = resolve_project_path("artifacts/business_insights")
    out_dir.mkdir(parents=True, exist_ok=True)
    insights_dir.mkdir(parents=True, exist_ok=True)

    stable = monthly_kpis[monthly_kpis["Stable_Period_Flag"] & (~monthly_kpis["Low_Sample_Flag"])].copy()
    highest_row = stable.loc[stable["Late_Rate"].idxmax()]
    lowest_row = stable.loc[stable["Late_Rate"].idxmin()]
    mom_valid = stable[stable["MoM_Late_Rate_PP"].notna()]
    inc_row = mom_valid.loc[mom_valid["MoM_Late_Rate_PP"].idxmax()]
    dec_row = mom_valid.loc[mom_valid["MoM_Late_Rate_PP"].idxmin()]

    # Determine previous stable month for MoM pairs and reference comparison
    stable_months = stable["Year_Month"].tolist()

    def prev_month_of(ym: str) -> str:
        idx = stable_months.index(ym)
        return stable_months[max(0, idx - 1)]

    case_pairs = [
        ("HIGHEST_LATE_MONTH", str(lowest_row["Year_Month"]), str(highest_row["Year_Month"]), "Tháng tỷ lệ trễ cao nhất vs thấp nhất giai đoạn ổn định"),
        ("HIGHEST_VS_PREV_MONTH", prev_month_of(str(highest_row["Year_Month"])), str(highest_row["Year_Month"]), "Tháng tỷ lệ trễ cao nhất vs tháng liền trước"),
        ("LARGEST_MOM_INCREASE", prev_month_of(str(inc_row["Year_Month"])), str(inc_row["Year_Month"]), "Tháng có mức tăng tỷ lệ trễ MoM lớn nhất"),
        ("LARGEST_MOM_DECREASE", prev_month_of(str(dec_row["Year_Month"])), str(dec_row["Year_Month"]), "Tháng có mức giảm tỷ lệ trễ MoM lớn nhất"),
    ]
    # Also include all consecutive MoM pairs in stable period for Dashboard readiness
    all_pairs = list(case_pairs)
    seen = {(p[1], p[2]) for p in all_pairs}
    for i in range(1, len(stable_months)):
        pair = (stable_months[i - 1], stable_months[i])
        if pair not in seen:
            all_pairs.append(("CONSECUTIVE_MOM", pair[0], pair[1], "So sánh tháng liên tiếp"))
            seen.add(pair)

    dims = ["customer_state_clean", "primary_seller_state", "primary_category_english", "distance_group", "order_size_group"]
    comp_rows = []
    contrib_frames = []

    for label, ref_m, cur_m, reason in all_pairs:
        res = analyze_period_drivers(df, ref_m, cur_m, dimensions=dims)
        c = res["comparison"]
        c["Comparison_Label"] = label
        c["Reason"] = reason
        comp_rows.append(c)

        for dim, dec in res["decompositions"].items():
            dec_copy = dec.copy()
            dec_copy["Comparison_Label"] = label
            contrib_frames.append(dec_copy)

    comp_df = pd.DataFrame(comp_rows)
    all_contrib_df = pd.concat(contrib_frames, ignore_index=True)

    comp_df.to_csv(out_dir / "monthly_kpi_comparison.csv", index=False, encoding="utf-8")
    all_contrib_df.to_csv(out_dir / "monthly_group_contribution.csv", index=False, encoding="utf-8")

    # Separate composition & rate effect focus tables for key case studies
    key_contrib = all_contrib_df[all_contrib_df["Comparison_Label"] != "CONSECUTIVE_MOM"].copy()
    key_contrib[
        [
            "Comparison_Label", "Reference_Period", "Current_Period", "Dimension", "Group",
            "Reference_Weight", "Current_Weight", "Composition_Effect_PP", "Sample_Quality",
        ]
    ].to_csv(out_dir / "monthly_composition_effect.csv", index=False, encoding="utf-8")
    key_contrib[
        [
            "Comparison_Label", "Reference_Period", "Current_Period", "Dimension", "Group",
            "Reference_Rate", "Current_Rate", "Rate_Change_PP", "Rate_Effect_PP", "Sample_Quality",
        ]
    ].to_csv(out_dir / "monthly_rate_effect.csv", index=False, encoding="utf-8")

    # Write dynamic diagnostic case study markdown
    md_lines = [
        "# NGHIÊN CỨU TÌNH HUỐNG BIẾN ĐỘNG TỶ LỆ GIAO TRỄ THEO THÁNG (DIAGNOSTIC CASE STUDIES)",
        "",
        "Các tháng dưới đây được xác định hoàn toàn tự động từ dữ liệu thật giai đoạn ổn định (`2017-01`–`2018-08`, không chọn trước hay hard-code).",
        "",
    ]
    for label, ref_m, cur_m, reason in case_pairs:
        md_lines.append(f"## {label}: `{ref_m}` → `{cur_m}` ({reason})")
        for dim in ["customer_state_clean", "primary_category_english"]:
            md_lines.append(f"### Theo chiều `{dim}`")
            md_lines.append(generate_evidence_based_summary(df, ref_m, cur_m, dimension=dim))
            md_lines.append("")
    (insights_dir / "monthly_diagnostic_case_studies.md").write_text("\n".join(md_lines), encoding="utf-8")

    return {
        "highest_month": dict(highest_row),
        "lowest_month": dict(lowest_row),
        "largest_inc_month": dict(inc_row),
        "largest_dec_month": dict(dec_row),
        "comparison_df": comp_df,
        "contributions_df": all_contrib_df,
    }
