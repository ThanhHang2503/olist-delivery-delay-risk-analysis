"""SHAP Additivity & Cross-Level Sum Conservation Verification (TASK 10.4.6 & 10.5.6)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.utils.paths import resolve_project_path


def compute_additivity_and_conservation(
    base_value: float,
    probs: np.ndarray,
    shap_563: np.ndarray,
    shap_66: np.ndarray,
    shap_8: np.ndarray,
    cohort_label: str,
    tolerance: float = 1e-6,
) -> dict[str, float | int | str]:
    """Verify Base + Sum(SHAP_563) == Prob AND Sum(SHAP_563) == Sum(SHAP_66) == Sum(SHAP_8)."""
    s563 = shap_563.sum(axis=1)
    s66 = shap_66.sum(axis=1)
    s8 = shap_8.sum(axis=1)
    add_err = np.abs(base_value + s563 - probs)
    cons_563_66 = np.abs(s563 - s66)
    cons_66_8 = np.abs(s66 - s8)
    n_fail = int(np.sum((add_err > tolerance) | (cons_563_66 > tolerance) | (cons_66_8 > tolerance)))
    return {
        "Cohort": cohort_label,
        "N_Orders": int(len(probs)),
        "Base_Value": float(base_value),
        "Mean_Additivity_Error": float(np.mean(add_err)),
        "Median_Additivity_Error": float(np.median(add_err)),
        "P95_Additivity_Error": float(np.quantile(add_err, 0.95)),
        "Max_Additivity_Error": float(np.max(add_err)),
        "Max_Conservation_Diff_563_vs_66": float(np.max(cons_563_66)),
        "Max_Conservation_Diff_66_vs_8": float(np.max(cons_66_8)),
        "Tolerance": float(tolerance),
        "Failed_Cases": n_fail,
        "Status": "PASS" if n_fail == 0 else "FAIL",
    }
