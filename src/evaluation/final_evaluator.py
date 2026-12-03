"""Unified Final Test Evaluator, Independent Math Verification & Registry Sync (TASK 08.10-08.12)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, precision_recall_curve

from src.evaluation.model_evaluator import LONG_METRIC_COLUMNS, evaluate_binary_classifier
from src.evaluation.probability_evaluation import build_calibration_data
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def _independent_ap_step(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Independent step-integral AP verification: sum((R_k - R_{k-1}) * P_k)."""
    prec, rec, _ = precision_recall_curve(y_true, y_score)
    # sklearn precision_recall_curve returns recall decreasing from 1 to 0, ending at R=0, P=1
    return float(-np.sum(np.diff(rec) * prec[:-1]))


def _compute_ece_10bin(y_true: np.ndarray, y_score: np.ndarray) -> float:
    cal = build_calibration_data(y_true, y_score, n_bins=10)
    total = float(cal["Sample_Count"].sum())
    if total <= 0:
        return 0.0
    return float((cal["Sample_Count"] / total * cal["Abs_Gap"]).sum())


def run_final_test_evaluation() -> dict[str, Any]:
    """Compute all Test metrics, independent verification, confusion, calibration, and update registry."""
    mc_cfg = load_yaml_config("configs/main_model_config.yaml")["main_model"]
    main_id = mc_cfg["model_id"]

    reg_df = pd.read_csv(resolve_project_path("artifacts/metrics/final_evaluation/pre_test_model_registry.csv"))
    rt_df = pd.read_csv(resolve_project_path("artifacts/metrics/final_evaluation/test_runtime_metrics.csv")).set_index("Model_ID")
    val_reg = pd.read_csv(resolve_project_path("artifacts/metrics/model_comparison_registry.csv"))
    pred_dir = resolve_project_path("artifacts/predictions/final_evaluation")
    met_dir = resolve_project_path("artifacts/metrics/final_evaluation")
    met_dir.mkdir(parents=True, exist_ok=True)

    wide_rows = []
    long_frames = []
    cm_rows = []
    cal_rows = []
    math_ver_rows = []
    main_cal_bins_df = None

    for _, r in reg_df.iterrows():
        mid = str(r["Model_ID"])
        pred_df = pd.read_parquet(pred_dir / f"{mid}_test_predictions.parquet")
        yt = pred_df["y_true"].to_numpy(dtype="int64")
        ys = pred_df["Y_Score"].to_numpy(dtype="float64")
        eval_cutoff = str(pd.to_datetime(pred_df["prediction_timestamp"]).max())
        rt = rt_df.loc[mid]

        # Retrieve CV/Fit metadata when available
        val_sub = val_reg[val_reg["Model_ID"] == mid]
        cv_mean = float(val_sub["CV_AP_Mean"].iloc[0]) if len(val_sub) else np.nan
        cv_std = float(val_sub["CV_AP_Std"].iloc[0]) if len(val_sub) else np.nan
        fit_sec = float(val_sub["Fit_Time_Sec"].iloc[0]) if len(val_sub) else np.nan
        n_tf = 563 if str(r["Feature_Set"]) in ("A", "A_B_INVARIANT") else (590 if str(r["Feature_Set"]) == "B" else int(r["N_Input_Features"]))

        for proto, thr in [("reference_0.50", 0.50), ("opt_f1_positive", float(r["Locked_Opt_Threshold"]))]:
            exp_id = f"EXP_TASK_08_TEST_{mid.upper()}_{'REF050' if proto == 'reference_0.50' else 'OPTF1'}"
            res = evaluate_binary_classifier(
                yt,
                ys,
                experiment_id=exp_id,
                model_id=mid,
                model_name=f"{r['Model_Family']} ({r['Feature_Set']}, {r['Training_Stage']})",
                model_family=str(r["Model_Family"]),
                feature_set=str(r["Feature_Set"]),
                evaluation_population="Nominal Test (14,171)",
                evaluation_cutoff=eval_cutoff,
                fold_id="OUTER_TEST",
                threshold_protocol=proto,
                threshold=thr,
                fit_time_sec=fit_sec,
                inference_time_sec=float(rt["Test_Inference_Time_Sec"]),
                model_size_bytes=int(rt["Pipeline_Size_Bytes"]),
                peak_rss_mb=float(rt["Peak_RSS_MB"]),
                n_input_features=int(r["N_Input_Features"]),
                n_transformed_features=n_tf,
                source_artifact=str(r["Pipeline_Path"]),
            )
            s = res["summary"]
            long_frames.append(res["long_df"])

            wide_rows.append(
                {
                    "Experiment_ID": exp_id,
                    "Model_ID": mid,
                    "Model_Family": str(r["Model_Family"]),
                    "Feature_Set": str(r["Feature_Set"]),
                    "Training_Stage": str(r["Training_Stage"]),
                    "Role": str(r["Role"]),
                    "Is_Locked_Main_Model": mid == main_id,
                    "Include_In_17_Official_Eval": bool(r["Include_In_17_Official_Eval"]),
                    "Include_In_EXP_PROP_02": bool(r["Include_In_EXP_PROP_02"]),
                    "Threshold_Protocol": proto,
                    "Threshold": float(thr),
                    "Test_N": len(yt),
                    "Test_Positives": int(yt.sum()),
                    "Test_Prevalence": float(yt.mean()),
                    "Test_AP": s["average_precision"],
                    "Test_ROC_AUC": s["roc_auc"],
                    "Test_Brier_Score": s["brier_score"],
                    "Test_Log_Loss": s["log_loss"],
                    "Test_Abs_Cal_Gap": s["abs_calibration_gap"],
                    "Test_Accuracy": s["accuracy"],
                    "Test_Balanced_Accuracy": s["balanced_accuracy"],
                    "Test_Precision_Pos": s["precision_positive"],
                    "Test_Recall_Pos": s["recall_positive"],
                    "Test_F1_Pos": s["f1_positive"],
                    "Test_Macro_F1": s["macro_f1"],
                    "Test_Weighted_F1": s["weighted_f1"],
                    "Test_Specificity": s["specificity"],
                    "Test_FPR": s["false_positive_rate"],
                    "Test_FNR": s["false_negative_rate"],
                    "Test_NPV": s["npv"],
                    "Test_MCC": s["mcc"],
                    "TN": int(s["tn"]),
                    "FP": int(s["fp"]),
                    "FN": int(s["fn"]),
                    "TP": int(s["tp"]),
                    "Alert_Rate": float((int(s["fp"]) + int(s["tp"])) / len(yt)),
                    "Mean_Pred_Score": float(np.mean(ys)),
                    "Std_Pred_Score": float(np.std(ys, ddof=1)),
                    "CV_Mean_AP": cv_mean,
                    "CV_Std_AP": cv_std,
                    "Fit_Time_Sec": fit_sec,
                    "Test_Inference_Time_Sec": float(rt["Test_Inference_Time_Sec"]),
                    "Model_Size_Bytes": int(rt["Pipeline_Size_Bytes"]),
                    "Peak_RSS_MB": float(rt["Peak_RSS_MB"]),
                    "Ranking_Status": "DESCRIPTIVE_TEST_RANKING_ONLY",
                }
            )
            cm_rows.append(
                {
                    "Model_ID": mid,
                    "Model_Family": str(r["Model_Family"]),
                    "Feature_Set": str(r["Feature_Set"]),
                    "Training_Stage": str(r["Training_Stage"]),
                    "Is_Locked_Main_Model": mid == main_id,
                    "Threshold_Protocol": proto,
                    "Threshold": float(thr),
                    "TN": int(s["tn"]),
                    "FP": int(s["fp"]),
                    "FN": int(s["fn"]),
                    "TP": int(s["tp"]),
                    "Alert_Rate": float((int(s["fp"]) + int(s["tp"])) / len(yt)),
                    "Precision_Pos": s["precision_positive"],
                    "Recall_Pos": s["recall_positive"],
                    "F1_Pos": s["f1_positive"],
                }
            )

        ece10 = _compute_ece_10bin(yt, ys)
        cal_rows.append(
            {
                "Model_ID": mid,
                "Model_Family": str(r["Model_Family"]),
                "Feature_Set": str(r["Feature_Set"]),
                "Training_Stage": str(r["Training_Stage"]),
                "Is_Locked_Main_Model": mid == main_id,
                "Test_Prevalence": float(yt.mean()),
                "Mean_Pred_Probability": float(np.mean(ys)),
                "Abs_Calibration_Gap": abs(float(np.mean(ys)) - float(yt.mean())),
                "Test_Brier_Score": float(np.mean((ys - yt) ** 2)),
                "ECE_10Bin": ece10,
            }
        )
        if mid == main_id:
            main_cal_bins_df = build_calibration_data(yt, ys, n_bins=10)

        # Independent mathematical verification at opt_f1_positive for all 19 models
        opt_thr = float(r["Locked_Opt_Threshold"])
        yp_ind = (ys >= opt_thr).astype("int64")
        tp_i = int(np.sum((yt == 1) & (yp_ind == 1)))
        fp_i = int(np.sum((yt == 0) & (yp_ind == 1)))
        fn_i = int(np.sum((yt == 1) & (yp_ind == 0)))
        tn_i = int(np.sum((yt == 0) & (yp_ind == 0)))
        acc_i = (tp_i + tn_i) / len(yt)
        prec_i = tp_i / (tp_i + fp_i) if (tp_i + fp_i) > 0 else np.nan
        rec_i = tp_i / (tp_i + fn_i) if (tp_i + fn_i) > 0 else np.nan
        f1_i = (2 * tp_i) / (2 * tp_i + fp_i + fn_i) if (2 * tp_i + fp_i + fn_i) > 0 else 0.0
        brier_i = float(np.mean((ys - yt) ** 2))
        ap_step_i = _independent_ap_step(yt, ys)
        ap_sk = float(average_precision_score(yt, ys))
        ev_opt = [x for x in wide_rows if x["Model_ID"] == mid and x["Threshold_Protocol"] == "opt_f1_positive"][-1]
        diffs = [
            abs(ap_step_i - float(ev_opt["Test_AP"])),
            abs(ap_sk - float(ev_opt["Test_AP"])),
            abs(acc_i - float(ev_opt["Test_Accuracy"])),
            abs(rec_i - float(ev_opt["Test_Recall_Pos"])),
            abs(f1_i - float(ev_opt["Test_F1_Pos"])),
            abs(brier_i - float(ev_opt["Test_Brier_Score"])),
        ]
        if not np.isnan(prec_i) and not np.isnan(float(ev_opt["Test_Precision_Pos"])):
            diffs.append(abs(prec_i - float(ev_opt["Test_Precision_Pos"])))
        max_diff = max(diffs)
        math_ver_rows.append(
            {
                "Model_ID": mid,
                "AP_Evaluator": float(ev_opt["Test_AP"]),
                "AP_Step_Integral": ap_step_i,
                "F1_Evaluator": float(ev_opt["Test_F1_Pos"]),
                "F1_Formula": f1_i,
                "Brier_Evaluator": float(ev_opt["Test_Brier_Score"]),
                "Brier_Formula": brier_i,
                "Max_Abs_Verification_Diff": max_diff,
                "Verification_Status": "PASS" if max_diff < 1e-12 else "FAIL",
            }
        )

    wide_df = pd.DataFrame(wide_rows)
    wide_df.to_csv(met_dir / "test_all_models_metrics.csv", index=False, encoding="utf-8")

    long_df = pd.concat(long_frames, ignore_index=True)[LONG_METRIC_COLUMNS]
    long_df.to_csv(met_dir / "test_all_models_long_metrics.csv", index=False, encoding="utf-8")

    off17 = wide_df[wide_df["Include_In_17_Official_Eval"] == True].copy()
    # Add descriptive rank on Test AP within opt_f1_positive rows
    opt17 = off17[off17["Threshold_Protocol"] == "opt_f1_positive"].sort_values("Test_AP", ascending=False).reset_index(drop=True)
    rank_map = {m: idx + 1 for idx, m in enumerate(opt17["Model_ID"])}
    off17["Descriptive_Test_AP_Rank"] = off17["Model_ID"].map(rank_map)
    off17.to_csv(met_dir / "test_official_17_states_metrics.csv", index=False, encoding="utf-8")

    # Before vs After tuning on Test (8 pairs x 2 thresholds)
    cand16_opt = wide_df[(wide_df["Include_In_17_Official_Eval"] == True) & (wide_df["Model_ID"] != "dummy_prior") & (wide_df["Threshold_Protocol"] == "opt_f1_positive")]
    ba_rows = []
    for fam in ["logistic_regression", "decision_tree", "random_forest", "lightgbm"]:
        for fs in ["A", "B"]:
            b_r = cand16_opt[(cand16_opt["Model_Family"] == fam) & (cand16_opt["Feature_Set"] == fs) & (cand16_opt["Training_Stage"] == "BEFORE_TUNING")].iloc[0]
            a_r = cand16_opt[(cand16_opt["Model_Family"] == fam) & (cand16_opt["Feature_Set"] == fs) & (cand16_opt["Training_Stage"] == "AFTER_TUNING")].iloc[0]
            ba_rows.append(
                {
                    "Model_Family": fam,
                    "Feature_Set": fs,
                    "Before_Test_AP": float(b_r["Test_AP"]),
                    "After_Test_AP": float(a_r["Test_AP"]),
                    "Delta_Test_AP": float(a_r["Test_AP"] - b_r["Test_AP"]),
                    "Before_Test_ROC_AUC": float(b_r["Test_ROC_AUC"]),
                    "After_Test_ROC_AUC": float(a_r["Test_ROC_AUC"]),
                    "Delta_Test_ROC_AUC": float(a_r["Test_ROC_AUC"] - b_r["Test_ROC_AUC"]),
                    "Before_Test_Brier": float(b_r["Test_Brier_Score"]),
                    "After_Test_Brier": float(a_r["Test_Brier_Score"]),
                    "Delta_Test_Brier": float(a_r["Test_Brier_Score"] - b_r["Test_Brier_Score"]),
                    "Before_Test_F1_Opt": float(b_r["Test_F1_Pos"]),
                    "After_Test_F1_Opt": float(a_r["Test_F1_Pos"]),
                    "Delta_Test_F1_Opt": float(a_r["Test_F1_Pos"] - b_r["Test_F1_Pos"]),
                }
            )
    pd.DataFrame(ba_rows).to_csv(met_dir / "test_before_after_tuning.csv", index=False, encoding="utf-8")

    # Feature Set A vs B on Test (After tuning + Before tuning)
    ab_rows = []
    for stg in ["BEFORE_TUNING", "AFTER_TUNING"]:
        for fam in ["logistic_regression", "decision_tree", "random_forest", "lightgbm"]:
            ra = cand16_opt[(cand16_opt["Model_Family"] == fam) & (cand16_opt["Feature_Set"] == "A") & (cand16_opt["Training_Stage"] == stg)].iloc[0]
            rb = cand16_opt[(cand16_opt["Model_Family"] == fam) & (cand16_opt["Feature_Set"] == "B") & (cand16_opt["Training_Stage"] == stg)].iloc[0]
            ab_rows.append(
                {
                    "Training_Stage": stg,
                    "Model_Family": fam,
                    "SetA_Test_AP": float(ra["Test_AP"]),
                    "SetB_Test_AP": float(rb["Test_AP"]),
                    "Delta_Test_AP_B_Minus_A": float(rb["Test_AP"] - ra["Test_AP"]),
                    "Meets_Practical_Threshold_0005": float(rb["Test_AP"] - ra["Test_AP"]) >= 0.005,
                    "SetA_Test_ROC_AUC": float(ra["Test_ROC_AUC"]),
                    "SetB_Test_ROC_AUC": float(rb["Test_ROC_AUC"]),
                    "SetA_Test_Brier": float(ra["Test_Brier_Score"]),
                    "SetB_Test_Brier": float(rb["Test_Brier_Score"]),
                    "SetA_Test_F1_Opt": float(ra["Test_F1_Pos"]),
                    "SetB_Test_F1_Opt": float(rb["Test_F1_Pos"]),
                    "EXP02_Bootstrap_Note": "Point estimate only in TASK 08; formal Paired Block Bootstrap CI in TASK 09",
                }
            )
    pd.DataFrame(ab_rows).to_csv(met_dir / "test_feature_set_ab_comparison.csv", index=False, encoding="utf-8")

    # Controlled Ablation A -> B1 -> B2 -> B3 on Test
    abl_opt = wide_df[(wide_df["Include_In_EXP_PROP_02"] == True) & (wide_df["Threshold_Protocol"] == "opt_f1_positive")].copy()
    abl_a_ap = float(abl_opt.loc[abl_opt["Feature_Set"] == "A", "Test_AP"].iloc[0])
    abl_rows = []
    for var in ["A", "B1", "B2", "B3"]:
        fs_match = "A" if var == "A" else ("B" if var == "B3" else var)
        row_v = abl_opt[abl_opt["Feature_Set"] == fs_match].iloc[0]
        abl_rows.append(
            {
                "Ablation_Variant": var,
                "Model_ID": row_v["Model_ID"],
                "Feature_Count": 66 if var == "A" else (82 if var == "B1" else (77 if var == "B2" else 93)),
                "Locked_Threshold": float(row_v["Threshold"]),
                "Test_AP": float(row_v["Test_AP"]),
                "Delta_Test_AP_vs_A": float(row_v["Test_AP"] - abl_a_ap),
                "Test_ROC_AUC": float(row_v["Test_ROC_AUC"]),
                "Test_Brier_Score": float(row_v["Test_Brier_Score"]),
                "Test_Precision_Pos": float(row_v["Test_Precision_Pos"]),
                "Test_Recall_Pos": float(row_v["Test_Recall_Pos"]),
                "Test_F1_Pos": float(row_v["Test_F1_Pos"]),
                "Status": "PRE_TEST_LOCKED_POINT_ESTIMATE_FOR_TASK09_BOOTSTRAP",
            }
        )
    pd.DataFrame(abl_rows).to_csv(met_dir / "test_controlled_ablation_summary.csv", index=False, encoding="utf-8")

    pd.DataFrame(cm_rows).to_csv(met_dir / "test_confusion_matrices.csv", index=False, encoding="utf-8")
    pd.DataFrame(cal_rows).to_csv(met_dir / "test_calibration_metrics.csv", index=False, encoding="utf-8")
    if main_cal_bins_df is not None:
        main_cal_bins_df.to_csv(met_dir / "main_model_test_calibration_bins.csv", index=False, encoding="utf-8")

    math_df = pd.DataFrame(math_ver_rows)
    math_df.to_csv(met_dir / "test_metric_verification.csv", index=False, encoding="utf-8")
    if not (math_df["Verification_Status"] == "PASS").all():
        raise RuntimeError("Independent mathematical verification on Test failed")

    # Threshold comparison table (0.50 vs Opt F1+ across all 19 models)
    thr_rows = []
    for mid in reg_df["Model_ID"]:
        r05 = wide_df[(wide_df["Model_ID"] == mid) & (wide_df["Threshold_Protocol"] == "reference_0.50")].iloc[0]
        rop = wide_df[(wide_df["Model_ID"] == mid) & (wide_df["Threshold_Protocol"] == "opt_f1_positive")].iloc[0]
        thr_rows.append(
            {
                "Model_ID": mid,
                "Model_Family": r05["Model_Family"],
                "Feature_Set": r05["Feature_Set"],
                "Training_Stage": r05["Training_Stage"],
                "Is_Locked_Main_Model": bool(r05["Is_Locked_Main_Model"]),
                "Locked_Opt_Threshold": float(rop["Threshold"]),
                "Ref050_Precision_Pos": r05["Test_Precision_Pos"],
                "Ref050_Recall_Pos": r05["Test_Recall_Pos"],
                "Ref050_F1_Pos": r05["Test_F1_Pos"],
                "Ref050_Alert_Rate": r05["Alert_Rate"],
                "OptF1_Precision_Pos": rop["Test_Precision_Pos"],
                "OptF1_Recall_Pos": rop["Test_Recall_Pos"],
                "OptF1_F1_Pos": rop["Test_F1_Pos"],
                "OptF1_Alert_Rate": rop["Alert_Rate"],
                "Delta_F1_Opt_Minus_Ref050": float(rop["Test_F1_Pos"] - r05["Test_F1_Pos"]),
            }
        )
    pd.DataFrame(thr_rows).to_csv(met_dir / "test_threshold_comparison.csv", index=False, encoding="utf-8")

    # Update Single Source of Truth model_comparison_registry.csv cleanly (idempotent: strip prior TASK_08 rows first)
    base_reg = val_reg[val_reg["Task_ID"] != "TASK_08"].copy()
    add_rows = []
    for _, r in wide_df[wide_df["Include_In_17_Official_Eval"] == True].iterrows():
        status_tag = (
            "SELECTED_MAIN_MODEL_BEFORE_TEST"
            if bool(r["Is_Locked_Main_Model"])
            else ("OFFICIAL_BASELINE_TEST" if r["Model_ID"] == "dummy_prior" else "CANDIDATE_EVAL_ONLY_TEST")
        )
        add_rows.append(
            {
                "Experiment_ID": r["Experiment_ID"],
                "Task_ID": "TASK_08",
                "Model_ID": r["Model_ID"],
                "Model_Name": f"{r['Model_Family']} ({r['Feature_Set']}, {r['Training_Stage']})",
                "Model_Family": r["Model_Family"],
                "Feature_Set": r["Feature_Set"],
                "Evaluation_Population": "Nominal Test",
                "Threshold_Protocol": r["Threshold_Protocol"],
                "Threshold": r["Threshold"],
                "Status": status_tag,
                "Average_Precision": r["Test_AP"],
                "ROC_AUC": r["Test_ROC_AUC"],
                "Brier_Score": r["Test_Brier_Score"],
                "Log_Loss": r["Test_Log_Loss"],
                "Accuracy": r["Test_Accuracy"],
                "Balanced_Accuracy": r["Test_Balanced_Accuracy"],
                "Recall_Positive": r["Test_Recall_Pos"],
                "Precision_Positive": r["Test_Precision_Pos"],
                "F1_Positive": r["Test_F1_Pos"],
                "Macro_F1": r["Test_Macro_F1"],
                "Weighted_F1": r["Test_Weighted_F1"],
                "Specificity": r["Test_Specificity"],
                "FPR": r["Test_FPR"],
                "FNR": r["Test_FNR"],
                "CV_AP_Mean": r["CV_Mean_AP"],
                "CV_AP_Std": r["CV_Std_AP"],
                "Fit_Time_Sec": r["Fit_Time_Sec"],
                "Inference_Time_Sec": r["Test_Inference_Time_Sec"],
                "Model_Size_Bytes": r["Model_Size_Bytes"],
                "Peak_RSS_MB": r["Peak_RSS_MB"],
                "Notes": f"{r['Ranking_Status']} | {r['Role']}",
            }
        )
    updated_reg = pd.concat([base_reg, pd.DataFrame(add_rows)], ignore_index=True)
    updated_reg.to_csv(resolve_project_path("artifacts/metrics/model_comparison_registry.csv"), index=False, encoding="utf-8")

    return {
        "official_17_opt": opt17,
        "main_test_opt": opt17[opt17["Model_ID"] == main_id].iloc[0].to_dict(),
        "max_math_verification_diff": float(math_df["Max_Abs_Verification_Diff"].max()),
    }
