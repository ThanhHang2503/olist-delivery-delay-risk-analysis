"""Within-Class Statistical Error Profile Comparisons (TASK 09.5)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, fisher_exact, mannwhitneyu

from src.analysis.error_analysis import build_enriched_error_frame
from src.utils.paths import resolve_project_path


def _holm_adjust(pvals: list[float]) -> list[float]:
    m = len(pvals)
    if m == 0:
        return []
    indexed = sorted(enumerate(pvals), key=lambda x: x[1])
    adj = [1.0] * m
    prev_max = 0.0
    for rank, (orig_idx, p) in enumerate(indexed):
        val = min(1.0, p * (m - rank))
        prev_max = max(prev_max, val)
        adj[orig_idx] = prev_max
    return adj


def run_statistical_error_comparisons() -> pd.DataFrame:
    """Compare FN vs TP (within y_true=1) and FP vs TN (within y_true=0) with Holm correction."""
    df = build_enriched_error_frame()

    num_vars = [
        ("total_price", "T1_ORDER_INPUT"),
        ("total_freight", "T1_ORDER_INPUT"),
        ("freight_ratio", "T1_ORDER_INPUT"),
        ("n_items", "T1_ORDER_INPUT"),
        ("primary_seller_distance_km", "T1_GEO_PROXY"),
        ("remaining_promised_delivery_time_at_t1_days", "T1_PROMISED_LEAD_TIME"),
        ("approval_time_hours", "T1_APPROVAL_DURATION"),
        ("delivery_delay_days", "POST_OUTCOME_ANALYSIS_ONLY"),
    ]
    contrasts = [
        ("FN_vs_TP_Actual_Positive", "FN", "TP", "POST_HOC_EXPLORATORY"),
        ("FP_vs_TN_Actual_Negative", "FP", "TN", "POST_HOC_EXPLORATORY"),
    ]

    rows: list[dict[str, Any]] = []
    for family_name, grp_a_lbl, grp_b_lbl, status in contrasts:
        ga = df[df["Error_Type_OptF1"] == grp_a_lbl]
        gb = df[df["Error_Type_OptF1"] == grp_b_lbl]
        fam_indices: list[int] = []
        fam_pvals: list[float] = []

        for col, avail in num_vars:
            if col not in df.columns:
                continue
            xa = pd.to_numeric(ga[col], errors="coerce").dropna().to_numpy(dtype="float64")
            xb = pd.to_numeric(gb[col], errors="coerce").dropna().to_numpy(dtype="float64")
            if len(xa) < 10 or len(xb) < 10:
                continue
            stat, p_val = mannwhitneyu(xa, xb, alternative="two-sided")
            # Rank-biserial correlation derived cleanly from Mann-Whitney U
            r_rb = float(1.0 - (2.0 * stat) / (len(xa) * len(xb)))
            smd = float((np.mean(xa) - np.mean(xb)) / np.sqrt(0.5 * (np.var(xa, ddof=1) + np.var(xb, ddof=1)) + 1e-12))
            idx = len(rows)
            fam_indices.append(idx)
            fam_pvals.append(float(p_val))
            rows.append(
                {
                    "Hypothesis_Family": family_name,
                    "Feature": col,
                    "Feature_Type": "Numeric",
                    "Availability_Group": avail,
                    "Group_A": grp_a_lbl,
                    "Group_B": grp_b_lbl,
                    "N_A": len(xa),
                    "N_B": len(xb),
                    "Summary_A_Median_Or_Rate": float(np.median(xa)),
                    "Summary_B_Median_Or_Rate": float(np.median(xb)),
                    "Diff_A_Minus_B": float(np.median(xa) - np.median(xb)),
                    "Test_Used": "Mann-Whitney U (rank-biserial + SMD; non-causal)",
                    "Effect_Size_Name": "rank_biserial_r | SMD",
                    "Effect_Size_Value": r_rb,
                    "Secondary_Effect_Size": smd,
                    "Raw_P_Value": float(p_val),
                    "Holm_Adjusted_P": np.nan,
                    "Significant_Alpha05_Holm": False,
                    "Epistemic_Status": status,
                }
            )

        # Categorical binary flags
        for col, cat_val in [("is_multi_seller", 1), ("missing_distance_flag", 1), ("is_purchase_weekend", 1)]:
            if col not in df.columns:
                continue
            a_pos = int((ga[col] == cat_val).sum())
            a_neg = int(len(ga) - a_pos)
            b_pos = int((gb[col] == cat_val).sum())
            b_neg = int(len(gb) - b_pos)
            ct = np.array([[a_pos, a_neg], [b_pos, b_neg]])
            chi2_stat, p_chi, _, expected = chi2_contingency(ct)
            if (expected < 5).any():
                odds_r, p_val = fisher_exact(ct)
                test_used = "Fisher Exact Test (min expected < 5)"
            else:
                p_val = p_chi
                odds_r = ((a_pos + 0.5) * (b_neg + 0.5)) / ((a_neg + 0.5) * (b_pos + 0.5))
                test_used = "Chi-square (2x2) + Cramers V / OR"
            cramers_v = float(np.sqrt(chi2_stat / max(ct.sum(), 1)))
            idx = len(rows)
            fam_indices.append(idx)
            fam_pvals.append(float(p_val))
            rows.append(
                {
                    "Hypothesis_Family": family_name,
                    "Feature": col,
                    "Feature_Type": "Binary_Categorical",
                    "Availability_Group": "T1_ORDER_OR_GEO",
                    "Group_A": grp_a_lbl,
                    "Group_B": grp_b_lbl,
                    "N_A": len(ga),
                    "N_B": len(gb),
                    "Summary_A_Median_Or_Rate": a_pos / max(len(ga), 1),
                    "Summary_B_Median_Or_Rate": b_pos / max(len(gb), 1),
                    "Diff_A_Minus_B": (a_pos / max(len(ga), 1)) - (b_pos / max(len(gb), 1)),
                    "Test_Used": test_used,
                    "Effect_Size_Name": "Cramers_V | Odds_Ratio",
                    "Effect_Size_Value": cramers_v,
                    "Secondary_Effect_Size": float(odds_r),
                    "Raw_P_Value": float(p_val),
                    "Holm_Adjusted_P": np.nan,
                    "Significant_Alpha05_Holm": False,
                    "Epistemic_Status": status,
                }
            )

        adj_p = _holm_adjust(fam_pvals)
        for idx, p_adj in zip(fam_indices, adj_p):
            rows[idx]["Holm_Adjusted_P"] = p_adj
            rows[idx]["Significant_Alpha05_Holm"] = bool(p_adj < 0.05)

    out_df = pd.DataFrame(rows)
    out_p = resolve_project_path("artifacts/error_analysis/advanced/error_statistical_comparisons.csv")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(out_p, index=False, encoding="utf-8")
    return out_df
