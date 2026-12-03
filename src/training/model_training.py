"""TASK 07 Training Engine: Before-Tuning, Resume-Safe 5-Fold Tuning, Best CV Selection & After-Tuning Option A Fits."""

from __future__ import annotations

import json
import os
import time
import warnings
from datetime import datetime
from typing import Any

import numpy as np
import pandas as pd
import psutil
from sklearn.exceptions import ConvergenceWarning

from src.evaluation.classification_metrics import compute_threshold_metrics
from src.evaluation.metric_definitions import extract_positive_proba
from src.evaluation.model_evaluator import evaluate_binary_classifier
from src.evaluation.probability_evaluation import compute_probability_metrics
from src.evaluation.threshold_selection import search_optimal_threshold_f1
from src.preprocessing.pipeline_factory import MODEL_FAMILY_MAP, build_model_pipeline
from src.training.fold_runner import FoldContextManager, extract_model_complexity_metrics, run_single_fold_evaluation
from src.training.model_serialization import run_inference_smoke_test, serialize_and_verify_pipeline
from src.training.search_state import (
    compute_protocol_hash,
    load_existing_fold_results,
    persist_tuning_progress,
    write_csv_atomic,
    write_json_atomic,
)
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


CANDIDATE_FAMILIES = ["logistic_regression", "decision_tree", "random_forest", "lightgbm"]


def _error_type_series(y_true: np.ndarray, y_pred: np.ndarray) -> np.ndarray:
    out = np.empty(len(y_true), dtype=object)
    out[(y_true == 0) & (y_pred == 0)] = "TN"
    out[(y_true == 0) & (y_pred == 1)] = "FP"
    out[(y_true == 1) & (y_pred == 0)] = "FN"
    out[(y_true == 1) & (y_pred == 1)] = "TP"
    return out


