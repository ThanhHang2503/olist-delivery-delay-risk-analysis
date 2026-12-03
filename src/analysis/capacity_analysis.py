"""Capacity-Based Risk Ranking Sensitivity (POST_HOC_EXPLORATORY) (TASK 09.7)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.evaluation.frozen_prediction_loader import load_verified_error_population
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def run_capacity_analysis() -> pd.DataFrame:
    """Rank Test cohort strictly by (Y_Score_Main desc, order_id asc) across hypothetical Top-K capacities."""
    sens_cfg = load_yaml_config("configs/sensitivity_config.yaml")["sensitivity"]
    rates = [float(r) for r in sens_cfg["capacity_rates_post_hoc"]]
    df = load_verified_error_population()

    # Deterministic tie-breaker strictly on order_id (NEVER y_true)
    ranked = df.sort_values(by=["Y_Score_Main", "order_id"], ascending=[False, True]).reset_index(drop=True)
    n_total = len(ranked)
    total_pos = int(ranked["y_true"].sum())
    base_prev = total_pos / n_total

    rows = []
    for rate in rates:
        k = int(round(rate * n_total))
        top_k = ranked.iloc[:k]
        detected = int(top_k["y_true"].sum())
        false_alarms = k - detected
        prec_k = detected / max(k, 1)
        rec_k = detected / max(total_pos, 1)
        lift_k = prec_k / base_prev
        min_score_k = float(top_k["Y_Score_Main"].iloc[-1]) if k > 0 else np.nan
        expected_random_pos = base_prev * k

        rows.append(
            {
                "Capacity_Rate": rate,
                "K_Orders": k,
                "Cutoff_Min_Score_In_TopK": min_score_k,
                "Tie_Break_Rule": "order_id_ascending (independent of y_true)",
                "Total_Positives_In_Test": total_pos,
                "Test_Baseline_Prevalence": base_prev,
                "Detected_Positives": detected,
                "False_Alarms": false_alarms,
                "Remaining_Missed_Positives": total_pos - detected,
                "Precision_At_K": prec_k,
                "Recall_At_K": rec_k,
                "Cumulative_Gain": rec_k,
                "Lift_At_K": lift_k,
                "Expected_Random_Detected": expected_random_pos,
                "Excess_Positives_Over_Random": detected - expected_random_pos,
                "Epistemic_Status": "POST_HOC_EXPLORATORY",
                "Capacity_Caveat": "Hypothetical CSKH queue budget only; NOT actual Olist capacity or official deployment rule",
            }
        )

    out_df = pd.DataFrame(rows)
    out_p = resolve_project_path("artifacts/sensitivity/capacity_sensitivity.csv")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(out_p, index=False, encoding="utf-8")
    return out_df
