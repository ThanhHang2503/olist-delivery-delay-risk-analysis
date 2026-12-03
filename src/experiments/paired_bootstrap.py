"""Paired Day-Cluster Bootstrap (2,000 Replicates, DEC-043) & Moving-Block Sensitivity (TASK 09.12-09.13)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from src.evaluation.frozen_prediction_loader import load_verified_exp02_paired
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def weighted_average_precision(y_true: np.ndarray, y_score: np.ndarray, weights: np.ndarray) -> float:
    """Exact weighted Average Precision identical to duplicating each order by its integer multiplicity."""
    mask = weights > 0
    if not mask.any():
        return np.nan
    yt_m = y_true[mask]
    ys_m = y_score[mask]
    w_m = weights[mask]
    pos_w = float(w_m[yt_m == 1].sum())
    neg_w = float(w_m[yt_m == 0].sum())
    if pos_w <= 0 or neg_w <= 0:
        return np.nan
    return float(average_precision_score(yt_m, ys_m, sample_weight=w_m))


def generate_day_cluster_sampling_plan(
    dates: np.ndarray,
    n_replicates: int = 2000,
    seed: int = 42,
) -> tuple[list[str], np.ndarray]:
    """Deterministically generate day-level sampling counts matrix (n_replicates x n_unique_days)."""
    unique_days = sorted(pd.unique(dates).tolist())
    n_days = len(unique_days)
    rng = np.random.default_rng(seed)
    day_counts = np.zeros((n_replicates, n_days), dtype="int32")
    for rep_idx in range(n_replicates):
        sampled = rng.integers(0, n_days, size=n_days)
        day_counts[rep_idx] = np.bincount(sampled, minlength=n_days)
    return unique_days, day_counts


def run_paired_bootstrap(resume: bool = True) -> dict[str, Any]:
    """Execute 2,000 paired day-cluster bootstrap replicates (DEC-043) + exploratory 7-day moving block."""
    cfg = load_yaml_config("configs/bootstrap_config.yaml")["bootstrap"]
    n_rep = int(cfg["n_replicates"])
    seed = int(cfg["random_seed"])
    prac_thr = float(cfg["practical_improvement_threshold_delta_ap"])

    out_dir = resolve_project_path("artifacts/experiments/exp_prop_02")
    out_dir.mkdir(parents=True, exist_ok=True)
    boot_dir = resolve_project_path("artifacts/bootstrap")
    boot_dir.mkdir(parents=True, exist_ok=True)

    paired_df = load_verified_exp02_paired()
    yt = paired_df["y_true"].to_numpy(dtype="int64")
    scores = {
        "A": paired_df["score__random_forest_a_after_tuning"].to_numpy(dtype="float64"),
        "B1": paired_df["score__exp02_ablation_rf_b1"].to_numpy(dtype="float64"),
        "B2": paired_df["score__exp02_ablation_rf_b2"].to_numpy(dtype="float64"),
        "B3": paired_df["score__random_forest_b_after_tuning"].to_numpy(dtype="float64"),
    }
    dates = paired_df["Prediction_Date"].to_numpy()

    unique_days, day_counts = generate_day_cluster_sampling_plan(dates, n_replicates=n_rep, seed=seed)
    day_to_idx = {d: i for i, d in enumerate(unique_days)}
    order_day_idx = np.array([day_to_idx[d] for d in dates], dtype="int32")

    # Save config & deterministic sampling plan
    cfg_payload = {
        "protocol_id": cfg["protocol_id"],
        "sampling_unit": cfg["sampling_unit"],
        "sampling_scheme": cfg["sampling_scheme"],
        "n_replicates": n_rep,
        "random_seed": seed,
        "confidence_level": float(cfg["confidence_level"]),
        "ci_method": cfg["ci_method"],
        "practical_threshold": prac_thr,
        "n_unique_prediction_days": len(unique_days),
        "n_test_orders": len(paired_df),
    }
    (out_dir / "bootstrap_config.json").write_text(json.dumps(cfg_payload, indent=2), encoding="utf-8")

    plan_df = pd.DataFrame(day_counts, columns=[f"day_{d}" for d in unique_days])
    plan_df.insert(0, "Replicate_ID", np.arange(1, n_rep + 1))
    plan_df.to_parquet(out_dir / "bootstrap_sampling_plan.parquet", index=False)

    # Atomic resume support
    rep_path = out_dir / "bootstrap_replicates.parquet"
    canonical_boot_path = boot_dir / "exp02_bootstrap_replicates.parquet"
    existing_rows: dict[int, dict[str, Any]] = {}
    if resume and rep_path.exists():
        prev_df = pd.read_parquet(rep_path)
        for rec in prev_df.to_dict(orient="records"):
            existing_rows[int(rec["Replicate_ID"])] = rec

    rows: list[dict[str, Any]] = []
    for rep_i in range(n_rep):
        rep_id = rep_i + 1
        if rep_id in existing_rows and existing_rows[rep_id].get("Random_Seed_Reference") == seed:
            rows.append(existing_rows[rep_id])
            continue
        dc = day_counts[rep_i]
        weights = dc[order_day_idx].astype("int64")
        s_ord = int(weights.sum())
        pos_w = int(weights[yt == 1].sum())
        neg_w = int(weights[yt == 0].sum())

        ap_a = weighted_average_precision(yt, scores["A"], weights)
        ap_b1 = weighted_average_precision(yt, scores["B1"], weights)
        ap_b2 = weighted_average_precision(yt, scores["B2"], weights)
        ap_b3 = weighted_average_precision(yt, scores["B3"], weights)

        is_valid = not (np.isnan(ap_a) or np.isnan(ap_b1) or np.isnan(ap_b2) or np.isnan(ap_b3))
        rows.append(
            {
                "Replicate_ID": rep_id,
                "Random_Seed_Reference": seed,
                "Sampled_Day_Count": int(dc.sum()),
                "Unique_Sampled_Day_Count": int((dc > 0).sum()),
                "Sampled_Order_Count": s_ord,
                "Positive_Count": pos_w,
                "Negative_Count": neg_w,
                "AP_A": ap_a,
                "AP_B1": ap_b1,
                "AP_B2": ap_b2,
                "AP_B3": ap_b3,
                "Delta_B1_A": ap_b1 - ap_a if is_valid else np.nan,
                "Delta_B2_A": ap_b2 - ap_a if is_valid else np.nan,
                "Delta_B3_A": ap_b3 - ap_a if is_valid else np.nan,
                "Delta_B3_B1": ap_b3 - ap_b1 if is_valid else np.nan,
                "Delta_B3_B2": ap_b3 - ap_b2 if is_valid else np.nan,
                "Replicate_Status": "VALID" if is_valid else "INVALID_SINGLE_CLASS",
            }
        )

    rep_df = pd.DataFrame(rows).sort_values("Replicate_ID").reset_index(drop=True)
    rep_df.to_parquet(rep_path, index=False)
    rep_df.to_parquet(canonical_boot_path, index=False)

    # Compute Original Point Estimates & Percentile CIs cleanly
    valid_df = rep_df[rep_df["Replicate_Status"] == "VALID"]
    orig_ap = {k: float(average_precision_score(yt, scores[k])) for k in ["A", "B1", "B2", "B3"]}
    contrast_specs = [
        ("B3_minus_A", "Delta_B3_A", orig_ap["B3"] - orig_ap["A"], "PRIMARY_CONFIRMATORY", "EXP_02_FINAL_PRE_TEST_PROTOCOL + DEC-043"),
        ("B1_minus_A", "Delta_B1_A", orig_ap["B1"] - orig_ap["A"], "SECONDARY_MARGINAL_CI", "EXP_02_FINAL_PRE_TEST_PROTOCOL"),
        ("B2_minus_A", "Delta_B2_A", orig_ap["B2"] - orig_ap["A"], "SECONDARY_MARGINAL_CI", "EXP_02_FINAL_PRE_TEST_PROTOCOL"),
        ("B3_minus_B1", "Delta_B3_B1", orig_ap["B3"] - orig_ap["B1"], "SECONDARY_MARGINAL_CI", "EXP_02_FINAL_PRE_TEST_PROTOCOL"),
        ("B3_minus_B2", "Delta_B3_B2", orig_ap["B3"] - orig_ap["B2"], "SECONDARY_MARGINAL_CI", "EXP_02_FINAL_PRE_TEST_PROTOCOL"),
    ]

    ci_rows = []
    for cid, col, pt_est, role, src in contrast_specs:
        vals = valid_df[col].to_numpy(dtype="float64")
        ci_lo, ci_hi = np.percentile(vals, [2.5, 97.5])
        ci_rows.append(
            {
                "Contrast_ID": cid,
                "Contrast_Role": role,
                "Sampling_Scheme": "paired_day_cluster_bootstrap",
                "Requested_Replicates": n_rep,
                "Valid_Replicates": len(valid_df),
                "Invalid_Replicates": len(rep_df) - len(valid_df),
                "Original_Point_Estimate": pt_est,
                "Bootstrap_Mean": float(np.mean(vals)),
                "Bootstrap_Median": float(np.median(vals)),
                "Bootstrap_SE": float(np.std(vals, ddof=1)),
                "CI95_Lower": float(ci_lo),
                "CI95_Upper": float(ci_hi),
                "Point_Estimate_Meets_0005": bool(pt_est >= prac_thr),
                "CI_Excludes_Zero": bool((ci_lo > 0.0) or (ci_hi < 0.0)),
                "CI_Strictly_Positive": bool(ci_lo > 0.0),
                "CI_Strictly_Negative": bool(ci_hi < 0.0),
                "CI_Lower_Meets_0005": bool(ci_lo >= prac_thr),
                "CI_Upper_Below_0005": bool(ci_hi < prac_thr),
                "Epistemic_Status": "PRE_REGISTERED_CONFIRMATORY" if cid == "B3_minus_A" else "PRE_REGISTERED_MARGINAL_CI_UNADJUSTED",
                "Protocol_Reference": src,
            }
        )
    ci_df = pd.DataFrame(ci_rows)
    ci_df.to_csv(out_dir / "bootstrap_ci_summary.csv", index=False, encoding="utf-8")

    # Exploratory 7-day moving block bootstrap sensitivity (W56 transparent distinction!)
    mb_cfg = cfg["exploratory_moving_block"]
    if bool(mb_cfg.get("enabled", True)):
        blk_len = int(mb_cfg["block_length_days"])
        n_days = len(unique_days)
        n_blk_draws = int(np.ceil(n_days / blk_len))
        rng_mb = np.random.default_rng(seed + 1000)
        mb_deltas = {col: [] for _, col, _, _, _ in contrast_specs}
        for _ in range(int(mb_cfg["n_replicates"])):
            starts = rng_mb.integers(0, max(1, n_days - blk_len + 1), size=n_blk_draws)
            sel_days = np.concatenate([np.arange(s, s + blk_len) for s in starts])[:n_days] % n_days
            dc = np.bincount(sel_days, minlength=n_days)
            w_mb = dc[order_day_idx].astype("int64")
            ap_m = {k: weighted_average_precision(yt, scores[k], w_mb) for k in ["A", "B1", "B2", "B3"]}
            if not any(np.isnan(v) for v in ap_m.values()):
                mb_deltas["Delta_B3_A"].append(ap_m["B3"] - ap_m["A"])
                mb_deltas["Delta_B1_A"].append(ap_m["B1"] - ap_m["A"])
                mb_deltas["Delta_B2_A"].append(ap_m["B2"] - ap_m["A"])
                mb_deltas["Delta_B3_B1"].append(ap_m["B3"] - ap_m["B1"])
                mb_deltas["Delta_B3_B2"].append(ap_m["B3"] - ap_m["B2"])

        mb_rows = []
        for cid, col, pt_est, _, _ in contrast_specs:
            vals = np.asarray(mb_deltas[col], dtype="float64")
            lo, hi = np.percentile(vals, [2.5, 97.5])
            mb_rows.append(
                {
                    "Contrast_ID": cid,
                    "Sampling_Scheme": f"POST_HOC_EXPLORATORY_moving_block_{blk_len}d",
                    "Block_Length_Days": blk_len,
                    "Valid_Replicates": len(vals),
                    "Original_Point_Estimate": pt_est,
                    "Bootstrap_Mean": float(np.mean(vals)),
                    "Bootstrap_SE": float(np.std(vals, ddof=1)),
                    "CI95_Lower": float(lo),
                    "CI95_Upper": float(hi),
                    "Epistemic_Status": "POST_HOC_EXPLORATORY",
                }
            )
        pd.DataFrame(mb_rows).to_csv(out_dir / "exploratory_moving_block_bootstrap_summary.csv", index=False, encoding="utf-8")

    # Save honest empirical conclusion payload for EXP-PROP-02
    prim = ci_df[ci_df["Contrast_ID"] == "B3_minus_A"].iloc[0]
    if bool(prim["CI_Strictly_Positive"]) and bool(prim["CI_Lower_Meets_0005"]):
        outcome_class = "CONFIRMED_POSITIVE_PRACTICAL"
    elif bool(prim["CI_Strictly_Positive"]):
        outcome_class = "POSITIVE_BELOW_PRACTICAL_THRESHOLD"
    elif bool(prim["CI_Strictly_Negative"]):
        outcome_class = "NEGATIVE_DEGRADATION_IN_TEST_COHORT"
    else:
        outcome_class = "INCONCLUSIVE_CI_INCLUDES_ZERO"

    concl = {
        "protocol_id": "EXP-PROP-02",
        "dec_reference": "DEC-043",
        "primary_contrast": "B3 - A",
        "original_delta_ap": float(prim["Original_Point_Estimate"]),
        "ci95_lower": float(prim["CI95_Lower"]),
        "ci95_upper": float(prim["CI95_Upper"]),
        "practical_threshold": prac_thr,
        "point_estimate_meets_practical": bool(prim["Point_Estimate_Meets_0005"]),
        "ci_excludes_zero": bool(prim["CI_Excludes_Zero"]),
        "ci_upper_below_practical": bool(prim["CI_Upper_Below_0005"]),
        "statistical_outcome_classification": outcome_class,
        "hypothesis_h1_supported": False if outcome_class != "CONFIRMED_POSITIVE_PRACTICAL" else True,
        "main_model_kept_unchanged": "random_forest_a_after_tuning",
        "n_unique_prediction_days": len(unique_days),
        "valid_replicates": int(prim["Valid_Replicates"]),
    }
    (out_dir / "exp02_conclusion.json").write_text(json.dumps(concl, indent=2), encoding="utf-8")
    return {"replicates": rep_df, "ci_summary": ci_df, "conclusion": concl}