def _fit_evaluate_and_save_outer_candidate(
    *,
    ctx: FoldContextManager,
    model_family: str,
    feature_set: str,
    training_stage: str,
    params: dict[str, Any],
    cv_folds_df: pd.DataFrame,
    oof_df: pd.DataFrame,
    model_cfg: dict[str, Any],
) -> dict[str, Any]:
    """Fit full Pipeline on Effective Train (62,654), evaluate Train/Val (0.50 & opt F1+), serialize & save predictions."""
    outer = ctx.get_outer_raw_splits(feature_set)
    stage_slug = "before_tuning" if training_stage == "BEFORE_TUNING" else "after_tuning"
    model_id = f"{model_family}_{feature_set.lower()}_{stage_slug}"
    cw = params.get("class_weight")
    w_mode = "unweighted" if cw is None else str(cw)

    pipe = build_model_pipeline(model_family, feature_set, ctx.datasets["B"]["feature_names"], model_cfg=model_cfg, **params)

    t0 = time.perf_counter()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        pipe.fit(outer["X_tr"], outer["y_tr"])
    fit_sec = time.perf_counter() - t0
    conv_warns = [str(w.message) for w in caught if issubclass(w.category, ConvergenceWarning)]

    t_p0 = time.perf_counter()
    score_tr = extract_positive_proba(pipe, outer["X_tr"], positive_label=1)
    pred_tr_sec = time.perf_counter() - t_p0

    t_p1 = time.perf_counter()
    score_va = extract_positive_proba(pipe, outer["X_va"], positive_label=1)
    pred_va_sec = time.perf_counter() - t_p1

    # Optimal threshold F1+ on Effective Validation ONLY
    thr_res = search_optimal_threshold_f1(outer["y_va"], score_va, reference_threshold=0.50)
    opt_thr = float(thr_res["best_threshold"])

    comp = extract_model_complexity_metrics(pipe.named_steps["classifier"], model_family)
    comp["converged"] = len(conv_warns) == 0
    comp["convergence_warnings"] = len(conv_warns)
    rss_now = psutil.Process(os.getpid()).memory_info().rss / (1024.0 * 1024.0)

    # Save coefficient mapping for Logistic Regression (serves TASK 10 explainability)
    if model_family == "logistic_regression":
        met_dir = resolve_project_path("artifacts/metrics/trained")
        met_dir.mkdir(parents=True, exist_ok=True)
        prep = pipe.named_steps["preprocessor"]
        tf_names = prep.get_feature_names_out().tolist()
        coefs = pipe.named_steps["classifier"].coef_.ravel()
        pd.DataFrame(
            {"Feature_Name": tf_names, "Coefficient": coefs, "Abs_Coefficient": np.abs(coefs)}
        ).sort_values("Abs_Coefficient", ascending=False).to_csv(
            met_dir / f"lr_coefficients_{feature_set.lower()}_{stage_slug}.csv", index=False, encoding="utf-8"
        )

    # Evaluate Train Ref 0.50, Val Ref 0.50, Val Opt F1+ using Shared Evaluation Framework
    eval_tr_ref = evaluate_binary_classifier(
        outer["y_tr"], score_tr,
        experiment_id=f"EXP_{model_id.upper()}_OUTER",
        model_id=model_id,
        model_name=f"{model_family} ({feature_set}, {stage_slug})",
        model_family=model_family,
        feature_set=feature_set,
        evaluation_population="Effective Train",
        evaluation_cutoff=outer["c_val"],
        fold_id="OUTER",
        threshold_protocol="reference_0.50",
        threshold=0.50,
        fit_time_sec=fit_sec,
        inference_time_sec=pred_tr_sec,
        peak_rss_mb=rss_now,
        n_input_features=len(outer["feature_names"]),
        source_artifact=f"artifacts/predictions/trained/{model_id}_train_predictions.parquet",
    )
    eval_va_ref = evaluate_binary_classifier(
        outer["y_va"], score_va,
        experiment_id=f"EXP_{model_id.upper()}_OUTER",
        model_id=model_id,
        model_name=f"{model_family} ({feature_set}, {stage_slug})",
        model_family=model_family,
        feature_set=feature_set,
        evaluation_population="Effective Validation",
        evaluation_cutoff=outer["c_test"],
        fold_id="OUTER",
        threshold_protocol="reference_0.50",
        threshold=0.50,
        fit_time_sec=fit_sec,
        inference_time_sec=pred_va_sec,
        peak_rss_mb=rss_now,
        n_input_features=len(outer["feature_names"]),
        source_artifact=f"artifacts/predictions/trained/{model_id}_val_predictions.parquet",
    )
    eval_va_opt = evaluate_binary_classifier(
        outer["y_va"], score_va,
        experiment_id=f"EXP_{model_id.upper()}_OUTER",
        model_id=model_id,
        model_name=f"{model_family} ({feature_set}, {stage_slug})",
        model_family=model_family,
        feature_set=feature_set,
        evaluation_population="Effective Validation",
        evaluation_cutoff=outer["c_test"],
        fold_id="OUTER",
        threshold_protocol="opt_f1_positive",
        threshold=opt_thr,
        fit_time_sec=fit_sec,
        inference_time_sec=pred_va_sec,
        peak_rss_mb=rss_now,
        n_input_features=len(outer["feature_names"]),
        source_artifact=f"artifacts/predictions/trained/{model_id}_val_predictions.parquet",
    )

    # Serialize full Pipeline & verify immediate reload parity
    ser_info = serialize_and_verify_pipeline(
        pipeline=pipe,
        model_family=model_family,
        feature_set=feature_set,
        training_stage=training_stage,
        hyperparameters=params,
        weighting_mode=w_mode,
        train_id_hash=outer["train_id_hash"],
        train_cutoff=outer["c_val"],
        input_features=outer["feature_names"],
        X_val_raw=outer["X_va"],
        expected_val_scores=score_va,
        opt_threshold=opt_thr,
        fit_time_sec=fit_sec,
        val_summary_ref=eval_va_ref["summary"],
        val_summary_opt=eval_va_opt["summary"],
        complexity_meta=comp,
    )
    if ser_info["reload_status"] != "PASS":
        raise RuntimeError(f"Reload parity FAILED for {model_id}!")

    # Save prediction artifacts matching exact Section 29.1 schema
    pred_dir = resolve_project_path("artifacts/predictions/trained")
    pred_dir.mkdir(parents=True, exist_ok=True)

    y_pred_tr_ref = (score_tr >= 0.50).astype("int64")
    y_pred_tr_opt = (score_tr >= opt_thr).astype("int64")
    tr_pred_df = pd.DataFrame(
        {
            "Order_ID": outer["tr_order_ids"],
            "Model_ID": model_id,
            "Feature_Set": feature_set,
            "Training_Stage": training_stage,
            "Dataset_Version": "Olist_v2_FE_v1",
            "Split_Version": "SPLIT_T1_V1",
            "Evaluation_Population": "Effective Train",
            "Fold_ID": "OUTER",
            "Prediction_Timestamp": outer["tr_timestamps"],
            "Y_True": outer["y_tr"],
            "Y_Score": score_tr,
            "Y_Pred_Reference": y_pred_tr_ref,
            "Reference_Threshold": 0.50,
            "Y_Pred_Optimized": y_pred_tr_opt,
            "Optimized_Threshold": opt_thr,
            "Error_Type": _error_type_series(outer["y_tr"], y_pred_tr_opt),
        }
    )
    tr_pred_df.to_parquet(pred_dir / f"{model_id}_train_predictions.parquet", index=False)

    y_pred_va_ref = (score_va >= 0.50).astype("int64")
    y_pred_va_opt = (score_va >= opt_thr).astype("int64")
    va_pred_df = pd.DataFrame(
        {
            "Order_ID": outer["va_order_ids"],
            "Model_ID": model_id,
            "Feature_Set": feature_set,
            "Training_Stage": training_stage,
            "Dataset_Version": "Olist_v2_FE_v1",
            "Split_Version": "SPLIT_T1_V1",
            "Evaluation_Population": "Effective Validation",
            "Fold_ID": "OUTER",
            "Prediction_Timestamp": outer["va_timestamps"],
            "Y_True": outer["y_va"],
            "Y_Score": score_va,
            "Y_Pred_Reference": y_pred_va_ref,
            "Reference_Threshold": 0.50,
            "Y_Pred_Optimized": y_pred_va_opt,
            "Optimized_Threshold": opt_thr,
            "Error_Type": _error_type_series(outer["y_va"], y_pred_va_opt),
        }
    )
    va_pred_df.to_parquet(pred_dir / f"{model_id}_val_predictions.parquet", index=False)

    oof_save = oof_df.copy()
    oof_save["Model_ID"] = model_id
    oof_save["Feature_Set"] = feature_set
    oof_save["Training_Stage"] = training_stage
    oof_save["Dataset_Version"] = "Olist_v2_FE_v1"
    oof_save["Split_Version"] = "SPLIT_T1_V1"
    oof_save["Evaluation_Population"] = "CV_OOF_Effective_Validation"
    oof_y_ref = (oof_save["Y_Score"].to_numpy() >= 0.50).astype("int64")
    oof_y_opt = (oof_save["Y_Score"].to_numpy() >= opt_thr).astype("int64")
    oof_save["Y_Pred_Reference"] = oof_y_ref
    oof_save["Reference_Threshold"] = 0.50
    oof_save["Y_Pred_Optimized"] = oof_y_opt
    oof_save["Optimized_Threshold"] = opt_thr
    oof_save["Error_Type"] = _error_type_series(oof_save["Y_True"].to_numpy(dtype="int64"), oof_y_opt)
    oof_save.to_parquet(pred_dir / f"{model_id}_oof_predictions.parquet", index=False)

    # CV Summary from 5 folds (unweighted mean & sample std ddof=1)
    cv_aps = cv_folds_df["Average_Precision"].to_numpy(dtype="float64")
    cv_deltas = cv_folds_df["Delta_AP_vs_Dummy"].to_numpy(dtype="float64")
    cv_summary = {
        "cv_mean_ap": float(np.mean(cv_aps)),
        "cv_std_ap": float(np.std(cv_aps, ddof=1)),
        "cv_min_ap": float(np.min(cv_aps)),
        "cv_max_ap": float(np.max(cv_aps)),
        "cv_mean_delta_ap": float(np.mean(cv_deltas)),
        "cv_mean_roc_auc": float(cv_folds_df["ROC_AUC"].mean()),
        "cv_std_roc_auc": float(cv_folds_df["ROC_AUC"].std(ddof=1)),
        "cv_mean_brier": float(cv_folds_df["Brier_Score"].mean()),
        "cv_std_brier": float(cv_folds_df["Brier_Score"].std(ddof=1)),
        "cv_mean_recall_ref05": float(cv_folds_df["Recall_Pos_Ref05"].mean()),
        "cv_mean_f1_ref05": float(cv_folds_df["F1_Pos_Ref05"].mean()),
        "cv_mean_fit_time_sec": float(cv_folds_df["Fit_Time_Sec"].mean()),
    }

    return {
        "model_id": model_id,
        "model_family": model_family,
        "feature_set": feature_set,
        "training_stage": training_stage,
        "weighting_mode": w_mode,
        "hyperparameters": params,
        "opt_threshold": opt_thr,
        "fit_time_sec": fit_sec,
        "pred_tr_sec": pred_tr_sec,
        "pred_va_sec": pred_va_sec,
        "peak_rss_mb": rss_now,
        "n_input_features": len(outer["feature_names"]),
        "complexity": comp,
        "ser_info": ser_info,
        "cv_summary": cv_summary,
        "cv_folds_records": cv_folds_df.to_dict(orient="records"),
        "train_ref_summary": eval_tr_ref["summary"],
        "val_ref_summary": eval_va_ref["summary"],
        "val_opt_summary": eval_va_opt["summary"],
        "val_ref_report": eval_va_ref["classification_report"].to_dict(orient="records"),
        "val_opt_report": eval_va_opt["classification_report"].to_dict(orient="records"),
        "val_calibration_bins": eval_va_ref["calibration_bins"].to_dict(orient="records"),
        "long_dfs": pd.concat([eval_tr_ref["long_df"], eval_va_ref["long_df"], eval_va_opt["long_df"]], ignore_index=True),
        "val_scores_path": f"artifacts/predictions/trained/{model_id}_val_predictions.parquet",
        "oof_scores_path": f"artifacts/predictions/trained/{model_id}_oof_predictions.parquet",
    }


