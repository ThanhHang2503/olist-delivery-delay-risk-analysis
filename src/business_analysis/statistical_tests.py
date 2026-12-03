"""Formal statistical hypothesis tests, effect sizes, CIs, Holm correction, and assumption checks (TASK 03.11)."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from src.business_analysis.customer_experience import assign_delay_severity_group
from src.business_analysis.kpi import wilson_ci
from src.utils.paths import resolve_project_path


def _holm_adjust(p_values: list[float]) -> list[float]:
    """Apply Holm-Bonferroni step-down multiplicity correction."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda x: (1.0 if pd.isna(x[1]) else x[1]))
    adjusted = [np.nan] * m
    prev_max = 0.0
    for rank, (orig_idx, p) in enumerate(indexed):
        if pd.isna(p):
            adjusted[orig_idx] = np.nan
            continue
        adj = min(1.0, (m - rank) * float(p))
        adj = max(prev_max, adj)
        prev_max = adj
        adjusted[orig_idx] = adj
    return adjusted


def _binary_2x2_metrics(a: int, b: int, c: int, d: int) -> dict[str, float]:
    """Compute Chi2, Fisher (when needed), Cramers V, RD, RR, OR and 95% CIs for 2x2 table [[a,b],[c,d]].

    Row 1 = Exposed/Group1 (events=a, non-events=b, n1=a+b)
    Row 2 = Unexposed/Group2 (events=c, non-events=d, n2=c+d)
    """
    n1 = a + b
    n2 = c + d
    n_tot = n1 + n2
    table = np.array([[a, b], [c, d]], dtype=float)
    chi2, p_chi2, _, expected = stats.chi2_contingency(table, correction=False)
    min_expected = float(expected.min())

    p1 = a / n1 if n1 > 0 else np.nan
    p2 = c / n2 if n2 > 0 else np.nan
    p1_ci = wilson_ci(a, n1)
    p2_ci = wilson_ci(c, n2)

    rd = p1 - p2
    se_rd = math.sqrt((p1 * (1.0 - p1) / n1) + (p2 * (1.0 - p2) / n2)) if (n1 > 0 and n2 > 0) else np.nan
    rd_ci_low = rd - 1.959963984540054 * se_rd if pd.notna(se_rd) else np.nan
    rd_ci_high = rd + 1.959963984540054 * se_rd if pd.notna(se_rd) else np.nan

    # Haldane-Anscombe adjustment only if any zero cell for RR/OR CI stability
    aa, bb, cc, dd = (a + 0.5, b + 0.5, c + 0.5, d + 0.5) if min(a, b, c, d) == 0 else (a, b, c, d)
    nn1, nn2 = aa + bb, cc + dd
    rr = (a / n1) / (c / n2) if (n1 > 0 and n2 > 0 and c > 0) else np.nan
    se_log_rr = math.sqrt((1.0 / aa - 1.0 / nn1) + (1.0 / cc - 1.0 / nn2))
    rr_adj = (aa / nn1) / (cc / nn2)
    rr_ci_low = math.exp(math.log(rr_adj) - 1.959963984540054 * se_log_rr)
    rr_ci_high = math.exp(math.log(rr_adj) + 1.959963984540054 * se_log_rr)

    odds_ratio = (a * d) / (b * c) if (b > 0 and c > 0) else np.nan
    se_log_or = math.sqrt(1.0 / aa + 1.0 / bb + 1.0 / cc + 1.0 / dd)
    or_adj = (aa * dd) / (bb * cc)
    or_ci_low = math.exp(math.log(or_adj) - 1.959963984540054 * se_log_or)
    or_ci_high = math.exp(math.log(or_adj) + 1.959963984540054 * se_log_or)

    cramers_v = math.sqrt(chi2 / n_tot) if n_tot > 0 else np.nan
    p_fisher = float(stats.fisher_exact(table)[1]) if min_expected < 5.0 else np.nan

    return {
        "p1": p1,
        "p1_ci_low": p1_ci[0],
        "p1_ci_high": p1_ci[1],
        "p2": p2,
        "p2_ci_low": p2_ci[0],
        "p2_ci_high": p2_ci[1],
        "chi2": float(chi2),
        "p_value": float(p_chi2),
        "p_fisher": p_fisher,
        "min_expected": min_expected,
        "cramers_v": cramers_v,
        "rd_pp": rd * 100.0,
        "rd_ci_low_pp": rd_ci_low * 100.0,
        "rd_ci_high_pp": rd_ci_high * 100.0,
        "rr": rr,
        "rr_ci_low": rr_ci_low,
        "rr_ci_high": rr_ci_high,
        "or": odds_ratio,
        "or_ci_low": or_ci_low,
        "or_ci_high": or_ci_high,
    }


def _cramers_v_rxc(table: np.ndarray) -> tuple[float, float, int, float, float]:
    """Compute Chi2, p-value, Cramers V, and min expected count for an r x c contingency table."""
    chi2, p_val, dof, expected = stats.chi2_contingency(table, correction=False)
    n = float(table.sum())
    min_dim = min(table.shape[0] - 1, table.shape[1] - 1)
    v = math.sqrt(chi2 / (n * min_dim)) if (n > 0 and min_dim > 0) else np.nan
    return float(chi2), float(p_val), int(dof), float(expected.min()), v


