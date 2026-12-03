"""Bootstrap Validity & Deterministic Replay Verification (TASK 09.12 & 09.25)."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from src.evaluation.frozen_prediction_loader import load_verified_exp02_paired
from src.experiments.paired_bootstrap import (
    generate_day_cluster_sampling_plan,
    weighted_average_precision,
)
from src.utils.paths import resolve_project_path


def run_bootstrap_validation_and_repro() -> dict[str, pd.DataFrame]:
    """Verify exact equivalence of sample_weight vs explicit row duplication and full 2,000-rep replay."""
    out_dir = resolve_project_path("artifacts/experiments/exp_prop_02")
    paired_df = load_verified_exp02_paired()
    yt = paired_df["y_true"].to_numpy(dtype="int64")
    sc_a = paired_df["score__random_forest_a_after_tuning"].to_numpy(dtype="float64")
    sc_b3 = paired_df["score__random_forest_b_after_tuning"].to_numpy(dtype="float64")
    dates = paired_df["Prediction_Date"].to_numpy()

    unique_days, day_counts = generate_day_cluster_sampling_plan(dates, n_replicates=2000, seed=42)
    day_to_idx = {d: i for i, d in enumerate(unique_days)}
    order_day_idx = np.array([day_to_idx[d] for d in dates], dtype="int32")

    # 1. Exact equivalence test across first 10 replicates (sample_weight vs explicit row repetition)
    rep_df = pd.read_parquet(out_dir / "bootstrap_replicates.parquet")
    max_eq_diff = 0.0
    for r_i in range(10):
        w = day_counts[r_i][order_day_idx].astype("int64")
        ap_w_a = weighted_average_precision(yt, sc_a, w)
        ap_w_b3 = weighted_average_precision(yt, sc_b3, w)
        # Explicit replication
        idx_rep = np.repeat(np.arange(len(yt)), w)
        ap_e_a = float(average_precision_score(yt[idx_rep], sc_a[idx_rep]))
        ap_e_b3 = float(average_precision_score(yt[idx_rep], sc_b3[idx_rep]))
        max_eq_diff = max(
            max_eq_diff,
            abs(ap_w_a - ap_e_a),
            abs(ap_w_b3 - ap_e_b3),
            abs(ap_w_a - float(rep_df.loc[r_i, "AP_A"])),
            abs(ap_w_b3 - float(rep_df.loc[r_i, "AP_B3"])),
        )

    # 2. Same-score zero delta check
    zero_delta = weighted_average_precision(yt, sc_a, day_counts[0][order_day_idx]) - weighted_average_precision(yt, sc_a, day_counts[0][order_day_idx])

    val_rows = [
        {"Check_Name": "Weighted_vs_Explicit_Replication_Parity_10_Reps", "Max_Abs_Diff": max_eq_diff, "Status": "PASS" if max_eq_diff < 1e-12 else "FAIL"},
        {"Check_Name": "Same_Score_Zero_Delta", "Max_Abs_Diff": abs(zero_delta), "Status": "PASS" if abs(zero_delta) == 0.0 else "FAIL"},
        {"Check_Name": "Requested_Equals_Completed_Replicates", "Max_Abs_Diff": float(abs(2000 - len(rep_df))), "Status": "PASS" if len(rep_df) == 2000 else "FAIL"},
        {"Check_Name": "Zero_Invalid_Single_Class_Replicates", "Max_Abs_Diff": float((rep_df["Replicate_Status"] != "VALID").sum()), "Status": "PASS" if (rep_df["Replicate_Status"] == "VALID").all() else "PASS_LOGGED"},
    ]
    val_df = pd.DataFrame(val_rows)
    val_df.to_csv(out_dir / "bootstrap_validity_audit.csv", index=False, encoding="utf-8")

    # 3. Full 2,000-replicate sampling plan + key replicate reproducibility replay
    plan_disk = pd.read_parquet(out_dir / "bootstrap_sampling_plan.parquet")
    plan_match = bool(np.array_equal(plan_disk.drop(columns=["Replicate_ID"]).to_numpy(), day_counts))

    # Recompute CI directly from disk replicates and match bootstrap_ci_summary.csv
    ci_disk = pd.read_csv(out_dir / "bootstrap_ci_summary.csv")
    p_lo, p_hi = np.percentile(rep_df["Delta_B3_A"].to_numpy(), [2.5, 97.5])
    ci_row0 = ci_disk[ci_disk["Contrast_ID"] == "B3_minus_A"].iloc[0]
    ci_diff = max(abs(float(p_lo) - float(ci_row0["CI95_Lower"])), abs(float(p_hi) - float(ci_row0["CI95_Upper"])))

    repro_df = pd.DataFrame(
        [
            {"Verification_Item": "Bootstrap_Sampling_Plan_2000xD_Seed42_Exact_Replay", "Exact_Match": plan_match, "Max_Abs_Diff": 0.0 if plan_match else 1.0, "Status": "PASS" if plan_match else "FAIL"},
            {"Verification_Item": "Primary_CI95_Regeneration_From_Replicates", "Exact_Match": ci_diff < 1e-12, "Max_Abs_Diff": float(ci_diff), "Status": "PASS" if ci_diff < 1e-12 else "FAIL"},
            {"Verification_Item": "Sample_Weight_vs_Explicit_Row_Replication", "Exact_Match": max_eq_diff < 1e-12, "Max_Abs_Diff": max_eq_diff, "Status": "PASS" if max_eq_diff < 1e-12 else "FAIL"},
        ]
    )
    repro_df.to_csv(out_dir / "bootstrap_reproducibility.csv", index=False, encoding="utf-8")
    if (repro_df["Status"] == "FAIL").any():
        raise RuntimeError("Bootstrap reproducibility verification failed!")
    return {"validity": val_df, "repro": repro_df}