def run_before_tuning_all(ctx: FoldContextManager) -> list[dict[str, Any]]:
    """Train & evaluate all 8 BEFORE_TUNING reference configurations across 5-fold CV + Outer Train/Val."""
    m_cfg = load_yaml_config("configs/model_config.yaml")
    cand_lookup = {e["id"]: e for e in m_cfg["models"]["candidates"]}
    protocol_hash = compute_protocol_hash()
    results: list[dict[str, Any]] = []

    for fs in ["A", "B"]:
        for fam in CANDIDATE_FAMILIES:
            params = dict(cand_lookup[fam].get("default_params", {}))
            params["class_weight"] = None
            cid = f"BEFORE_{fam[:4].upper()}_{fs}"

            f_rows = []
            oof_chunks = []
            for fid in range(1, 6):
                out = run_single_fold_evaluation(
                    ctx=ctx,
                    candidate_id=cid,
                    model_family=fam,
                    feature_set=fs,
                    fold_id=fid,
                    params=params,
                    protocol_hash=protocol_hash,
                    model_cfg=m_cfg,
                    return_oof=True,
                )
                f_rows.append(out["row"])
                oof_chunks.append(out["oof_df"])

            cv_df = pd.DataFrame(f_rows)
            oof_df = pd.concat(oof_chunks, ignore_index=True)
            res = _fit_evaluate_and_save_outer_candidate(
                ctx=ctx,
                model_family=fam,
                feature_set=fs,
                training_stage="BEFORE_TUNING",
                params=params,
                cv_folds_df=cv_df,
                oof_df=oof_df,
                model_cfg=m_cfg,
            )
            results.append(res)
            print(f"[BEFORE_TUNING] {fam} | Set {fs} | CV_AP={res['cv_summary']['cv_mean_ap']:.6f} | Val_AP={res['val_ref_summary']['average_precision']:.6f} | Opt_F1+={res['val_opt_summary']['f1_positive']:.6f}")

    # Persist lightweight summary (excluding heavy long_dfs DataFrame object)
    tun_dir = resolve_project_path("artifacts/tuning")
    serializable = [{k: v for k, v in r.items() if k != "long_dfs"} for r in results]
    write_json_atomic(tun_dir / "before_tuning_results.json", serializable)
    return results


