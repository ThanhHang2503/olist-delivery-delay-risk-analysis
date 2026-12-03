"""Unified Candidate Comparison, Threshold Registry, Visualizations & Pre-Test Ablation Proposal (TASK 07.17–07.26)."""

from __future__ import annotations

import hashlib
import json
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.evaluation.probability_evaluation import build_precision_recall_curve, build_roc_curve
from src.training.search_state import write_csv_atomic
from src.utils.paths import resolve_project_path


def _sha256(p) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def generate_training_comparisons_and_figures() -> dict[str, Any]:
    """Build all 18+ trained evaluation tables, registries, EXP-02 proposal, and Groups A-H visualizations."""
    tun_dir = resolve_project_path("artifacts/tuning")
    met_dir = resolve_project_path("artifacts/metrics/trained")
    fig_dir = resolve_project_path("artifacts/figures/training")
    tbl_dir = resolve_project_path("artifacts/tables/training")
    for d in (met_dir, fig_dir, tbl_dir):
        d.mkdir(parents=True, exist_ok=True)

    before_list = json.loads((tun_dir / "before_tuning_results.json").read_text(encoding="utf-8"))
    after_list = json.loads((tun_dir / "after_tuning_results.json").read_text(encoding="utf-8"))
    all_cands = before_list + after_list
    cv_tune_df = pd.read_csv(tun_dir / "tuning_cv_summary.csv")
    dummy_m = json.loads(resolve_project_path("artifacts/metrics/baseline/baseline_metrics.json").read_text(encoding="utf-8"))
    dummy_cv = pd.read_csv(resolve_project_path("artifacts/metrics/baseline/baseline_cv_fold_metrics.csv"))
    dummy_cv_sum = pd.read_csv(resolve_project_path("artifacts/metrics/baseline/baseline_cv_summary.csv")).set_index("Metric_Name")
    dummy_val_pred = pd.read_parquet(resolve_project_path("artifacts/predictions/baseline/baseline_validation_predictions.parquet"))

    d_val_ref = dummy_m["effective_validation_ref_050"]
    d_val_opt = dummy_m["effective_validation_opt_f1"]
    d_cv_ap_mean = float(dummy_cv_sum.loc["Average_Precision", "Mean"])
    d_cv_ap_std = float(dummy_cv_sum.loc["Average_Precision", "Std"])

    # 1. Unified Candidate Wide Rows + Individual Sub-Tables
    cand_rows = []
    fold_rows = []
    cv_sum_rows = []
    thr_rows = []
    thr_reg_rows = []
    rep_rows = []
    cm_rows = []
    cal_rows = []
    prob_rows = []
    comp_rows = []
    run_rows = []
    ser_rows = []
    gap_rows = []

    for c in all_cands:
        mid = c["model_id"]
        fam = c["model_family"]
        fs = c["feature_set"]
        stg = c["training_stage"]
        wm = c["weighting_mode"]
        tr_ref = c["train_ref_summary"]
        va_ref = c["val_ref_summary"]
        va_opt = c["val_opt_summary"]
        cv_s = c["cv_summary"]
        opt_thr = float(c["opt_threshold"])
        ser = c["ser_info"]

        base_info = {
            "Model_ID": mid,
            "Model_Family": fam,
            "Feature_Set": fs,
            "Training_Stage": stg,
            "Weighting_Mode": wm,
            "Best_Candidate_ID": c.get("best_candidate_id", f"BEFORE_{fam[:4].upper()}_{fs}"),
            "Candidate_Status": "ELIGIBLE_FOR_TASK_08",
            "Hyperparameters_JSON": json.dumps(c["hyperparameters"], sort_keys=True),
        }

        # Combined row at Reference 0.50 & Opt F1+
        for proto, thr_v, sm in [
            ("reference_0.50", 0.50, va_ref),
            ("opt_f1_positive", opt_thr, va_opt),
        ]:
            cand_rows.append(
                {
                    **base_info,
                    "Threshold_Protocol": proto,
                    "Threshold": float(thr_v),
                    "Train_AP": float(tr_ref["average_precision"]),
                    "CV_Mean_AP": float(cv_s["cv_mean_ap"]),
                    "CV_Std_AP": float(cv_s["cv_std_ap"]),
                    "CV_Mean_Delta_AP": float(cv_s["cv_mean_delta_ap"]),
                    "Val_AP": float(sm["average_precision"]),
                    "Val_ROC_AUC": float(sm["roc_auc"]),
                    "Val_Brier_Score": float(sm["brier_score"]),
                    "Val_Log_Loss": float(sm["log_loss"]),
                    "Val_Accuracy": float(sm["accuracy"]),
                    "Val_Balanced_Accuracy": float(sm["balanced_accuracy"]),
                    "Val_Precision_Pos": float(sm["precision_positive"]) if sm["precision_positive"] is not None else np.nan,
                    "Val_Recall_Pos": float(sm["recall_positive"]),
                    "Val_F1_Pos": float(sm["f1_positive"]),
                    "Val_Macro_F1": float(sm["macro_f1"]),
                    "Val_Weighted_F1": float(sm["weighted_f1"]),
                    "Val_Specificity": float(sm["specificity"]),
                    "Val_FPR": float(sm["false_positive_rate"]),
                    "Val_FNR": float(sm["false_negative_rate"]),
                    "Val_MCC": float(sm["mcc"]) if sm["mcc"] is not None else np.nan,
                    "TN": int(sm["tn"]),
                    "FP": int(sm["fp"]),
                    "FN": int(sm["fn"]),
                    "TP": int(sm["tp"]),
                    "Alert_Rate": float((sm["tp"] + sm["fp"]) / sm["n_samples"]),
                    "Fit_Time_Sec": float(c["fit_time_sec"]),
                    "Inference_Time_Val_Sec": float(c["pred_va_sec"]),
                    "Peak_RSS_MB": float(c["peak_rss_mb"]),
                    "Model_Size_Bytes": int(ser["size_bytes"]),
                    "N_Input_Features": int(c["n_input_features"]),
                    "N_Transformed_Features": int(ser["n_transformed_features"]),
                }
            )
            cm_rows.append(
                {
                    "Model_ID": mid, "Model_Family": fam, "Feature_Set": fs, "Training_Stage": stg,
                    "Threshold_Protocol": proto, "Threshold": float(thr_v),
                    "TN": int(sm["tn"]), "FP": int(sm["fp"]), "FN": int(sm["fn"]), "TP": int(sm["tp"]),
                    "Alert_Rate": float((sm["tp"] + sm["fp"]) / sm["n_samples"]),
                }
            )

        for r in c["val_ref_report"]:
            rep_rows.append({"Model_ID": mid, "Threshold_Protocol": "reference_0.50", "Threshold": 0.50, **r})
        for r in c["val_opt_report"]:
            rep_rows.append({"Model_ID": mid, "Threshold_Protocol": "opt_f1_positive", "Threshold": opt_thr, **r})
        for b in c["val_calibration_bins"]:
            cal_rows.append({"Model_ID": mid, "Model_Family": fam, "Feature_Set": fs, "Training_Stage": stg, **b})

        prob_rows.append(
            {
                "Model_ID": mid, "Model_Family": fam, "Feature_Set": fs, "Training_Stage": stg,
                "Weighting_Mode": wm,
                "Val_AP": float(va_ref["average_precision"]),
                "Val_ROC_AUC": float(va_ref["roc_auc"]),
                "Val_Brier_Score": float(va_ref["brier_score"]),
                "Val_Log_Loss": float(va_ref["log_loss"]),
                "Mean_Predicted_Prob": float(va_ref["mean_predicted_prob"]),
                "Observed_Prevalence": float(va_ref["observed_prevalence"]),
                "Abs_Calibration_Gap": float(va_ref["abs_calibration_gap"]),
            }
        )

        thr_rows.append(
            {
                "Model_ID": mid, "Model_Family": fam, "Feature_Set": fs, "Training_Stage": stg,
                "Reference_Threshold": 0.50, "Optimized_Threshold": opt_thr,
                "Ref_Precision_Pos": float(va_ref["precision_positive"]) if va_ref["precision_positive"] is not None else np.nan,
                "Opt_Precision_Pos": float(va_opt["precision_positive"]) if va_opt["precision_positive"] is not None else np.nan,
                "Ref_Recall_Pos": float(va_ref["recall_positive"]),
                "Opt_Recall_Pos": float(va_opt["recall_positive"]),
                "Ref_F1_Pos": float(va_ref["f1_positive"]),
                "Opt_F1_Pos": float(va_opt["f1_positive"]),
                "Ref_Accuracy": float(va_ref["accuracy"]),
                "Opt_Accuracy": float(va_opt["accuracy"]),
                "Ref_Specificity": float(va_ref["specificity"]),
                "Opt_Specificity": float(va_opt["specificity"]),
                "Ref_Alert_Rate": float((va_ref["tp"] + va_ref["fp"]) / va_ref["n_samples"]),
                "Opt_Alert_Rate": float((va_opt["tp"] + va_opt["fp"]) / va_opt["n_samples"]),
            }
        )

        thr_reg_rows.append(
            {
                "Model_ID": mid,
                "Feature_Set": fs,
                "Training_Stage": stg,
                "Reference_Threshold": 0.50,
                "Optimized_Threshold": opt_thr,
                "Optimization_Metric": "f1_positive",
                "Selection_Population": "Effective Validation (11,560)",
                "Selection_Cutoff": "2018-06-19 08:56:46",
                "Tie_Break_Rule": "DEC-030: F1+ -> Recall+ -> Precision+ -> highest threshold",
                "Model_Hash": ser["sha256"],
                "Preprocessor_Hash": ser["prep_hash"],
                "Status": "CANDIDATE_THRESHOLD_ONLY",
            }
        )

        comp_rows.append(
            {
                "Model_ID": mid, "Model_Family": fam, "Feature_Set": fs, "Training_Stage": stg,
                "N_Input_Features": int(c["n_input_features"]),
                "N_Transformed_Features": int(ser["n_transformed_features"]),
                "Model_Size_Bytes": int(ser["size_bytes"]),
                **c["complexity"],
            }
        )
        run_rows.append(
            {
                "Model_ID": mid, "Model_Family": fam, "Feature_Set": fs, "Training_Stage": stg,
                "Fit_Time_Sec": float(c["fit_time_sec"]),
                "Train_Predict_Time_Sec": float(c["pred_tr_sec"]),
                "Val_Predict_Time_Sec": float(c["pred_va_sec"]),
                "Val_Throughput_Orders_Per_Sec": round(11560.0 / max(1e-6, float(c["pred_va_sec"])), 2),
                "Peak_RSS_MB": float(c["peak_rss_mb"]),
            }
        )
        ser_rows.append(ser)

        gap_rows.append(
            {
                "Model_ID": mid, "Model_Family": fam, "Feature_Set": fs, "Training_Stage": stg,
                "Train_AP": float(tr_ref["average_precision"]),
                "Train_Prevalence": float(tr_ref["observed_prevalence"]),
                "Train_AP_Lift_Over_Prev": float(tr_ref["average_precision"] - tr_ref["observed_prevalence"]),
                "CV_Mean_AP": float(cv_s["cv_mean_ap"]),
                "CV_Std_AP": float(cv_s["cv_std_ap"]),
                "Val_AP": float(va_ref["average_precision"]),
                "Val_Prevalence": float(va_ref["observed_prevalence"]),
                "Val_AP_Lift_Over_Prev": float(va_ref["average_precision"] - va_ref["observed_prevalence"]),
                "Train_Minus_Val_AP": float(tr_ref["average_precision"] - va_ref["average_precision"]),
                "CV_Minus_Val_AP": float(cv_s["cv_mean_ap"] - va_ref["average_precision"]),
                "Train_ROC_AUC": float(tr_ref["roc_auc"]),
                "Val_ROC_AUC": float(va_ref["roc_auc"]),
                "Train_F1_Ref05": float(tr_ref["f1_positive"]),
                "Val_F1_Ref05": float(va_ref["f1_positive"]),
            }
        )

        cv_sum_rows.append(
            {
                "Model_ID": mid, "Model_Family": fam, "Feature_Set": fs, "Training_Stage": stg,
                "Weighting_Mode": wm, **cv_s,
            }
        )
        for fr in c["cv_folds_records"]:
            fold_rows.append({"Model_ID": mid, "Training_Stage": stg, **fr})

    all_df = pd.DataFrame(cand_rows)
    write_csv_atomic(met_dir / "all_candidate_metrics.csv", all_df)
    write_csv_atomic(met_dir / "before_tuning_metrics.csv", all_df[all_df["Training_Stage"] == "BEFORE_TUNING"])
    write_csv_atomic(met_dir / "after_tuning_metrics.csv", all_df[all_df["Training_Stage"] == "AFTER_TUNING"])
    write_csv_atomic(met_dir / "validation_metrics.csv", all_df)
    fold_df = pd.DataFrame(fold_rows)
    write_csv_atomic(met_dir / "cv_fold_metrics.csv", fold_df)
    cv_sum_df = pd.DataFrame(cv_sum_rows)
    write_csv_atomic(met_dir / "cv_summary.csv", cv_sum_df)
    write_csv_atomic(met_dir / "candidate_threshold_metrics.csv", pd.DataFrame(thr_rows))
    write_csv_atomic(met_dir / "candidate_classification_reports.csv", pd.DataFrame(rep_rows))
    write_csv_atomic(met_dir / "candidate_confusion_matrices.csv", pd.DataFrame(cm_rows))
    write_csv_atomic(met_dir / "candidate_calibration_metrics.csv", pd.DataFrame(cal_rows))
    write_csv_atomic(met_dir / "candidate_probability_metrics.csv", pd.DataFrame(prob_rows))
    write_csv_atomic(met_dir / "candidate_complexity_metrics.csv", pd.DataFrame(comp_rows))
    write_csv_atomic(met_dir / "candidate_runtime_metrics.csv", pd.DataFrame(run_rows))
    write_csv_atomic(met_dir / "generalization_gap_analysis.csv", pd.DataFrame(gap_rows))
    write_csv_atomic(met_dir / "serialization_reload_validation.csv", pd.DataFrame(ser_rows))
    write_csv_atomic(resolve_project_path("artifacts/metrics/candidate_threshold_registry.csv"), pd.DataFrame(thr_reg_rows))

    # Fold-paired Delta AP vs Dummy (W38)
    write_csv_atomic(
        met_dir / "fold_paired_delta_ap.csv",
        fold_df[["Model_ID", "Model_Family", "Feature_Set", "Training_Stage", "Fold_ID", "Val_Effective_Count", "Val_Positive_Rate", "Average_Precision", "Dummy_Fold_AP", "Delta_AP_vs_Dummy", "Relative_AP_Gain_vs_Dummy"]],
    )

    # Baseline comparison table (all 16 candidates at Opt F1+ & Ref 0.50 vs Dummy)
    b_cmp_rows = []
    d_ap_val = float(d_val_ref["average_precision"])
    d_brier_val = float(d_val_ref["brier_score"])
    for _, r in all_df.iterrows():
        delta_ap = float(r["Val_AP"] - d_ap_val)
        rel_ap = float(delta_ap / d_ap_val) if d_ap_val > 0 else np.nan
        brier_imp = float(d_brier_val - r["Val_Brier_Score"])
        b_cmp_rows.append(
            {
                "Model_ID": r["Model_ID"],
                "Model_Family": r["Model_Family"],
                "Feature_Set": r["Feature_Set"],
                "Training_Stage": r["Training_Stage"],
                "Threshold_Protocol": r["Threshold_Protocol"],
                "Threshold": float(r["Threshold"]),
                "Model_Val_AP": float(r["Val_AP"]),
                "Dummy_Val_AP": d_ap_val,
                "Delta_AP_vs_Dummy": delta_ap,
                "Relative_AP_Gain_vs_Dummy": rel_ap,
                "Model_ROC_AUC": float(r["Val_ROC_AUC"]),
                "Dummy_ROC_AUC": 0.50,
                "Model_Brier": float(r["Val_Brier_Score"]),
                "Dummy_Brier": d_brier_val,
                "Brier_Improvement": brier_imp,
                "Model_Recall_Pos": float(r["Val_Recall_Pos"]),
                "Model_Precision_Pos": float(r["Val_Precision_Pos"]),
                "Model_F1_Pos": float(r["Val_F1_Pos"]),
                "CV_Mean_Delta_AP": float(r["CV_Mean_Delta_AP"]),
            }
        )
    write_csv_atomic(met_dir / "baseline_comparison.csv", pd.DataFrame(b_cmp_rows))

    # Before vs After Tuning comparison (paired for each Model x Feature Set, Ref 0.50 & Opt separated!)
    ba_rows = []
    for fam in ["logistic_regression", "decision_tree", "random_forest", "lightgbm"]:
        for fs in ["A", "B"]:
            for proto in ["reference_0.50", "opt_f1_positive"]:
                b_r = all_df[(all_df["Model_Family"] == fam) & (all_df["Feature_Set"] == fs) & (all_df["Training_Stage"] == "BEFORE_TUNING") & (all_df["Threshold_Protocol"] == proto)].iloc[0]
                a_r = all_df[(all_df["Model_Family"] == fam) & (all_df["Feature_Set"] == fs) & (all_df["Training_Stage"] == "AFTER_TUNING") & (all_df["Threshold_Protocol"] == proto)].iloc[0]
                ba_rows.append(
                    {
                        "Model_Family": fam, "Feature_Set": fs, "Threshold_Protocol": proto,
                        "Before_CV_AP": float(b_r["CV_Mean_AP"]), "After_CV_AP": float(a_r["CV_Mean_AP"]),
                        "Delta_CV_AP": float(a_r["CV_Mean_AP"] - b_r["CV_Mean_AP"]),
                        "Before_Val_AP": float(b_r["Val_AP"]), "After_Val_AP": float(a_r["Val_AP"]),
                        "Delta_Val_AP": float(a_r["Val_AP"] - b_r["Val_AP"]),
                        "Before_F1_Pos": float(b_r["Val_F1_Pos"]), "After_F1_Pos": float(a_r["Val_F1_Pos"]),
                        "Before_Recall_Pos": float(b_r["Val_Recall_Pos"]), "After_Recall_Pos": float(a_r["Val_Recall_Pos"]),
                        "Before_Precision_Pos": float(b_r["Val_Precision_Pos"]), "After_Precision_Pos": float(a_r["Val_Precision_Pos"]),
                        "Before_Brier": float(b_r["Val_Brier_Score"]), "After_Brier": float(a_r["Val_Brier_Score"]),
                        "Before_Fit_Time_Sec": float(b_r["Fit_Time_Sec"]), "After_Fit_Time_Sec": float(a_r["Fit_Time_Sec"]),
                        "Before_Size_Bytes": int(b_r["Model_Size_Bytes"]), "After_Size_Bytes": int(a_r["Model_Size_Bytes"]),
                    }
                )
    ba_df = pd.DataFrame(ba_rows)
    write_csv_atomic(met_dir / "before_after_comparison.csv", ba_df)

    # Feature Set A vs B Optimized Comparison (EXP-PROP-02 prep)
    ab_rows = []
    for fam in ["logistic_regression", "decision_tree", "random_forest", "lightgbm"]:
        for stg in ["BEFORE_TUNING", "AFTER_TUNING"]:
            r_a = all_df[(all_df["Model_Family"] == fam) & (all_df["Feature_Set"] == "A") & (all_df["Training_Stage"] == stg) & (all_df["Threshold_Protocol"] == "opt_f1_positive")].iloc[0]
            r_b = all_df[(all_df["Model_Family"] == fam) & (all_df["Feature_Set"] == "B") & (all_df["Training_Stage"] == stg) & (all_df["Threshold_Protocol"] == "opt_f1_positive")].iloc[0]
            ab_rows.append(
                {
                    "Model_Family": fam, "Training_Stage": stg,
                    "CV_AP_A": float(r_a["CV_Mean_AP"]), "CV_AP_B": float(r_b["CV_Mean_AP"]),
                    "Delta_CV_AP_B_minus_A": float(r_b["CV_Mean_AP"] - r_a["CV_Mean_AP"]),
                    "Val_AP_A": float(r_a["Val_AP"]), "Val_AP_B": float(r_b["Val_AP"]),
                    "Delta_Val_AP_B_minus_A": float(r_b["Val_AP"] - r_a["Val_AP"]),
                    "Meets_0005_Practical_Threshold_On_Val": bool((r_b["Val_AP"] - r_a["Val_AP"]) >= 0.005),
                    "Fit_Time_A_Sec": float(r_a["Fit_Time_Sec"]), "Fit_Time_B_Sec": float(r_b["Fit_Time_Sec"]),
                    "Transformed_Cols_A": int(r_a["N_Transformed_Features"]), "Transformed_Cols_B": int(r_b["N_Transformed_Features"]),
                    "Model_Size_A_Bytes": int(r_a["Model_Size_Bytes"]), "Model_Size_B_Bytes": int(r_b["Model_Size_Bytes"]),
                    "Status_Note": "Optimized comparison ONLY (Controlled Ablation A/B1/B2/B3 + Bootstrap CI 95% run in TASK 09)",
                }
            )
    ab_df = pd.DataFrame(ab_rows)
    write_csv_atomic(met_dir / "feature_set_ab_comparison.csv", ab_df)

    # Class Weighting Analysis (Optimized-group + Controlled matched-pair comparison from CV tuning log!)
    cw_rows = []
    for fam in ["logistic_regression", "decision_tree", "random_forest", "lightgbm"]:
        for fs in ["A", "B"]:
            sub = cv_tune_df[(cv_tune_df["Model_Family"] == fam) & (cv_tune_df["Feature_Set"] == fs)].copy()
            for w_mode, grp in sub.groupby("Weighting_Mode"):
                cw_rows.append(
                    {
                        "Analysis_Type": "Optimized_Weighting_Group_CV",
                        "Model_Family": fam, "Feature_Set": fs, "Weighting_Mode": w_mode,
                        "N_Candidates": int(len(grp)),
                        "Best_CV_Mean_AP": float(grp["CV_Mean_AP"].max()),
                        "Mean_CV_AP": float(grp["CV_Mean_AP"].mean()),
                        "Median_CV_AP": float(grp["CV_Mean_AP"].median()),
                        "Std_CV_AP_Across_Cands": float(grp["CV_Mean_AP"].std(ddof=1)) if len(grp) > 1 else 0.0,
                        "Mean_Recall_Ref05": float(grp["CV_Mean_Recall_Ref05"].mean()),
                        "Mean_Precision_Ref05": float(grp["CV_Mean_Precision_Ref05"].mean()),
                        "Mean_F1_Ref05": float(grp["CV_Mean_F1_Ref05"].mean()),
                        "Mean_Brier_Score": float(grp["CV_Mean_Brier_Score"].mean()),
                        "Mean_Fit_Time_Sec": float(grp["Mean_Fit_Time_Sec"].mean()),
                    }
                )
    # Also compute exact Controlled Matched-Pair diffs (identical non-weight hyperparams, unweighted vs balanced)
    sub_all = cv_tune_df.copy()
    sub_all["Base_Key"] = sub_all["Hyperparameters_JSON"].apply(
        lambda s: json.dumps({k: v for k, v in json.loads(s).items() if k != "class_weight"}, sort_keys=True)
    )
    pair_rows = []
    for (fam, fs, bkey), grp in sub_all.groupby(["Model_Family", "Feature_Set", "Base_Key"]):
        if "unweighted" in grp["Weighting_Mode"].values and "balanced" in grp["Weighting_Mode"].values:
            u = grp[grp["Weighting_Mode"] == "unweighted"].iloc[0]
            b = grp[grp["Weighting_Mode"] == "balanced"].iloc[0]
            pair_rows.append(
                {
                    "Model_Family": fam, "Feature_Set": fs, "Base_Key": bkey,
                    "Unweighted_CV_AP": float(u["CV_Mean_AP"]), "Balanced_CV_AP": float(b["CV_Mean_AP"]),
                    "Controlled_Delta_AP_Bal_Minus_Unw": float(b["CV_Mean_AP"] - u["CV_Mean_AP"]),
                    "Unweighted_Recall_Ref05": float(u["CV_Mean_Recall_Ref05"]), "Balanced_Recall_Ref05": float(b["CV_Mean_Recall_Ref05"]),
                    "Unweighted_F1_Ref05": float(u["CV_Mean_F1_Ref05"]), "Balanced_F1_Ref05": float(b["CV_Mean_F1_Ref05"]),
                    "Unweighted_Brier": float(u["CV_Mean_Brier_Score"]), "Balanced_Brier": float(b["CV_Mean_Brier_Score"]),
                }
            )
    pair_df = pd.DataFrame(pair_rows)
    for (fam, fs), pgrp in pair_df.groupby(["Model_Family", "Feature_Set"]):
        cw_rows.append(
            {
                "Analysis_Type": "Controlled_Matched_Pairs_CV_MeanDiff",
                "Model_Family": fam, "Feature_Set": fs, "Weighting_Mode": "balanced_minus_unweighted",
                "N_Candidates": int(len(pgrp)),
                "Best_CV_Mean_AP": float(pgrp["Controlled_Delta_AP_Bal_Minus_Unw"].max()),
                "Mean_CV_AP": float(pgrp["Controlled_Delta_AP_Bal_Minus_Unw"].mean()),
                "Median_CV_AP": float(pgrp["Controlled_Delta_AP_Bal_Minus_Unw"].median()),
                "Std_CV_AP_Across_Cands": float(pgrp["Controlled_Delta_AP_Bal_Minus_Unw"].std(ddof=1)) if len(pgrp) > 1 else 0.0,
                "Mean_Recall_Ref05": float((pgrp["Balanced_Recall_Ref05"] - pgrp["Unweighted_Recall_Ref05"]).mean()),
                "Mean_Precision_Ref05": np.nan,
                "Mean_F1_Ref05": float((pgrp["Balanced_F1_Ref05"] - pgrp["Unweighted_F1_Ref05"]).mean()),
                "Mean_Brier_Score": float((pgrp["Balanced_Brier"] - pgrp["Unweighted_Brier"]).mean()),
                "Mean_Fit_Time_Sec": np.nan,
            }
        )
    write_csv_atomic(met_dir / "class_weighting_comparison.csv", pd.DataFrame(cw_rows))

    # Provisional Candidate Ranking (W32: unrounded AP -> Recall+ -> F1+ -> lower Brier -> lower CV std -> fit runtime)
    opt_only = all_df[all_df["Threshold_Protocol"] == "opt_f1_positive"].copy()
    opt_only = opt_only.sort_values(
        by=["Val_AP", "Val_Recall_Pos", "Val_F1_Pos", "Val_Brier_Score", "CV_Std_AP", "Fit_Time_Sec"],
        ascending=[False, False, False, True, True, True],
    ).reset_index(drop=True)
    opt_only["Provisional_Rank"] = np.arange(1, len(opt_only) + 1)
    opt_only["Selection_Status"] = "PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION"
    write_csv_atomic(met_dir / "provisional_candidate_ranking.csv", opt_only)

    # Update Single Source of Truth: artifacts/metrics/model_comparison_registry.csv
    comp_reg_rows = [
        {
            "Experiment_ID": "EXP-BASELINE-PRIOR-OUTER-REF050",
            "Task_ID": "TASK_06", "Model_ID": "dummy_prior", "Model_Name": "Dummy Classifier (Prior)",
            "Model_Family": "DUMMY_BASELINE", "Feature_Set": "A_B_INVARIANT",
            "Evaluation_Population": "Effective Validation", "Threshold_Protocol": "reference_0.50", "Threshold": 0.50,
            "Status": "COMPLETED",
            "Average_Precision": float(d_val_ref["average_precision"]), "ROC_AUC": float(d_val_ref["roc_auc"]),
            "Brier_Score": float(d_val_ref["brier_score"]), "Log_Loss": float(d_val_ref["log_loss"]),
            "Accuracy": float(d_val_ref["accuracy"]), "Balanced_Accuracy": float(d_val_ref["balanced_accuracy"]),
            "Recall_Positive": float(d_val_ref["recall_positive"]),
            "Precision_Positive": float(d_val_ref["precision_positive"]) if d_val_ref["precision_positive"] is not None else np.nan,
            "F1_Positive": float(d_val_ref["f1_positive"]),
            "Macro_F1": float(d_val_ref["macro_f1"]), "Weighted_F1": float(d_val_ref["weighted_f1"]),
            "Specificity": float(d_val_ref["specificity"]), "FPR": float(d_val_ref["false_positive_rate"]), "FNR": float(d_val_ref["false_negative_rate"]),
            "CV_AP_Mean": d_cv_ap_mean, "CV_AP_Std": d_cv_ap_std,
            "Fit_Time_Sec": 0.264104, "Inference_Time_Sec": 0.016838, "Model_Size_Bytes": 4985, "Peak_RSS_MB": 724.97,
            "Notes": "DEC-031 official baseline (preserved untouched)",
        },
        {
            "Experiment_ID": "EXP-BASELINE-PRIOR-OUTER-OPTF1",
            "Task_ID": "TASK_06", "Model_ID": "dummy_prior", "Model_Name": "Dummy Classifier (Prior)",
            "Model_Family": "DUMMY_BASELINE", "Feature_Set": "A_B_INVARIANT",
            "Evaluation_Population": "Effective Validation", "Threshold_Protocol": "BASELINE_THRESHOLD_ONLY_MAX_F1", "Threshold": float(dummy_m["opt_threshold_f1"]),
            "Status": "COMPLETED",
            "Average_Precision": float(d_val_opt["average_precision"]), "ROC_AUC": float(d_val_opt["roc_auc"]),
            "Brier_Score": float(d_val_opt["brier_score"]), "Log_Loss": float(d_val_opt["log_loss"]),
            "Accuracy": float(d_val_opt["accuracy"]), "Balanced_Accuracy": float(d_val_opt["balanced_accuracy"]),
            "Recall_Positive": float(d_val_opt["recall_positive"]),
            "Precision_Positive": float(d_val_opt["precision_positive"]),
            "F1_Positive": float(d_val_opt["f1_positive"]),
            "Macro_F1": float(d_val_opt["macro_f1"]), "Weighted_F1": float(d_val_opt["weighted_f1"]),
            "Specificity": float(d_val_opt["specificity"]), "FPR": float(d_val_opt["false_positive_rate"]), "FNR": float(d_val_opt["false_negative_rate"]),
            "CV_AP_Mean": d_cv_ap_mean, "CV_AP_Std": d_cv_ap_std,
            "Fit_Time_Sec": 0.264104, "Inference_Time_Sec": 0.016838, "Model_Size_Bytes": 4985, "Peak_RSS_MB": 724.97,
            "Notes": "DEC-031 official baseline (preserved untouched)",
        },
    ]
    for _, r in all_df.iterrows():
        comp_reg_rows.append(
            {
                "Experiment_ID": f"EXP_TASK_07_{r['Model_ID'].upper()}_{r['Threshold_Protocol'].upper()}",
                "Task_ID": "TASK_07", "Model_ID": r["Model_ID"], "Model_Name": f"{r['Model_Family']} ({r['Feature_Set']}, {r['Training_Stage']})",
                "Model_Family": r["Model_Family"], "Feature_Set": r["Feature_Set"],
                "Evaluation_Population": "Effective Validation", "Threshold_Protocol": r["Threshold_Protocol"], "Threshold": float(r["Threshold"]),
                "Status": "COMPLETED",
                "Average_Precision": float(r["Val_AP"]), "ROC_AUC": float(r["Val_ROC_AUC"]),
                "Brier_Score": float(r["Val_Brier_Score"]), "Log_Loss": float(r["Val_Log_Loss"]),
                "Accuracy": float(r["Val_Accuracy"]), "Balanced_Accuracy": float(r["Val_Balanced_Accuracy"]),
                "Recall_Positive": float(r["Val_Recall_Pos"]), "Precision_Positive": float(r["Val_Precision_Pos"]) if pd.notna(r["Val_Precision_Pos"]) else np.nan,
                "F1_Positive": float(r["Val_F1_Pos"]),
                "Macro_F1": float(r["Val_Macro_F1"]), "Weighted_F1": float(r["Val_Weighted_F1"]),
                "Specificity": float(r["Val_Specificity"]), "FPR": float(r["Val_FPR"]), "FNR": float(r["Val_FNR"]),
                "CV_AP_Mean": float(r["CV_Mean_AP"]), "CV_AP_Std": float(r["CV_Std_AP"]),
                "Fit_Time_Sec": float(r["Fit_Time_Sec"]), "Inference_Time_Sec": float(r["Inference_Time_Val_Sec"]),
                "Model_Size_Bytes": int(r["Model_Size_Bytes"]), "Peak_RSS_MB": float(r["Peak_RSS_MB"]),
                "Notes": f"{r['Training_Stage']} | {r['Weighting_Mode']} | ELIGIBLE_FOR_TASK_08",
            }
        )
    write_csv_atomic(resolve_project_path("artifacts/metrics/model_comparison_registry.csv"), pd.DataFrame(comp_reg_rows))

    # Update experiment_registry.csv for TASK 07 -> COMPLETED while keeping TASK 09 PLANNED
    er_p = resolve_project_path("data/metadata/experiment_registry.csv")
    er_df = pd.read_csv(er_p)
    t7_mask = er_df["Task_ID"] == "TASK_07"
    er_df.loc[t7_mask, "Status"] = "COMPLETED"
    er_df.loc[t7_mask, "Evidence"] = "models/trained/; artifacts/tuning/tuning_best_candidates.csv; artifacts/metrics/trained/"
    er_df.loc[er_df["Task_ID"] == "TASK_09", "Status"] = "PLANNED"
    write_csv_atomic(er_p, er_df)

    # Create Pre-Test Ablation Lock Proposal for EXP-PROP-02
    best_ab = ab_df[ab_df["Training_Stage"] == "AFTER_TUNING"].sort_values("Val_AP_B", ascending=False).iloc[0]
    exp_doc = f"""# ĐỀ XUẤT KHÓA GIAO THỨC EXP-PROP-02 TRƯỚC KHI MỞ TEST (TASK 08–09)

- **Nguồn chuẩn bị:** TASK 07 (`{best_ab['Model_Family']}` đạt `Val_AP(B) = {best_ab['Val_AP_B']:.6f}` vs `Val_AP(A) = {best_ab['Val_AP_A']:.6f}`, `Delta_AP = {best_ab['Delta_Val_AP_B_minus_A']:+.6f}`).
- **Trạng thái:** `PROPOSED_FOR_TASK_08_PRE_TEST_LOCK` (chưa thực hiện Controlled Ablation B1/B2 hay Paired Bootstrap CI 95% trong TASK 07; chưa mở Test).
- **Kế hoạch khóa tại TASK 08 trước khi mở Test (`14,171` đơn):**
  1. Chọn họ mô hình chính từ xếp hạng Validation (`W32`) và **khóa cố định hyperparameters** từ bộ B hoặc một cấu hình chung được phê duyệt cho Controlled Ablation `A (66)` vs `B1 (82)` vs `B2 (77)` vs `B3 (93)`.
  2. Giữ nguyên `T1 = order_approved_at`, Rolling As-of History (`< T1`, `DEC-024`), cùng `Effective Train (62,654)` & `Effective Validation (11,560)`.
  3. Chạy Paired Bootstrap `2,000` replicates (`seed=42`, block `prediction_date`, percentile CI 95%) và phân tích theo 7 phân khúc lịch sử (`cold-start`, `thin 1–4`, `sufficient >=5`, `multi-seller`).
  4. Không tự sửa search space hay threshold dựa trên Test.
"""
    resolve_project_path("doc/experiments/EXP_02_PRE_TEST_LOCK_PROPOSAL.md").write_text(exp_doc, encoding="utf-8")

    # Render Groups A-H Visualizations (300 DPI Vietnamese PNGs)
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    fig_rows = []

    def _save(fid: str, fname: str, title: str, pop: str, group: str) -> None:
        p = fig_dir / fname
        plt.tight_layout()
        plt.savefig(p, dpi=300)
        plt.close()
        fig_rows.append(
            {
                "Figure_ID": fid, "Group": group, "File_Name": fname,
                "Relative_Path": f"artifacts/figures/training/{fname}",
                "Title": title, "Population_Scope": pop, "DPI": 300,
                "Size_Bytes": int(p.stat().st_size), "SHA256": _sha256(p),
            }
        )

    after_opt = all_df[(all_df["Training_Stage"] == "AFTER_TUNING") & (all_df["Threshold_Protocol"] == "opt_f1_positive")].copy()
    after_ref = all_df[(all_df["Training_Stage"] == "AFTER_TUNING") & (all_df["Threshold_Protocol"] == "reference_0.50")].copy()
    after_opt["Label"] = after_opt["Model_Family"].str.replace("_", " ").str.title() + " (" + after_opt["Feature_Set"] + ")"

    # Fig 01: Group A - Validation AP across Dummy & 8 After-Tuning Pairs
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    lbls = ["Dummy Prior"] + after_opt["Label"].tolist()
    aps = [d_ap_val] + after_opt["Val_AP"].tolist()
    cols = ["#888888"] + ["#2b5c8f" if fs == "A" else "#dd8452" for fs in after_opt["Feature_Set"]]
    bars = ax.barh(lbls, aps, color=cols)
    ax.axvline(d_ap_val, color="#c44e52", ls="--", lw=1.4, label=f"Dummy Baseline AP = {d_ap_val:.4f}")
    for b, v in zip(bars, aps):
        ax.text(v + 0.002, b.get_y() + b.get_height() / 2, f"{v:.4f}", va="center", fontsize=8.5)
    ax.set_xlabel("Average Precision (PR-AUC)")
    ax.set_xlim(0, max(aps) * 1.18)
    ax.set_title("Nhóm A — So sánh Average Precision trên Effective Validation (n=11,560, After-Tuning)", fontweight="bold")
    ax.legend()
    _save("T01", "fig01_groupA_validation_ap_comparison.png", "Validation AP Comparison", "Effective Validation (11,560)", "A_Model_Comparison")

    # Fig 02: Group A - CV Mean AP +/- Std + ROC-AUC + Brier + Accuracy vs AP
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.8))
    x = np.arange(len(after_opt))
    axes[0].errorbar(x, after_opt["CV_Mean_AP"], yerr=after_opt["CV_Std_AP"], fmt="o", capsize=4, color="#2b5c8f")
    axes[0].axhline(d_cv_ap_mean, color="#c44e52", ls="--", label=f"Dummy CV Mean ({d_cv_ap_mean:.4f})")
    axes[0].set_xticks(x); axes[0].set_xticklabels(after_opt["Label"], rotation=45, ha="right", fontsize=7.5)
    axes[0].set_title("5-Fold CV Mean AP ± Std"); axes[0].set_ylabel("AP"); axes[0].legend(fontsize=7.5)

    axes[1].bar(x, after_opt["Val_ROC_AUC"], color="#55a868")
    axes[1].axhline(0.5, color="#c44e52", ls="--", label="Dummy ROC-AUC (0.50)")
    axes[1].set_xticks(x); axes[1].set_xticklabels(after_opt["Label"], rotation=45, ha="right", fontsize=7.5)
    axes[1].set_title("Validation ROC-AUC (After-Tuning)"); axes[1].set_ylim(0.45, max(after_opt["Val_ROC_AUC"].max() + 0.05, 0.7)); axes[1].legend(fontsize=7.5)

    axes[2].bar(x, after_opt["Val_Brier_Score"], color="#8172b3")
    axes[2].axhline(d_brier_val, color="#c44e52", ls="--", label=f"Dummy Brier ({d_brier_val:.4f})")
    axes[2].set_xticks(x); axes[2].set_xticklabels(after_opt["Label"], rotation=45, ha="right", fontsize=7.5)
    axes[2].set_title("Validation Brier Score (Thấp hơn = Tốt hơn)"); axes[2].legend(fontsize=7.5)
    _save("T02", "fig02_groupA_cv_roc_brier_overview.png", "CV AP, ROC-AUC và Brier Overview", "CV & Effective Validation", "A_Model_Comparison")

    # Fig 03: Group A - Precision+ / Recall+ / F1+ at Opt Threshold & Ref 0.50 Accuracy vs AP
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.8))
    w = 0.26
    axes[0].bar(x - w, after_opt["Val_Precision_Pos"], width=w, label="Precision+ (Opt F1+)")
    axes[0].bar(x, after_opt["Val_Recall_Pos"], width=w, label="Recall+ (Opt F1+)")
    axes[0].bar(x + w, after_opt["Val_F1_Pos"], width=w, label="F1+ (Opt F1+)")
    axes[0].axhline(d_val_opt["f1_positive"], color="#c44e52", ls="--", label=f"Dummy Max F1+ ({d_val_opt['f1_positive']:.4f})")
    axes[0].set_xticks(x); axes[0].set_xticklabels(after_opt["Label"], rotation=45, ha="right", fontsize=7.5)
    axes[0].set_title("Precision+ / Recall+ / F1+ tại Threshold tối ưu F1+"); axes[0].legend(fontsize=7.5)

    axes[1].bar(x - 0.18, after_ref["Val_Accuracy"], width=0.35, label="Accuracy (@0.50)", color="#4c72b0")
    axes[1].bar(x + 0.18, after_ref["Val_AP"], width=0.35, label="Average Precision", color="#dd8452")
    axes[1].set_xticks(x); axes[1].set_xticklabels(after_opt["Label"], rotation=45, ha="right", fontsize=7.5)
    axes[1].set_title("Đối chiếu Accuracy vs AP (@0.50)"); axes[1].legend(fontsize=7.5)
    _save("T03", "fig03_groupA_precision_recall_f1_accuracy.png", "Precision, Recall, F1+ và Accuracy", "Effective Validation (11,560)", "A_Model_Comparison")

    # Fig 04: Group B - Real ROC & PR Curve Overlays on Effective Validation (After-Tuning Set B & Best A)
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.4))
    y_v = dummy_val_pred["y_true"].to_numpy()
    axes[0].plot([0, 1], [0, 1], "k--", lw=1.2, label="Dummy (ROC-AUC = 0.5000)")
    axes[1].axhline(d_ap_val, color="k", ls="--", lw=1.2, label=f"Dummy (AP = {d_ap_val:.4f})")
    for _, row in after_opt.iterrows():
        p_df = pd.read_parquet(resolve_project_path(f"artifacts/predictions/trained/{row['Model_ID']}_val_predictions.parquet"))
        ys_v = p_df["Y_Score"].to_numpy()
        roc_c = build_roc_curve(y_v, ys_v)
        pr_c = build_precision_recall_curve(y_v, ys_v)
        axes[0].plot(roc_c["fpr"], roc_c["tpr"], lw=1.5, label=f"{row['Label']} ({row['Val_ROC_AUC']:.4f})")
        axes[1].plot(pr_c["recall"], pr_c["precision"], lw=1.5, label=f"{row['Label']} ({row['Val_AP']:.4f})")
    axes[0].set_title("Nhóm B — ROC Curve Overlay (Effective Validation, n=11,560)", fontweight="bold")
    axes[0].set_xlabel("FPR"); axes[0].set_ylabel("TPR (Recall+)"); axes[0].legend(fontsize=7, loc="lower right")
    axes[1].set_title("Nhóm B — Precision–Recall Curve Overlay (Effective Validation)", fontweight="bold")
    axes[1].set_xlabel("Recall+"); axes[1].set_ylabel("Precision+"); axes[1].legend(fontsize=7, loc="upper right")
    _save("T04", "fig04_groupB_roc_pr_curves_overlay.png", "ROC và PR Curve Overlay", "Effective Validation (11,560)", "B_ROC_PR_Curves")

    # Fig 05: Group C - Confusion Matrices & Alert Rates (After-Tuning Set B across 4 families)
    b_after = after_opt[after_opt["Feature_Set"] == "B"].reset_index(drop=True)
    fig, axes = plt.subplots(2, 4, figsize=(15.5, 7.2))
    for i, (_, r) in enumerate(b_after.iterrows()):
        r_ref = after_ref[(after_ref["Model_Family"] == r["Model_Family"]) & (after_ref["Feature_Set"] == "B")].iloc[0]
        for j, (sub_r, tag) in enumerate([(r_ref, "@0.50"), (r, f"@Opt={r['Threshold']:.3f}")]):
            ax = axes[j, i]
            mat = np.array([[sub_r["TN"], sub_r["FP"]], [sub_r["FN"], sub_r["TP"]]])
            ax.imshow(mat, cmap="Blues")
            for rr in range(2):
                for cc in range(2):
                    ax.text(cc, rr, f"{mat[rr,cc]:,}", ha="center", va="center", color="white" if mat[rr,cc] > mat.max()*0.5 else "black", fontsize=8.5, fontweight="bold")
            ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
            ax.set_xticklabels(["Pred 0", "Pred 1"], fontsize=7); ax.set_yticklabels(["True 0", "True 1"], fontsize=7)
            ax.set_title(f"{r['Model_Family']} (B) {tag}\nAlert={sub_r['Alert_Rate']:.1%}", fontsize=8.5)
    _save("T05", "fig05_groupC_confusion_matrices_setB.png", "Confusion Matrices Ref 0.50 vs Opt F1+", "Effective Validation (11,560)", "C_Confusion_Matrices")

    # Fig 06: Group D - Tuning Search History (CV AP distribution & Best-so-far + Before/After + Fold Delta AP)
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.8))
    for fam in ["logistic_regression", "decision_tree", "random_forest", "lightgbm"]:
        sub_b = cv_tune_df[(cv_tune_df["Model_Family"] == fam) & (cv_tune_df["Feature_Set"] == "B")].sort_values("Candidate_Order")
        best_so_far = sub_b["CV_Mean_AP"].cummax()
        axes[0].plot(sub_b["Candidate_Order"], best_so_far, marker="o", ms=3, label=f"{fam} (B)")
    axes[0].set_title("Best-so-far CV Mean AP theo Candidate Order"); axes[0].set_xlabel("Candidate Order"); axes[0].set_ylabel("Best CV AP"); axes[0].legend(fontsize=7.5)

    ba_opt = ba_df[ba_df["Threshold_Protocol"] == "opt_f1_positive"]
    x_ba = np.arange(len(ba_opt))
    axes[1].bar(x_ba - 0.18, ba_opt["Before_Val_AP"], width=0.35, label="Before Tuning")
    axes[1].bar(x_ba + 0.18, ba_opt["After_Val_AP"], width=0.35, label="After Tuning")
    axes[1].set_xticks(x_ba); axes[1].set_xticklabels([f"{r['Model_Family'][:4]}({r['Feature_Set']})" for _, r in ba_opt.iterrows()], rotation=45, ha="right", fontsize=7.5)
    axes[1].set_title("Before vs After Tuning (Validation AP)"); axes[1].legend(fontsize=7.5)

    f_b_after = fold_df[(fold_df["Training_Stage"] == "AFTER_TUNING") & (fold_df["Feature_Set"] == "B")]
    for fam in ["logistic_regression", "decision_tree", "random_forest", "lightgbm"]:
        sf = f_b_after[f_b_after["Model_Family"] == fam].sort_values("Fold_ID")
        axes[2].plot(sf["Fold_ID"], sf["Delta_AP_vs_Dummy"], marker="o", label=fam)
    axes[2].axhline(0.0, color="k", ls="--", lw=1)
    axes[2].set_xticks([1, 2, 3, 4, 5]); axes[2].set_title("Delta AP so với Dummy qua 5 Folds (Set B)"); axes[2].set_ylabel("Delta AP"); axes[2].legend(fontsize=7.5)
    _save("T06", "fig06_groupD_tuning_history_and_fold_delta.png", "Tuning Best-so-Far, Before/After & Fold Delta AP", "5-Fold CV & Validation", "D_Tuning_Diagnostics")

    # Fig 07: Group E - Feature Set A vs B Comparison (AP, Delta AP vs 0.005, Transformed Cols, Fit Runtime)
    ab_a = ab_df[ab_df["Training_Stage"] == "AFTER_TUNING"]
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.6))
    x_ab = np.arange(len(ab_a))
    axes[0].bar(x_ab - 0.18, ab_a["Val_AP_A"], width=0.35, label="Set A (66 feats)")
    axes[0].bar(x_ab + 0.18, ab_a["Val_AP_B"], width=0.35, label="Set B (93 feats)")
    axes[0].set_xticks(x_ab); axes[0].set_xticklabels(ab_a["Model_Family"], rotation=20, ha="right", fontsize=8); axes[0].set_title("Validation AP: Feature Set A vs B"); axes[0].legend(fontsize=8)

    axes[1].bar(x_ab, ab_a["Delta_Val_AP_B_minus_A"], color="#55a868")
    axes[1].axhline(0.005, color="#c44e52", ls="--", label="Ngưỡng EXP-PROP-02 (0.005)")
    axes[1].set_xticks(x_ab); axes[1].set_xticklabels(ab_a["Model_Family"], rotation=20, ha="right", fontsize=8); axes[1].set_title("Delta AP (B - A) trên Validation"); axes[1].legend(fontsize=8)

    axes[2].bar(x_ab - 0.18, ab_a["Fit_Time_A_Sec"], width=0.35, label="Fit Set A (s)")
    axes[2].bar(x_ab + 0.18, ab_a["Fit_Time_B_Sec"], width=0.35, label="Fit Set B (s)")
    axes[2].set_xticks(x_ab); axes[2].set_xticklabels(ab_a["Model_Family"], rotation=20, ha="right", fontsize=8); axes[2].set_title("Thời gian Fit Effective Train A vs B"); axes[2].legend(fontsize=8)
    _save("T07", "fig07_groupE_feature_set_ab_comparison.png", "So sánh Feature Set A vs B (EXP-PROP-02 Prep)", "Effective Validation", "E_Feature_Sets")

    # Fig 08: Group F - Class Weighting CV Analysis + Reliability Diagram Set B After-Tuning
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))
    opt_cw = pd.read_csv(met_dir / "class_weighting_comparison.csv")
    cw_grp = opt_cw[(opt_cw["Analysis_Type"] == "Optimized_Weighting_Group_CV") & (opt_cw["Feature_Set"] == "B")]
    for idx_m, (wm, grp_w) in enumerate(cw_grp.groupby("Weighting_Mode")):
        axes[0].scatter(grp_w["Model_Family"], grp_w["Best_CV_Mean_AP"], s=90, label=wm)
    axes[0].set_title("Nhóm F — Best CV AP theo Weighting Mode (Set B)"); axes[0].set_ylabel("Best CV AP"); axes[0].legend()

    axes[1].plot([0, 1], [0, 1], "k--", lw=1.2, label="Hiệu chuẩn lý tưởng")
    cal_df = pd.read_csv(met_dir / "candidate_calibration_metrics.csv")
    cal_b = cal_df[(cal_df["Training_Stage"] == "AFTER_TUNING") & (cal_df["Feature_Set"] == "B")]
    for fam, grp_c in cal_b.groupby("Model_Family"):
        axes[1].plot(grp_c["Mean_Predicted_Prob"], grp_c["Observed_Positive_Fraction"], marker="o", ms=4, label=f"{fam} (B)")
    axes[1].set_xlim(0, 1); axes[1].set_ylim(0, 1)
    axes[1].set_title("Reliability Diagram (After-Tuning Set B, Effective Validation)"); axes[1].set_xlabel("Predicted Prob"); axes[1].set_ylabel("Observed Fraction"); axes[1].legend(fontsize=8)
    _save("T08", "fig08_groupF_weighting_and_calibration.png", "Class Weighting & Reliability Diagram", "CV & Effective Validation", "F_Weighting_Calibration")

    # Fig 09: Group G & H - Computational Efficiency (Total Tuning Time, Peak RSS, Size) & Train-CV-Val Gap
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.8))
    tun_time = cv_tune_df.groupby(["Model_Family", "Feature_Set"])["Total_Fit_Time_Sec"].sum().reset_index()
    tun_time["Lbl"] = tun_time["Model_Family"].str[:4] + "(" + tun_time["Feature_Set"] + ")"
    axes[0].bar(tun_time["Lbl"], tun_time["Total_Fit_Time_Sec"], color="#4c72b0")
    axes[0].tick_params(axis="x", rotation=45); axes[0].set_title("Nhóm G — Tổng thời gian 5-Fold Tuning (s)"); axes[0].set_ylabel("Giây")

    axes[1].bar(after_opt["Label"], after_opt["Model_Size_Bytes"] / 1024.0, color="#8172b3")
    axes[1].tick_params(axis="x", rotation=45); axes[1].set_title("Kích thước Pipeline Artifact (KB)"); axes[1].set_ylabel("KB")

    gap_a = pd.read_csv(met_dir / "generalization_gap_analysis.csv")
    gap_after = gap_a[gap_a["Training_Stage"] == "AFTER_TUNING"].reset_index(drop=True)
    x_g = np.arange(len(gap_after))
    axes[2].plot(x_g, gap_after["Train_AP"], marker="o", label="Train AP (62,654)")
    axes[2].plot(x_g, gap_after["CV_Mean_AP"], marker="s", label="CV Mean AP (5 Folds)")
    axes[2].plot(x_g, gap_after["Val_AP"], marker="^", label="Val AP (11,560)")
    axes[2].set_xticks(x_g); axes[2].set_xticklabels(after_opt["Label"], rotation=45, ha="right", fontsize=7.5)
    axes[2].set_title("Nhóm H — Train vs CV vs Validation AP Gap"); axes[2].legend(fontsize=7.5)
    _save("T09", "fig09_groupGH_efficiency_and_generalization_gap.png", "Hiệu năng tính toán & Generalization Gap", "Train / CV / Validation", "GH_Efficiency_Generalization")

    fig_man_df = pd.DataFrame(fig_rows)
    write_csv_atomic(fig_dir / "figure_manifest.csv", fig_man_df)

    return {
        "all_candidate_metrics": all_df,
        "before_after": ba_df,
        "feature_set_ab": ab_df,
        "provisional_ranking": opt_only,
        "figure_manifest": fig_man_df,
    }