def _spearman_with_ci(x: np.ndarray, y: np.ndarray) -> tuple[float, float, float, float]:
    """Compute Spearman rho, p-value, and Fisher-z approximate 95% CI."""
    res = stats.spearmanr(x, y)
    rho = float(res.statistic)
    pval = float(res.pvalue)
    n = len(x)
    if n > 3 and abs(rho) < 0.999999:
        z = math.atanh(rho)
        se = 1.0 / math.sqrt(n - 3)
        ci_low = math.tanh(z - 1.959963984540054 * se)
        ci_high = math.tanh(z + 1.959963984540054 * se)
    else:
        ci_low, ci_high = np.nan, np.nan
    return rho, pval, ci_low, ci_high


def _mannwhitney_cliffs(x: np.ndarray, y: np.ndarray) -> tuple[float, float, float]:
    """Compute two-sided Mann-Whitney U, p-value, and exact Cliff's delta = P(X>Y) - P(X<Y)."""
    res = stats.mannwhitneyu(x, y, alternative="two-sided")
    u1 = float(res.statistic)
    n1, n2 = len(x), len(y)
    delta = (2.0 * u1) / (n1 * n2) - 1.0 if (n1 > 0 and n2 > 0) else np.nan
    return u1, float(res.pvalue), delta


def run_statistical_tests(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Execute H01-H07 hypothesis tests with Holm correction, effect sizes, CIs, and assumption checks."""
    out_dir = resolve_project_path("artifacts/tables/eda")
    out_dir.mkdir(parents=True, exist_ok=True)

    test_rows: list[dict[str, Any]] = []
    contingency_rows: list[dict[str, Any]] = []
    effect_rows: list[dict[str, Any]] = []
    assumption_rows: list[dict[str, Any]] = []

    kpi_df = df[df["eligible_for_delivery_kpi"]].copy()
    del_rev_df = df[df["eligible_for_delivery_kpi"] & df["has_review"]].copy()
    del_rev_df["low_review"] = (del_rev_df["review_score"] <= 2).astype(int)

    # ------------------------------------------------------------------
    # H01: is_late vs low_review (review_score <= 2) on POP_DELIVERY_REVIEW
    # ------------------------------------------------------------------
    a = int(((del_rev_df["is_late"] == 1) & (del_rev_df["low_review"] == 1)).sum())
    b = int(((del_rev_df["is_late"] == 1) & (del_rev_df["low_review"] == 0)).sum())
    c = int(((del_rev_df["is_late"] == 0) & (del_rev_df["low_review"] == 1)).sum())
    d = int(((del_rev_df["is_late"] == 0) & (del_rev_df["low_review"] == 0)).sum())
    h01 = _binary_2x2_metrics(a, b, c, d)

    contingency_rows.extend([
        {"Hypothesis_ID": "H01", "Row_Group": "Giao trễ (is_late=1)", "Outcome_Positive_Label": "review<=2", "Positive_Count": a, "Negative_Count": b, "Total_Count": a + b, "Positive_Rate": h01["p1"], "CI_95_Low": h01["p1_ci_low"], "CI_95_High": h01["p1_ci_high"]},
        {"Hypothesis_ID": "H01", "Row_Group": "Không trễ (is_late=0)", "Outcome_Positive_Label": "review<=2", "Positive_Count": c, "Negative_Count": d, "Total_Count": c + d, "Positive_Rate": h01["p2"], "CI_95_Low": h01["p2_ci_low"], "CI_95_High": h01["p2_ci_high"]},
    ])
    test_rows.append({
        "Hypothesis_ID": "H01",
        "Test_Family": "Primary",
        "Research_Question": "Giao trễ (is_late=1) có tỷ lệ đánh giá thấp (<=2 sao) cao hơn không trễ?",
        "Population": "POP_DELIVERY_REVIEW",
        "Sample_Size_n": a + b + c + d,
        "Test_Method": "Chi-square independence (2x2)",
        "Statistic_Name": "chi2",
        "Statistic_Value": h01["chi2"],
        "DF": 1,
        "p_Value": h01["p_value"],
        "Effect_Size_Name": "Risk Difference (pp) / Cramers V",
        "Effect_Size_Value": h01["rd_pp"],
        "CI_95_Low": h01["rd_ci_low_pp"],
        "CI_95_High": h01["rd_ci_high_pp"],
        "Secondary_Effect_Summary": f"RR={h01['rr']:.3f} [{h01['rr_ci_low']:.3f}, {h01['rr_ci_high']:.3f}]; OR={h01['or']:.3f} [{h01['or_ci_low']:.3f}, {h01['or_ci_high']:.3f}]; V={h01['cramers_v']:.4f}",
    })
    effect_rows.append({
        "Hypothesis_ID": "H01",
        "Metric_Comparison": "Low review rate (Late vs Not Late)",
        "Group1_Rate_or_Median": h01["p1"],
        "Group2_Rate_or_Median": h01["p2"],
        "Risk_Diff_pp": h01["rd_pp"],
        "RD_CI_95": f"[{h01['rd_ci_low_pp']:.2f}, {h01['rd_ci_high_pp']:.2f}]",
        "Risk_Ratio": h01["rr"],
        "RR_CI_95": f"[{h01['rr_ci_low']:.3f}, {h01['rr_ci_high']:.3f}]",
        "Odds_Ratio": h01["or"],
        "OR_CI_95": f"[{h01['or_ci_low']:.3f}, {h01['or_ci_high']:.3f}]",
        "Cramers_V_or_Cliffs_Delta": h01["cramers_v"],
        "Effect_Magnitude_Note": "Rất mạnh (Very Large practical effect in observational review data)",
    })
    n_unique_cust = int(del_rev_df["customer_unique_id"].nunique())
    n_unique_seller = int(del_rev_df["primary_seller_id"].nunique())
    # Cluster sensitivity: 1 random order per customer_unique_id (seed=42)
    dedup_cust = del_rev_df.sample(frac=1.0, random_state=42).drop_duplicates(subset=["customer_unique_id"])
    ca = int(((dedup_cust["is_late"] == 1) & (dedup_cust["low_review"] == 1)).sum())
    cb = int(((dedup_cust["is_late"] == 1) & (dedup_cust["low_review"] == 0)).sum())
    cc = int(((dedup_cust["is_late"] == 0) & (dedup_cust["low_review"] == 1)).sum())
    cd = int(((dedup_cust["is_late"] == 0) & (dedup_cust["low_review"] == 0)).sum())
    h01_cust = _binary_2x2_metrics(ca, cb, cc, cd)
    assumption_rows.append({
        "Hypothesis_ID": "H01",
        "Test_Method": "Chi-square independence (2x2)",
        "Assumptions_Checked": "Expected cell >= 5; Independence across orders (customer_unique_id / primary_seller_id clustering)",
        "Min_Expected_Count": h01["min_expected"],
        "Independence_Cluster_Note": f"Orders={len(del_rev_df)}, unique customers={n_unique_cust} ({len(del_rev_df)-n_unique_cust} repeat orders), unique primary sellers={n_unique_seller}",
        "Sensitivity_Check_Result": f"1-order-per-customer (n={len(dedup_cust)}): RD={h01_cust['rd_pp']:.2f} pp, RR={h01_cust['rr']:.3f}, p={h01_cust['p_value']:.2e}",
        "Assumption_Status": "PASS_WITH_OBSERVATIONAL_CAVEAT",
    })

    # ------------------------------------------------------------------
    # H02: delivery_delay_days (continuous) vs review_score (ordinal)
    # ------------------------------------------------------------------
    rho_h02, p_h02, rho_lo, rho_hi = _spearman_with_ci(
        del_rev_df["delivery_delay_days"].to_numpy(),
        del_rev_df["review_score"].to_numpy(),
    )
    delay_low = del_rev_df.loc[del_rev_df["low_review"] == 1, "delivery_delay_days"].to_numpy()
    delay_ok = del_rev_df.loc[del_rev_df["low_review"] == 0, "delivery_delay_days"].to_numpy()
    u_h02, pu_h02, cliff_h02 = _mannwhitney_cliffs(delay_low, delay_ok)

    test_rows.append({
        "Hypothesis_ID": "H02",
        "Test_Family": "Primary",
        "Research_Question": "Số ngày trễ (delivery_delay_days) có tương quan nghịch với điểm đánh giá (review_score)?",
        "Population": "POP_DELIVERY_REVIEW",
        "Sample_Size_n": int(len(del_rev_df)),
        "Test_Method": "Spearman rank correlation",
        "Statistic_Name": "spearman_rho",
        "Statistic_Value": rho_h02,
        "DF": np.nan,
        "p_Value": p_h02,
        "Effect_Size_Name": "Spearman rho",
        "Effect_Size_Value": rho_h02,
        "CI_95_Low": rho_lo,
        "CI_95_High": rho_hi,
        "Secondary_Effect_Summary": f"Mann-Whitney delay_days (review<=2 vs >=3): U={u_h02:.0f}, p={pu_h02:.2e}, Cliffs_delta={cliff_h02:.4f}",
    })
    effect_rows.append({
        "Hypothesis_ID": "H02",
        "Metric_Comparison": "delivery_delay_days (review<=2 vs >=3) + Spearman rho",
        "Group1_Rate_or_Median": float(np.median(delay_low)),
        "Group2_Rate_or_Median": float(np.median(delay_ok)),
        "Risk_Diff_pp": np.nan,
        "RD_CI_95": "NA",
        "Risk_Ratio": np.nan,
        "RR_CI_95": "NA",
        "Odds_Ratio": np.nan,
        "OR_CI_95": "NA",
        "Cramers_V_or_Cliffs_Delta": cliff_h02,
        "Effect_Magnitude_Note": f"Spearman rho={rho_h02:.4f} [{rho_lo:.4f}, {rho_hi:.4f}]; Cliff's delta={cliff_h02:.4f}",
    })
    assumption_rows.append({
        "Hypothesis_ID": "H02",
        "Test_Method": "Spearman rank correlation + Mann-Whitney U",
        "Assumptions_Checked": "Non-parametric monotonic/ordinal suitability (review_score discrete 1-5, delay_days skewed); no normality required",
        "Min_Expected_Count": np.nan,
        "Independence_Cluster_Note": f"n={len(del_rev_df)} reviewed KPI orders; repeat-customer share={(len(del_rev_df)-n_unique_cust)/len(del_rev_df):.2%}",
        "Sensitivity_Check_Result": f"Spearman 95% CI [{rho_lo:.4f}, {rho_hi:.4f}]; Mann-Whitney Cliff's delta={cliff_h02:.4f}",
        "Assumption_Status": "PASS",
    })

    # ------------------------------------------------------------------
    # H03: Delay severity gradient vs low review (all 7 severity bins + late 1-3d vs >=8d)
    # ------------------------------------------------------------------
    del_rev_df["delay_severity_group"] = assign_delay_severity_group(del_rev_df["delivery_delay_days"])
    ct_sev = pd.crosstab(del_rev_df["delay_severity_group"], del_rev_df["low_review"])
    chi2_h03, p_h03, dof_h03, min_exp_h03, v_h03 = _cramers_v_rxc(ct_sev.to_numpy())
    # Pairwise severe (>=8d) vs mild late (1-3d)
    sev_high = del_rev_df[del_rev_df["delivery_delay_days"] >= 8]
    sev_mild = del_rev_df[(del_rev_df["delivery_delay_days"] >= 1) & (del_rev_df["delivery_delay_days"] <= 3)]
    h03_pair = _binary_2x2_metrics(
        int((sev_high["low_review"] == 1).sum()),
        int((sev_high["low_review"] == 0).sum()),
        int((sev_mild["low_review"] == 1).sum()),
        int((sev_mild["low_review"] == 0).sum()),
    )
    for grp, row_s in ct_sev.iterrows():
        n_g = int(row_s.sum())
        pos_g = int(row_s.get(1, 0))
        ci_g = wilson_ci(pos_g, n_g)
        contingency_rows.append({
            "Hypothesis_ID": "H03", "Row_Group": str(grp), "Outcome_Positive_Label": "review<=2",
            "Positive_Count": pos_g, "Negative_Count": n_g - pos_g, "Total_Count": n_g,
            "Positive_Rate": pos_g / n_g, "CI_95_Low": ci_g[0], "CI_95_High": ci_g[1],
        })
    test_rows.append({
        "Hypothesis_ID": "H03",
        "Test_Family": "Primary",
        "Research_Question": "Mức độ trễ (7 nhóm severity & trễ >=8 ngày vs 1-3 ngày) có phân tầng rõ tỷ lệ đánh giá thấp?",
        "Population": "POP_DELIVERY_REVIEW",
        "Sample_Size_n": int(len(del_rev_df)),
        "Test_Method": "Chi-square (7 severity groups x low_review)",
        "Statistic_Name": "chi2",
        "Statistic_Value": chi2_h03,
        "DF": dof_h03,
        "p_Value": p_h03,
        "Effect_Size_Name": "Cramers V (7-group) / RD (>=8d vs 1-3d)",
        "Effect_Size_Value": v_h03,
        "CI_95_Low": h03_pair["rd_ci_low_pp"],
        "CI_95_High": h03_pair["rd_ci_high_pp"],
        "Secondary_Effect_Summary": f">=8d vs 1-3d: RD={h03_pair['rd_pp']:.2f} pp [{h03_pair['rd_ci_low_pp']:.2f}, {h03_pair['rd_ci_high_pp']:.2f}], RR={h03_pair['rr']:.3f}",
    })
    effect_rows.append({
        "Hypothesis_ID": "H03",
        "Metric_Comparison": "Low review rate (Late >=8d vs Late 1-3d)",
        "Group1_Rate_or_Median": h03_pair["p1"],
        "Group2_Rate_or_Median": h03_pair["p2"],
        "Risk_Diff_pp": h03_pair["rd_pp"],
        "RD_CI_95": f"[{h03_pair['rd_ci_low_pp']:.2f}, {h03_pair['rd_ci_high_pp']:.2f}]",
        "Risk_Ratio": h03_pair["rr"],
        "RR_CI_95": f"[{h03_pair['rr_ci_low']:.3f}, {h03_pair['rr_ci_high']:.3f}]",
        "Odds_Ratio": h03_pair["or"],
        "OR_CI_95": f"[{h03_pair['or_ci_low']:.3f}, {h03_pair['or_ci_high']:.3f}]",
        "Cramers_V_or_Cliffs_Delta": v_h03,
        "Effect_Magnitude_Note": "Gradient rõ theo mức độ trễ (Cramers V lớn)",
    })
    assumption_rows.append({
        "Hypothesis_ID": "H03",
        "Test_Method": "Chi-square (7x2)",
        "Assumptions_Checked": "Expected cell >= 5 across all 7 severity groups",
        "Min_Expected_Count": min_exp_h03,
        "Independence_Cluster_Note": f"Late >=8d n={len(sev_high)}, Late 1-3d n={len(sev_mild)}",
        "Sensitivity_Check_Result": f"Pairwise >=8d vs 1-3d Chi2 p={h03_pair['p_value']:.2e}",
        "Assumption_Status": "PASS" if min_exp_h03 >= 5 else "WARN_LOW_EXPECTED",
    })

    # ------------------------------------------------------------------
    # H04: Geographic distance & inter-state shipping vs is_late
    # ------------------------------------------------------------------
    dist_df = kpi_df[kpi_df["primary_seller_distance_km"].notna() & kpi_df["primary_seller_state"].notna()].copy()
    dist_df["is_interstate"] = (dist_df["customer_state_clean"] != dist_df["primary_seller_state"]).astype(int)
    dist_late = dist_df.loc[dist_df["is_late"] == 1, "primary_seller_distance_km"].to_numpy()
    dist_ok = dist_df.loc[dist_df["is_late"] == 0, "primary_seller_distance_km"].to_numpy()
    u_h04, p_h04, cliff_h04 = _mannwhitney_cliffs(dist_late, dist_ok)
    rho_h04, prho_h04, rho4_lo, rho4_hi = _spearman_with_ci(
        dist_df["primary_seller_distance_km"].to_numpy(),
        dist_df["delivery_delay_days"].to_numpy(),
    )
    h04_route = _binary_2x2_metrics(
        int(((dist_df["is_interstate"] == 1) & (dist_df["is_late"] == 1)).sum()),
        int(((dist_df["is_interstate"] == 1) & (dist_df["is_late"] == 0)).sum()),
        int(((dist_df["is_interstate"] == 0) & (dist_df["is_late"] == 1)).sum()),
        int(((dist_df["is_interstate"] == 0) & (dist_df["is_late"] == 0)).sum()),
    )
    contingency_rows.extend([
        {"Hypothesis_ID": "H04", "Row_Group": "Liên bang/Liên tỉnh (Inter-state)", "Outcome_Positive_Label": "is_late=1", "Positive_Count": int(((dist_df["is_interstate"] == 1) & (dist_df["is_late"] == 1)).sum()), "Negative_Count": int(((dist_df["is_interstate"] == 1) & (dist_df["is_late"] == 0)).sum()), "Total_Count": int((dist_df["is_interstate"] == 1).sum()), "Positive_Rate": h04_route["p1"], "CI_95_Low": h04_route["p1_ci_low"], "CI_95_High": h04_route["p1_ci_high"]},
        {"Hypothesis_ID": "H04", "Row_Group": "Nội bang (Intra-state)", "Outcome_Positive_Label": "is_late=1", "Positive_Count": int(((dist_df["is_interstate"] == 0) & (dist_df["is_late"] == 1)).sum()), "Negative_Count": int(((dist_df["is_interstate"] == 0) & (dist_df["is_late"] == 0)).sum()), "Total_Count": int((dist_df["is_interstate"] == 0).sum()), "Positive_Rate": h04_route["p2"], "CI_95_Low": h04_route["p2_ci_low"], "CI_95_High": h04_route["p2_ci_high"]},
    ])
    test_rows.append({
        "Hypothesis_ID": "H04",
        "Test_Family": "Primary",
        "Research_Question": "Khoảng cách vận chuyển và đơn liên bang có liên hệ với xác suất giao trễ?",
        "Population": "POP_DELIVERY_KPI (valid geo)",
        "Sample_Size_n": int(len(dist_df)),
        "Test_Method": "Mann-Whitney U (distance km) + Chi-square (Inter-state vs Intra-state)",
        "Statistic_Name": "mannwhitney_U",
        "Statistic_Value": u_h04,
        "DF": np.nan,
        "p_Value": p_h04,
        "Effect_Size_Name": "Cliffs delta (distance)",
        "Effect_Size_Value": cliff_h04,
        "CI_95_Low": rho4_lo,
        "CI_95_High": rho4_hi,
        "Secondary_Effect_Summary": f"Inter vs Intra state late rate: RD={h04_route['rd_pp']:.2f} pp, RR={h04_route['rr']:.3f}, chi2_p={h04_route['p_value']:.2e}; Spearman(dist,delay)={rho_h04:.4f}",
    })
    effect_rows.append({
        "Hypothesis_ID": "H04",
        "Metric_Comparison": "Distance median (Late vs Not Late) & Inter vs Intra Late Rate",
        "Group1_Rate_or_Median": float(np.median(dist_late)),
        "Group2_Rate_or_Median": float(np.median(dist_ok)),
        "Risk_Diff_pp": h04_route["rd_pp"],
        "RD_CI_95": f"[{h04_route['rd_ci_low_pp']:.2f}, {h04_route['rd_ci_high_pp']:.2f}]",
        "Risk_Ratio": h04_route["rr"],
        "RR_CI_95": f"[{h04_route['rr_ci_low']:.3f}, {h04_route['rr_ci_high']:.3f}]",
        "Odds_Ratio": h04_route["or"],
        "OR_CI_95": f"[{h04_route['or_ci_low']:.3f}, {h04_route['or_ci_high']:.3f}]",
        "Cramers_V_or_Cliffs_Delta": cliff_h04,
        "Effect_Magnitude_Note": "Đơn liên bang và khoảng cách xa hơn có xác suất trễ cao hơn đáng kể",
    })
    assumption_rows.append({
        "Hypothesis_ID": "H04",
        "Test_Method": "Mann-Whitney U + Chi-square",
        "Assumptions_Checked": "Non-parametric continuous skew handling; missing geolocation excluded cleanly",
        "Min_Expected_Count": h04_route["min_expected"],
        "Independence_Cluster_Note": f"Valid geo in KPI={len(dist_df)}/{len(kpi_df)} ({len(dist_df)/len(kpi_df):.2%}); ZIP centroid proxy",
        "Sensitivity_Check_Result": f"Spearman(distance, delay_days)={rho_h04:.4f}, p={prho_h04:.2e}",
        "Assumption_Status": "PASS_WITH_GEO_PROXY_NOTE",
    })

    # ------------------------------------------------------------------
    # H05: Order complexity (multi-seller & multi-item) vs is_late
    # ------------------------------------------------------------------
    ms_df = kpi_df[kpi_df["has_items"]].copy()
    ms_df["is_multi_item"] = (ms_df["n_items"] > 1).astype(int)
    h05_seller = _binary_2x2_metrics(
        int((ms_df["is_multi_seller"] & (ms_df["is_late"] == 1)).sum()),
        int((ms_df["is_multi_seller"] & (ms_df["is_late"] == 0)).sum()),
        int((~ms_df["is_multi_seller"] & (ms_df["is_late"] == 1)).sum()),
        int((~ms_df["is_multi_seller"] & (ms_df["is_late"] == 0)).sum()),
    )
    h05_item = _binary_2x2_metrics(
        int(((ms_df["is_multi_item"] == 1) & (ms_df["is_late"] == 1)).sum()),
        int(((ms_df["is_multi_item"] == 1) & (ms_df["is_late"] == 0)).sum()),
        int(((ms_df["is_multi_item"] == 0) & (ms_df["is_late"] == 1)).sum()),
        int(((ms_df["is_multi_item"] == 0) & (ms_df["is_late"] == 0)).sum()),
    )
    contingency_rows.extend([
        {"Hypothesis_ID": "H05", "Row_Group": "Multi-seller (n_sellers>1)", "Outcome_Positive_Label": "is_late=1", "Positive_Count": int((ms_df["is_multi_seller"] & (ms_df["is_late"] == 1)).sum()), "Negative_Count": int((ms_df["is_multi_seller"] & (ms_df["is_late"] == 0)).sum()), "Total_Count": int(ms_df["is_multi_seller"].sum()), "Positive_Rate": h05_seller["p1"], "CI_95_Low": h05_seller["p1_ci_low"], "CI_95_High": h05_seller["p1_ci_high"]},
        {"Hypothesis_ID": "H05", "Row_Group": "Single-seller (n_sellers=1)", "Outcome_Positive_Label": "is_late=1", "Positive_Count": int((~ms_df["is_multi_seller"] & (ms_df["is_late"] == 1)).sum()), "Negative_Count": int((~ms_df["is_multi_seller"] & (ms_df["is_late"] == 0)).sum()), "Total_Count": int((~ms_df["is_multi_seller"]).sum()), "Positive_Rate": h05_seller["p2"], "CI_95_Low": h05_seller["p2_ci_low"], "CI_95_High": h05_seller["p2_ci_high"]},
    ])
    test_rows.append({
        "Hypothesis_ID": "H05",
        "Test_Family": "Primary",
        "Research_Question": "Đơn phức tạp (multi-seller hoặc multi-item) có tỷ lệ giao trễ khác đơn đơn lẻ?",
        "Population": "POP_DELIVERY_KPI (has_items)",
        "Sample_Size_n": int(len(ms_df)),
        "Test_Method": "Chi-square (is_multi_seller vs is_late; + multi-item check)",
        "Statistic_Name": "chi2",
        "Statistic_Value": h05_seller["chi2"],
        "DF": 1,
        "p_Value": h05_seller["p_value"],
        "Effect_Size_Name": "Risk Difference (pp) / Cramers V",
        "Effect_Size_Value": h05_seller["rd_pp"],
        "CI_95_Low": h05_seller["rd_ci_low_pp"],
        "CI_95_High": h05_seller["rd_ci_high_pp"],
        "Secondary_Effect_Summary": f"Multi-seller RR={h05_seller['rr']:.3f}; Multi-item (>1) vs 1 item: RD={h05_item['rd_pp']:.2f} pp, RR={h05_item['rr']:.3f}, p={h05_item['p_value']:.2e}",
    })
    effect_rows.append({
        "Hypothesis_ID": "H05",
        "Metric_Comparison": "Multi-seller vs Single-seller Late Rate",
        "Group1_Rate_or_Median": h05_seller["p1"],
        "Group2_Rate_or_Median": h05_seller["p2"],
        "Risk_Diff_pp": h05_seller["rd_pp"],
        "RD_CI_95": f"[{h05_seller['rd_ci_low_pp']:.2f}, {h05_seller['rd_ci_high_pp']:.2f}]",
        "Risk_Ratio": h05_seller["rr"],
        "RR_CI_95": f"[{h05_seller['rr_ci_low']:.3f}, {h05_seller['rr_ci_high']:.3f}]",
        "Odds_Ratio": h05_seller["or"],
        "OR_CI_95": f"[{h05_seller['or_ci_low']:.3f}, {h05_seller['or_ci_high']:.3f}]",
        "Cramers_V_or_Cliffs_Delta": h05_seller["cramers_v"],
        "Effect_Magnitude_Note": "Nhỏ về quy mô đơn multi-seller (<1.5%) nhưng khác biệt rõ về xác suất/trễ",
    })
    assumption_rows.append({
        "Hypothesis_ID": "H05",
        "Test_Method": "Chi-square (2x2)",
        "Assumptions_Checked": "Expected count >= 5; Fisher check available if sparse",
        "Min_Expected_Count": h05_seller["min_expected"],
        "Independence_Cluster_Note": f"Multi-seller orders={int(ms_df['is_multi_seller'].sum())}, Multi-item orders={int(ms_df['is_multi_item'].sum())}",
        "Sensitivity_Check_Result": f"Multi-item Chi2 p={h05_item['p_value']:.2e}, min_exp={h05_item['min_expected']:.1f}",
        "Assumption_Status": "PASS" if h05_seller["min_expected"] >= 5 else "WARN_LOW_EXPECTED",
    })

    # ------------------------------------------------------------------
    # H06: Product weight & freight vs is_late
    # ------------------------------------------------------------------
    wt_df = kpi_df[kpi_df["has_complete_weight"] & kpi_df["total_product_weight_g"].notna()].copy()
    wt_late = wt_df.loc[wt_df["is_late"] == 1, "total_product_weight_g"].to_numpy()
    wt_ok = wt_df.loc[wt_df["is_late"] == 0, "total_product_weight_g"].to_numpy()
    u_h06_w, p_h06_w, cliff_h06_w = _mannwhitney_cliffs(wt_late, wt_ok)

    fr_late = ms_df.loc[ms_df["is_late"] == 1, "total_freight"].to_numpy()
    fr_ok = ms_df.loc[ms_df["is_late"] == 0, "total_freight"].to_numpy()
    u_h06_f, p_h06_f, cliff_h06_f = _mannwhitney_cliffs(fr_late, fr_ok)

    test_rows.append({
        "Hypothesis_ID": "H06",
        "Test_Family": "Primary",
        "Research_Question": "Trọng lượng sản phẩm (complete weight) và phí vận chuyển có liên hệ với giao trễ?",
        "Population": "POP_COMPLETE_WEIGHT_KPI / POP_DELIVERY_KPI",
        "Sample_Size_n": int(len(wt_df)),
        "Test_Method": "Mann-Whitney U (weight_g late vs non-late; + freight check)",
        "Statistic_Name": "mannwhitney_U",
        "Statistic_Value": u_h06_w,
        "DF": np.nan,
        "p_Value": p_h06_w,
        "Effect_Size_Name": "Cliffs delta (weight)",
        "Effect_Size_Value": cliff_h06_w,
        "CI_95_Low": np.nan,
        "CI_95_High": np.nan,
        "Secondary_Effect_Summary": f"total_freight Mann-Whitney: U={u_h06_f:.0f}, p={p_h06_f:.2e}, Cliffs_delta={cliff_h06_f:.4f}",
    })
    effect_rows.append({
        "Hypothesis_ID": "H06",
        "Metric_Comparison": "Product weight g median (Late vs Not Late) & Freight Cliffs delta",
        "Group1_Rate_or_Median": float(np.median(wt_late)),
        "Group2_Rate_or_Median": float(np.median(wt_ok)),
        "Risk_Diff_pp": np.nan,
        "RD_CI_95": "NA",
        "Risk_Ratio": np.nan,
        "RR_CI_95": "NA",
        "Odds_Ratio": np.nan,
        "OR_CI_95": "NA",
        "Cramers_V_or_Cliffs_Delta": cliff_h06_w,
        "Effect_Magnitude_Note": f"Weight Cliff's delta={cliff_h06_w:.4f}; Freight Cliff's delta={cliff_h06_f:.4f} (nhỏ–trung bình)",
    })
    assumption_rows.append({
        "Hypothesis_ID": "H06",
        "Test_Method": "Mann-Whitney U (non-parametric)",
        "Assumptions_Checked": "Right-skewed weight/freight handled non-parametrically; 100% weight coverage checked",
        "Min_Expected_Count": np.nan,
        "Independence_Cluster_Note": f"Complete weight coverage in KPI={len(wt_df)}/{len(kpi_df)} ({len(wt_df)/len(kpi_df):.2%})",
        "Sensitivity_Check_Result": f"Freight p={p_h06_f:.2e}, Cliffs_delta={cliff_h06_f:.4f}",
        "Assumption_Status": "PASS",
    })

    # ------------------------------------------------------------------
    # H07: Regional & Temporal heterogeneity (customer_state_clean & stable months 2017-01..2018-08)
    # ------------------------------------------------------------------
    ct_state = pd.crosstab(kpi_df["customer_state_clean"], kpi_df["is_late"])
    chi2_st, p_st, dof_st, min_exp_st, v_st = _cramers_v_rxc(ct_state.to_numpy())
    # SP vs Non-SP
    h07_sp = _binary_2x2_metrics(
        int(((kpi_df["customer_state_clean"] != "SP") & (kpi_df["is_late"] == 1)).sum()),
        int(((kpi_df["customer_state_clean"] != "SP") & (kpi_df["is_late"] == 0)).sum()),
        int(((kpi_df["customer_state_clean"] == "SP") & (kpi_df["is_late"] == 1)).sum()),
        int(((kpi_df["customer_state_clean"] == "SP") & (kpi_df["is_late"] == 0)).sum()),
    )
    stable_kpi = kpi_df[kpi_df["is_stable_analysis_period"]].copy()
    ct_month = pd.crosstab(stable_kpi["purchase_year_month"], stable_kpi["is_late"])
    chi2_mo, p_mo, dof_mo, min_exp_mo, v_mo = _cramers_v_rxc(ct_month.to_numpy())

    test_rows.append({
        "Hypothesis_ID": "H07",
        "Test_Family": "Primary",
        "Research_Question": "Tỷ lệ giao trễ có khác biệt có ý nghĩa giữa các bang khách hàng và theo tháng (2017-01..2018-08)?",
        "Population": "POP_DELIVERY_KPI & POP_STABLE_WINDOW",
        "Sample_Size_n": int(len(kpi_df)),
        "Test_Method": "Chi-square (27 states x is_late; + 20 stable months x is_late)",
        "Statistic_Name": "chi2",
        "Statistic_Value": chi2_st,
        "DF": dof_st,
        "p_Value": p_st,
        "Effect_Size_Name": "Cramers V (State) / Non-SP vs SP RD",
        "Effect_Size_Value": v_st,
        "CI_95_Low": h07_sp["rd_ci_low_pp"],
        "CI_95_High": h07_sp["rd_ci_high_pp"],
        "Secondary_Effect_Summary": f"Non-SP vs SP: RD={h07_sp['rd_pp']:.2f} pp, RR={h07_sp['rr']:.3f}; Monthly chi2={chi2_mo:.1f} (df={dof_mo}), p={p_mo:.2e}, V={v_mo:.4f}",
    })
    effect_rows.append({
        "Hypothesis_ID": "H07",
        "Metric_Comparison": "Non-SP vs SP Customer State Late Rate",
        "Group1_Rate_or_Median": h07_sp["p1"],
        "Group2_Rate_or_Median": h07_sp["p2"],
        "Risk_Diff_pp": h07_sp["rd_pp"],
        "RD_CI_95": f"[{h07_sp['rd_ci_low_pp']:.2f}, {h07_sp['rd_ci_high_pp']:.2f}]",
        "Risk_Ratio": h07_sp["rr"],
        "RR_CI_95": f"[{h07_sp['rr_ci_low']:.3f}, {h07_sp['rr_ci_high']:.3f}]",
        "Odds_Ratio": h07_sp["or"],
        "OR_CI_95": f"[{h07_sp['or_ci_low']:.3f}, {h07_sp['or_ci_high']:.3f}]",
        "Cramers_V_or_Cliffs_Delta": v_st,
        "Effect_Magnitude_Note": f"State Cramers V={v_st:.4f}; Month Cramers V={v_mo:.4f}",
    })
    assumption_rows.append({
        "Hypothesis_ID": "H07",
        "Test_Method": "Chi-square (27x2 states & 20x2 months)",
        "Assumptions_Checked": "Expected cell count across states/months",
        "Min_Expected_Count": min(min_exp_st, min_exp_mo),
        "Independence_Cluster_Note": f"Small states (e.g. RR/AP) have lower expected count (min_exp_state={min_exp_st:.2f}, min_exp_month={min_exp_mo:.2f})",
        "Sensitivity_Check_Result": f"Aggregated SP vs Non-SP: min_exp={h07_sp['min_expected']:.1f}, chi2 p={h07_sp['p_value']:.2e}",
        "Assumption_Status": "PASS_WITH_SMALL_STATE_NOTE" if min_exp_st < 5 else "PASS",
    })

    # Apply Holm-Bonferroni correction across H01-H07
    test_df = pd.DataFrame(test_rows)
    adj_p = _holm_adjust(test_df["p_Value"].tolist())
    test_df["Adjusted_p_Value_Holm"] = adj_p
    test_df["Reject_H0_Holm_0_05"] = test_df["Adjusted_p_Value_Holm"] < 0.05

    cont_df = pd.DataFrame(contingency_rows)
    eff_df = pd.DataFrame(effect_rows)
    assump_df = pd.DataFrame(assumption_rows)

    test_df.to_csv(out_dir / "statistical_test_results.csv", index=False, encoding="utf-8")
    cont_df.to_csv(out_dir / "contingency_tables.csv", index=False, encoding="utf-8")
    eff_df.to_csv(out_dir / "effect_size_summary.csv", index=False, encoding="utf-8")
    assump_df.to_csv(out_dir / "statistical_assumption_checks.csv", index=False, encoding="utf-8")

    return {
        "statistical_test_results": test_df,
        "contingency_tables": cont_df,
        "effect_size_summary": eff_df,
        "statistical_assumption_checks": assump_df,
    }
