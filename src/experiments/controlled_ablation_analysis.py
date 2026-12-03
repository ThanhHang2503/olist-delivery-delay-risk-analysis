"""Controlled Ablation A/B1/B2/B3 Point Estimates, Contrasts & Optimized A/B Separation (TASK 09.11)."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

from src.evaluation.classification_metrics import compute_threshold_metrics
from src.evaluation.frozen_prediction_loader import load_verified_exp02_paired
from src.utils.paths import resolve_project_path


def run_controlled_ablation_analysis() -> dict[str, pd.DataFrame]:
    """Compute exact unrounded point estimates, primary/secondary contrasts, and optimized A/B summary."""
    out_dir = resolve_project_path("artifacts/experiments/exp_prop_02")
    out_dir.mkdir(parents=True, exist_ok=True)

    abl_lock = json.loads(
        resolve_project_path("models/experiments/exp_prop_02/controlled_ablation_lock.json").read_text(encoding="utf-8")
    )
    paired_df = load_verified_exp02_paired()
    yt = paired_df["y_true"].to_numpy(dtype="int64")

    variant_map = [
        ("A", "score__random_forest_a_after_tuning", 66, 0, 0),
        ("B1", "score__exp02_ablation_rf_b1", 82, 16, 0),
        ("B2", "score__exp02_ablation_rf_b2", 77, 0, 11),
        ("B3", "score__random_forest_b_after_tuning", 93, 16, 11),
    ]

    pe_rows = []
    ap_map: dict[str, float] = {}
    for var, score_col, n_tot_f, n_sh, n_rh in variant_map:
        v_info = abl_lock["variants"][var]
        ys = paired_df[score_col].to_numpy(dtype="float64")
        thr = float(v_info["Locked_Opt_Threshold"])
        ap = float(average_precision_score(yt, ys))
        roc = float(roc_auc_score(yt, ys))
        brier = float(np.mean((ys - yt) ** 2))
        tm = compute_threshold_metrics(yt, ys, threshold=thr)
        ap_map[var] = ap
        pe_rows.append(
            {
                "Ablation_Variant": var,
                "Model_ID": v_info["Model_ID"],
                "Base_Features": 66,
                "Seller_History_Features": n_sh,
                "Route_History_Features": n_rh,
                "Total_Input_Features": n_tot_f,
                "Hyperparameters_Fixed_RAND_A_19": True,
                "Pipeline_SHA256": v_info["Pipeline_SHA256"],
                "Locked_Opt_Threshold": thr,
                "Test_N": len(yt),
                "Test_Positives": int(yt.sum()),
                "Test_AP": ap,
                "Test_ROC_AUC": roc,
                "Test_Brier_Score": brier,
                "Test_Precision_Pos": float(tm["precision_positive"]),
                "Test_Recall_Pos": float(tm["recall_positive"]),
                "Test_F1_Pos": float(tm["f1_positive"]),
                "Alert_Rate": float((tm["tp"] + tm["fp"]) / len(yt)),
            }
        )
    pe_df = pd.DataFrame(pe_rows)
    pe_df.to_csv(out_dir / "controlled_ablation_point_estimates.csv", index=False, encoding="utf-8")

    # Contrasts (Primary: B3 - A; Secondary: B1 - A, B2 - A, B3 - B1, B3 - B2 + descriptive interaction)
    contrasts = [
        ("PRIMARY_CONTRAST", "B3_minus_A", ap_map["B3"] - ap_map["A"], "Total Effect of All 27 Historical Features (Seller + Route)"),
        ("SECONDARY_CONTRAST", "B1_minus_A", ap_map["B1"] - ap_map["A"], "Incremental Effect of 16 Seller History Features"),
        ("SECONDARY_CONTRAST", "B2_minus_A", ap_map["B2"] - ap_map["A"], "Incremental Effect of 11 Route History Features"),
        ("SECONDARY_CONTRAST", "B3_minus_B1", ap_map["B3"] - ap_map["B1"], "Marginal Effect of Adding Route History on top of Seller History"),
        ("SECONDARY_CONTRAST", "B3_minus_B2", ap_map["B3"] - ap_map["B2"], "Marginal Effect of Adding Seller History on top of Route History"),
        ("DESCRIPTIVE_INTERACTION", "B3_minus_B1_minus_B2_plus_A", ap_map["B3"] - ap_map["B1"] - ap_map["B2"] + ap_map["A"], "Descriptive non-linear AP interaction term (NOT causal)"),
    ]
    c_df = pd.DataFrame(
        [
            {
                "Contrast_Role": role,
                "Contrast_ID": cid,
                "Delta_AP_Point_Estimate": val,
                "Meets_Practical_Threshold_0005": val >= 0.005,
                "Interpretation_Note": note,
            }
            for role, cid, val, note in contrasts
        ]
    )
    c_df.to_csv(out_dir / "controlled_ablation_contrasts.csv", index=False, encoding="utf-8")

    # Separate Optimized Feature Set A vs B Comparison (Hyperparameters tuned per feature set in TASK 07)
    opt_ab = pd.read_csv(resolve_project_path("artifacts/metrics/final_evaluation/test_feature_set_ab_comparison.csv"))
    opt_ab["Comparison_Protocol"] = "OPTIMIZED_PER_FEATURE_SET_TUNED_SEPARATELY_NOT_FIXED_HP_ABLATION"
    opt_ab.to_csv(out_dir / "optimized_ab_comparison.csv", index=False, encoding="utf-8")

    return {"point_estimates": pe_df, "contrasts": c_df, "optimized_ab": opt_ab}