def _aggregate_tuning_outputs(
    *,
    cand_reg: pd.DataFrame,
    fold_rows: list[dict[str, Any]],
    failures: list[dict[str, Any]],
    retries: list[dict[str, Any]],
    resume_audits: list[dict[str, Any]],
    protocol_hash: str,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Reconcile fold rows into tuning_trial_log.csv and tuning_cv_summary.csv cleanly."""
    fdf = pd.DataFrame(fold_rows)
    trial_rows: list[dict[str, Any]] = []
    cv_sum_rows: list[dict[str, Any]] = []

    for _, cr in cand_reg.iterrows():
        cid = cr["Candidate_ID"]
        sub = fdf[fdf["Candidate_ID"] == cid].sort_values("Fold_ID") if not fdf.empty else pd.DataFrame()
        n_done = int(sub["Fold_ID"].nunique()) if not sub.empty else 0
        status = "COMPLETED" if n_done == 5 else ("PARTIAL" if n_done > 0 else "PLANNED")

        if n_done == 5:
            aps = sub["Average_Precision"].to_numpy(dtype="float64")
            cv_mean_ap = float(np.mean(aps))
            cv_std_ap = float(np.std(aps, ddof=1))
            cv_sum_rows.append(
                {
                    "Candidate_ID": cid,
                    "Model_Family": cr["Model_Family"],
                    "Feature_Set": cr["Feature_Set"],
                    "Weighting_Mode": cr["Weighting_Mode"],
                    "Candidate_Order": int(cr["Candidate_Order"]),
                    "Hyperparameters_JSON": cr["Hyperparameters_JSON"],
                    "N_Folds_Completed": 5,
                    "CV_Mean_AP": cv_mean_ap,
                    "CV_Std_AP": cv_std_ap,
                    "CV_Min_AP": float(np.min(aps)),
                    "CV_Max_AP": float(np.max(aps)),
                    "CV_Mean_Delta_AP": float(sub["Delta_AP_vs_Dummy"].mean()),
                    "CV_Mean_ROC_AUC": float(sub["ROC_AUC"].mean()),
                    "CV_Std_ROC_AUC": float(sub["ROC_AUC"].std(ddof=1)),
                    "CV_Mean_Brier_Score": float(sub["Brier_Score"].mean()),
                    "CV_Mean_Log_Loss": float(sub["Log_Loss"].mean()),
                    "CV_Mean_Recall_Ref05": float(sub["Recall_Pos_Ref05"].mean()),
                    "CV_Mean_F1_Ref05": float(sub["F1_Pos_Ref05"].mean()),
                    "CV_Mean_Precision_Ref05": float(sub["Precision_Pos_Ref05"].mean(skipna=True)) if sub["Precision_Pos_Ref05"].notna().any() else np.nan,
                    "Total_Fit_Time_Sec": float(sub["Fit_Time_Sec"].sum()),
                    "Mean_Fit_Time_Sec": float(sub["Fit_Time_Sec"].mean()),
                    "Max_Peak_RSS_MB": float(sub["Peak_RSS_MB"].max()),
                    "All_Folds_Converged": bool(sub["Converged"].all()),
                    "Total_Convergence_Warnings": int(sub["Convergence_Warning_Count"].sum()),
                    "Fold_1_AP": float(aps[0]),
                    "Fold_2_AP": float(aps[1]),
                    "Fold_3_AP": float(aps[2]),
                    "Fold_4_AP": float(aps[3]),
                    "Fold_5_AP": float(aps[4]),
                }
            )
            mean_ap_log = cv_mean_ap
        else:
            mean_ap_log = np.nan

        trial_rows.append(
            {
                "Candidate_ID": cid,
                "Model_Family": cr["Model_Family"],
                "Feature_Set": cr["Feature_Set"],
                "Weighting_Mode": cr["Weighting_Mode"],
                "Candidate_Hash": cr["Candidate_Hash"],
                "Protocol_Hash": protocol_hash,
                "Planned_Folds": int(cr["Planned_Folds"]),
                "Completed_Folds": n_done,
                "CV_Mean_AP": mean_ap_log,
                "Total_Fit_Time_Sec": float(sub["Fit_Time_Sec"].sum()) if not sub.empty else 0.0,
                "Status": status,
            }
        )

    persist_tuning_progress(
        fold_rows=fold_rows,
        trial_rows=trial_rows,
        failures=failures,
        retries=retries,
        resume_audits=resume_audits,
        protocol_hash=protocol_hash,
        planned_total_trials=len(cand_reg),
    )

    cv_sum_df = pd.DataFrame(cv_sum_rows)
    if not cv_sum_df.empty:
        write_csv_atomic(resolve_project_path("artifacts/tuning/tuning_cv_summary.csv"), cv_sum_df)
    return pd.DataFrame(trial_rows), cv_sum_df


def run_temporal_tuning(
    ctx: FoldContextManager,
    *,
    families: list[str] | None = None,
    resume: bool = True,
) -> pd.DataFrame:
    """Execute 5-fold Expanding Window tuning on locked candidate registry with per-candidate atomic resume."""
    m_cfg = load_yaml_config("configs/model_config.yaml")
    cand_reg = pd.read_csv(resolve_project_path("artifacts/tuning/search_candidate_registry.csv"))
    protocol_hash = compute_protocol_hash()

    if resume:
        existing_df, resume_audits = load_existing_fold_results(protocol_hash)
    else:
        existing_df = pd.DataFrame()
        resume_audits = [
            {
                "Audit_Timestamp": datetime.now().isoformat(timespec="seconds"),
                "Protocol_Hash": protocol_hash,
                "Existing_Rows": 0,
                "Valid_Reused_Rows": 0,
                "Incompatible_Dropped_Rows": 0,
                "Note": "Fresh run requested (--no-resume)",
            }
        ]

    fold_rows: list[dict[str, Any]] = existing_df.to_dict(orient="records") if not existing_df.empty else []
    done_keys: set[tuple[str, int]] = set(
        zip(existing_df["Candidate_ID"].astype(str), existing_df["Fold_ID"].astype(int))
    ) if not existing_df.empty else set()

    failures: list[dict[str, Any]] = []
    retries: list[dict[str, Any]] = []

    target_fams = families or CANDIDATE_FAMILIES
    target_rows = cand_reg[cand_reg["Model_Family"].isin(target_fams)].copy()

    for _, cr in target_rows.iterrows():
        cid = str(cr["Candidate_ID"])
        fam = str(cr["Model_Family"])
        fs = str(cr["Feature_Set"])
        params = json.loads(str(cr["Hyperparameters_JSON"]))

        updated_any = False
        for fid in range(1, 6):
            if (cid, fid) in done_keys:
                continue
            try:
                out = run_single_fold_evaluation(
                    ctx=ctx,
                    candidate_id=cid,
                    model_family=fam,
                    feature_set=fs,
                    fold_id=fid,
                    params=params,
                    protocol_hash=protocol_hash,
                    model_cfg=m_cfg,
                    return_oof=False,
                )
                fold_rows.append(out["row"])
                done_keys.add((cid, fid))
                updated_any = True
            except Exception as exc:
                err_ts = datetime.now().isoformat(timespec="seconds")
                failures.append(
                    {
                        "Candidate_ID": cid,
                        "Fold_ID": fid,
                        "Error_Type": type(exc).__name__,
                        "Error_Message": str(exc)[:300],
                        "Timestamp": err_ts,
                    }
                )
                # Controlled single retry with gc & fallback if memory/transient issue
                retries.append(
                    {
                        "Candidate_ID": cid,
                        "Retry_Attempt": 1,
                        "Reason": f"Fold {fid}: {type(exc).__name__}",
                        "Action": "Retry single fold fit",
                        "Outcome": "PENDING",
                        "Timestamp": err_ts,
                    }
                )
                try:
                    out = run_single_fold_evaluation(
                        ctx=ctx,
                        candidate_id=cid,
                        model_family=fam,
                        feature_set=fs,
                        fold_id=fid,
                        params=params,
                        protocol_hash=protocol_hash,
                        model_cfg=m_cfg,
                        return_oof=False,
                    )
                    fold_rows.append(out["row"])
                    done_keys.add((cid, fid))
                    retries[-1]["Outcome"] = "RECOVERED_PASS"
                    updated_any = True
                except Exception as exc2:
                    retries[-1]["Outcome"] = f"FAILED: {type(exc2).__name__}"
                    raise

        if updated_any:
            _, cv_sum_df = _aggregate_tuning_outputs(
                cand_reg=cand_reg,
                fold_rows=fold_rows,
                failures=failures,
                retries=retries,
                resume_audits=resume_audits,
                protocol_hash=protocol_hash,
            )
            resume_audits = []  # Already appended once
            sub_done = [r for r in fold_rows if r["Candidate_ID"] == cid]
            if len(sub_done) == 5:
                ap_m = float(np.mean([r["Average_Precision"] for r in sub_done]))
                fit_s = float(sum(r["Fit_Time_Sec"] for r in sub_done))
                print(f"[TUNING] {cid} ({fam}/{fs}) | 5/5 Folds | CV_Mean_AP={ap_m:.6f} | Fit={fit_s:.2f}s")

    trial_df, cv_sum_df = _aggregate_tuning_outputs(
        cand_reg=cand_reg,
        fold_rows=fold_rows,
        failures=failures,
        retries=retries,
        resume_audits=resume_audits,
        protocol_hash=protocol_hash,
    )
    return cv_sum_df


def _complexity_rank(row: pd.Series) -> tuple[float, float, float]:
    fam = str(row["Model_Family"])
    p = json.loads(str(row["Hyperparameters_JSON"]))
    if fam == "logistic_regression":
        return (1.0 / float(p.get("C", 1.0)), 0.0, 0.0)
    if fam == "decision_tree":
        md = p.get("max_depth")
        return (float(999 if md is None else md), -float(p.get("min_samples_leaf", 1)), 0.0)
    if fam == "random_forest":
        md = p.get("max_depth")
        return (float(p.get("n_estimators", 200)), float(999 if md is None else md), 0.0)
    md = int(p.get("max_depth", -1))
    return (float(p.get("n_estimators", 300)), float(p.get("num_leaves", 31)), float(999 if md < 0 else md))


def select_best_cv_candidates() -> pd.DataFrame:
    """Rank ONLY 5-fold COMPLETED CV trials per Model x Feature Set using Section 17.1 exact tie-break."""
    cv_sum = pd.read_csv(resolve_project_path("artifacts/tuning/tuning_cv_summary.csv"))
    cv_sum = cv_sum[cv_sum["N_Folds_Completed"] == 5].copy()
    protocol_hash = compute_protocol_hash()

    best_rows = []
    for fam in CANDIDATE_FAMILIES:
        for fs in ["A", "B"]:
            sub = cv_sum[(cv_sum["Model_Family"] == fam) & (cv_sum["Feature_Set"] == fs)].copy()
            if sub.empty:
                raise RuntimeError(f"Missing 5-fold completed tuning trials for {fam} Feature Set {fs}!")

            def _sort_key(r: pd.Series) -> tuple:
                return (
                    -float(r["CV_Mean_AP"]),
                    -float(r["CV_Mean_Recall_Ref05"]),
                    -float(r["CV_Mean_F1_Ref05"]),
                    float(r["CV_Mean_Brier_Score"]),
                    float(r["CV_Std_AP"]),
                    _complexity_rank(r),
                    float(r["Mean_Fit_Time_Sec"]),
                    str(r["Candidate_ID"]),
                )

            ordered = sorted([row for _, row in sub.iterrows()], key=_sort_key)
            win = ordered[0]
            best_rows.append(
                {
                    "Model_Family": fam,
                    "Feature_Set": fs,
                    "Best_Candidate_ID": win["Candidate_ID"],
                    "Hyperparameters_JSON": win["Hyperparameters_JSON"],
                    "Weighting_Mode": win["Weighting_Mode"],
                    "CV_Mean_AP": float(win["CV_Mean_AP"]),
                    "CV_Std_AP": float(win["CV_Std_AP"]),
                    "CV_Mean_Delta_AP": float(win["CV_Mean_Delta_AP"]),
                    "Fold_1_AP": float(win["Fold_1_AP"]),
                    "Fold_2_AP": float(win["Fold_2_AP"]),
                    "Fold_3_AP": float(win["Fold_3_AP"]),
                    "Fold_4_AP": float(win["Fold_4_AP"]),
                    "Fold_5_AP": float(win["Fold_5_AP"]),
                    "Ranking_Position": 1,
                    "Total_Ranked_Candidates": len(ordered),
                    "Selection_Reason": "Highest unrounded 5-fold Expanding CV Mean AP + Section 17.1 deterministic tie-break",
                    "Dataset_Version": "Olist_v2_FE_v1",
                    "CV_Version": "EXPANDING_5FOLD_V1",
                    "Config_Hash": protocol_hash,
                    "Selection_Scope": "CV_CANDIDATE_BEST_PER_PAIR_ONLY_NOT_MAIN_MODEL",
                }
            )
    best_df = pd.DataFrame(best_rows)
    write_csv_atomic(resolve_project_path("artifacts/tuning/tuning_best_candidates.csv"), best_df)
    return best_df


def run_after_tuning_all(ctx: FoldContextManager) -> dict[str, Any]:
    """Fit all 8 best CV candidates on Effective Train (Option A), export OOF/Train/Val predictions & verify smoke tests."""
    m_cfg = load_yaml_config("configs/model_config.yaml")
    best_df = select_best_cv_candidates()
    protocol_hash = compute_protocol_hash()
    results: list[dict[str, Any]] = []

    for _, br in best_df.iterrows():
        fam = str(br["Model_Family"])
        fs = str(br["Feature_Set"])
        cid = str(br["Best_Candidate_ID"])
        params = json.loads(str(br["Hyperparameters_JSON"]))

        # Re-run exact 5 folds of the selected winner once to export full aligned OOF predictions
        f_rows = []
        oof_chunks = []
        for fid in range(1, 6):
            out = run_single_fold_evaluation(
                ctx=ctx,
                candidate_id=cid,
                model_family=fam,
                feature_set=fs,
                fold_id=fid,
                params=params,
                protocol_hash=protocol_hash,
                model_cfg=m_cfg,
                return_oof=True,
            )
            f_rows.append(out["row"])
            oof_chunks.append(out["oof_df"])

        cv_df = pd.DataFrame(f_rows)
        oof_df = pd.concat(oof_chunks, ignore_index=True)

        # Verify exact match with CV summary from tuning
        if abs(float(cv_df["Average_Precision"].mean()) - float(br["CV_Mean_AP"])) > 1e-10:
            raise RuntimeError(f"OOF CV verification mismatch for {cid}!")

        res = _fit_evaluate_and_save_outer_candidate(
            ctx=ctx,
            model_family=fam,
            feature_set=fs,
            training_stage="AFTER_TUNING",
            params=params,
            cv_folds_df=cv_df,
            oof_df=oof_df,
            model_cfg=m_cfg,
        )
        res["best_candidate_id"] = cid
        results.append(res)
        print(f"[AFTER_TUNING] {fam} | Set {fs} | {cid} | CV_AP={res['cv_summary']['cv_mean_ap']:.6f} | Val_AP={res['val_ref_summary']['average_precision']:.6f} | Opt_F1+={res['val_opt_summary']['f1_positive']:.6f}")

    # Run inference contract smoke test on all 8 after-tuning models
    smoke_df = run_inference_smoke_test([r["ser_info"] | {"feature_set": r["feature_set"]} for r in results])
    tun_dir = resolve_project_path("artifacts/tuning")
    serializable = [{k: v for k, v in r.items() if k != "long_dfs"} for r in results]
    write_json_atomic(tun_dir / "after_tuning_results.json", serializable)

    # Reconcile fit budget cleanly
    bench_cnt = len(pd.read_csv(resolve_project_path("artifacts/tables/training/resource_benchmark.csv"))) if resolve_project_path("artifacts/tables/training/resource_benchmark.csv").exists() else 0
    cv_done_cnt = len(pd.read_parquet(tun_dir / "tuning_fold_results.parquet")) if (tun_dir / "tuning_fold_results.parquet").exists() else 0
    recon_df = pd.DataFrame(
        [
            {"Fit_Category": "Benchmark_Fold3_Tiers", "Planned_Fits": bench_cnt, "Actual_Completed_Fits": bench_cnt, "Notes": "TASK 07.3 Fold 3 hardware benchmark (separate from 888 budget)"},
            {"Fit_Category": "Before_Tuning_CV_Folds", "Planned_Fits": 40, "Actual_Completed_Fits": 40, "Notes": "8 reference candidates x 5 CV folds (40 CV fits)"},
            {"Fit_Category": "Before_Tuning_Outer_Fits", "Planned_Fits": 8, "Actual_Completed_Fits": 8, "Notes": "8 reference candidates fitted on Effective Train (62,654)"},
            {"Fit_Category": "Tuning_5Fold_CV_Budget_DEC035", "Planned_Fits": 880, "Actual_Completed_Fits": cv_done_cnt, "Notes": "16+24+24+24 candidates x 2 Feature Sets x 5 CV folds"},
            {"Fit_Category": "After_Tuning_Best_Outer_Budget_DEC035", "Planned_Fits": 8, "Actual_Completed_Fits": len(results), "Notes": "8 best CV configs fitted on Effective Train (Option A)"},
            {"Fit_Category": "After_Tuning_Winner_OOF_Export_Verification", "Planned_Fits": 40, "Actual_Completed_Fits": 40, "Notes": "5 CV folds for 8 winners to export OOF prediction vectors & verify determinism"},
        ]
    )
    write_csv_atomic(tun_dir / "tuning_budget_reconciliation.csv", recon_df)

    return {"after_results": results, "smoke_df": smoke_df, "budget_reconciliation": recon_df}
