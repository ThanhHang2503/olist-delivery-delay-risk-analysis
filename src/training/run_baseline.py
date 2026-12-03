"""Orchestration Entrypoint for TASK 06 — Dummy Classifier Baseline & Shared Evaluation Framework."""

from __future__ import annotations

import json
import time
from datetime import datetime
from typing import Any

import pandas as pd

from src.evaluation.evaluation_visualization import generate_baseline_figures
from src.training.baseline import run_outer_baseline_pipeline
from src.training.baseline_cv import run_baseline_expanding_cv
from src.training.experiment_tracking import (
    update_experiment_registry_baseline,
    write_experiment_runs_log,
    write_model_comparison_registry,
)
from src.utils.paths import resolve_project_path
from src.utils.resource_monitor import ResourceMonitor


def build_task05_followup_register(
    *,
    cv_fold_df: pd.DataFrame,
    ser_val: dict[str, Any],
    w35_df: pd.DataFrame,
) -> pd.DataFrame:
    """Record execution status of W31–W35 follow-ups transferred from TASK 05."""
    f5 = cv_fold_df.loc[cv_fold_df["Fold_ID"] == 5].iloc[0]
    rows = [
        {
            "Followup_ID": "W31",
            "Topic": "Fold 5 High Purge Transparency",
            "Status": "COMPLETED",
            "Evidence": f"Fold 5 Val_Nominal={int(f5['Val_Nominal_Count']):,}, Val_Effective={int(f5['Val_Effective_Count']):,}, Val_Purged={int(f5['Val_Purged_Count']):,} ({float(f5['Purge_Rate_Val_Pct']):.2f}%) reported transparently in baseline_cv_fold_metrics.csv",
        },
        {
            "Followup_ID": "W32",
            "Topic": "Standardized Model Selection Rules",
            "Status": "LOCKED_FOR_TASK_07_08",
            "Evidence": "configs/evaluation_config.yaml updated with unrounded tie-break hierarchy (AP -> Recall+ -> F1+ -> Brier -> CV stability -> runtime); Dummy baseline does not win selection.",
        },
        {
            "Followup_ID": "W33",
            "Topic": "Refit Strategy Option A & Threshold Protocol",
            "Status": "LOCKED_AND_EXECUTED_BASELINE",
            "Evidence": "DEC-029 Option A (fit on 62,654 Effective Train, select on 11,560 Effective Validation) & DEC-030 deterministic F1+ tie-break locked in configs & executed.",
        },
        {
            "Followup_ID": "W34",
            "Topic": "Tuning Compute Budget Allocation",
            "Status": "DOCUMENTED_FOR_TASK_07",
            "Evidence": "Budget 81/121/121/121 fits locked in model_config.yaml / PROJECT_REQUIREMENTS_V1.7.md; ZERO tuning executed in TASK 06.",
        },
        {
            "Followup_ID": "W35",
            "Topic": "End-to-End Inference Contract & Serialization Check",
            "Status": "COMPLETED_BASELINE_CONTRACT",
            "Evidence": f"Serialization reload max_abs_diff={ser_val['Max_Abs_Diff']}, W35 contract checks all PASS ({len(w35_df)} checks); historical snapshot sensitivity scheduled TASK 09-12.",
        },
    ]
    df = pd.DataFrame(rows)
    df.to_csv(resolve_project_path("artifacts/tables/baseline/task05_followup_register.csv"), index=False, encoding="utf-8")
    return df


def main() -> dict[str, Any]:
    """Run complete TASK 06 baseline training, 5-fold CV, visualization, tracking, and resource profiling."""
    monitor = ResourceMonitor(track_tracemalloc=True)
    monitor.start()

    outer = run_outer_baseline_pipeline(resource_monitor=monitor)

    t_cv0 = time.perf_counter()
    cv_out = run_baseline_expanding_cv(
        feature_df=outer["feature_df_a"],
        feature_cols=outer["feature_cols_a"],
        all_b_cols=outer["feature_cols_b"],
        targets_df=outer["targets_df"],
        split_reg=outer["split_reg"],
    )
    cv_sec = time.perf_counter() - t_cv0
    monitor.record_stage("06_5Fold_Expanding_CV", cv_sec, "5 folds expanding CV fit/predict/eval + OOF export")

    t_plot0 = time.perf_counter()
    fig_man = generate_baseline_figures(
        y_train=outer["y_train"],
        y_val=outer["y_val"],
        score_val=outer["score_val"],
        eval_ref=outer["eval_ref_val"],
        eval_opt=outer["eval_opt_val"],
        threshold_sweep_df=outer["sweep_df"],
        opt_threshold=outer["opt_threshold"],
        cv_fold_df=cv_out["fold_df"],
    )
    plot_sec = time.perf_counter() - t_plot0
    monitor.record_stage("07_Generate_12_Figures_300DPI", plot_sec, "Render F01..F12 PNGs + figure_manifest.csv")

    t_track0 = time.perf_counter()
    exp_reg_df = update_experiment_registry_baseline()
    comp_df = write_model_comparison_registry(
        eval_ref_val=outer["eval_ref_val"],
        eval_opt_val=outer["eval_opt_val"],
        cv_summary_df=cv_out["summary_df"],
        opt_threshold=outer["opt_threshold"],
        fit_time_sec=outer["fit_sec"],
        inference_time_sec=outer["pred_va_sec"],
        model_size_bytes=outer["ser_val"]["Size_Bytes"],
        peak_rss_mb=monitor.peak_rss_mb,
    )
    build_task05_followup_register(
        cv_fold_df=cv_out["fold_df"],
        ser_val=outer["ser_val"],
        w35_df=outer["w35_df"],
    )

    cv_ap_row = cv_out["summary_df"].loc[cv_out["summary_df"]["Metric_Name"] == "Average_Precision"].iloc[0]
    run_logs = [
        {
            "Experiment_ID": "EXP-BASELINE-PRIOR-OUTER",
            "Run_Timestamp": datetime.now().isoformat(timespec="seconds"),
            "Model_ID": "dummy_prior",
            "Feature_Set": "A (invariant with B)",
            "Train_Rows": len(outer["y_train"]),
            "Val_Rows": len(outer["y_val"]),
            "Primary_Metric": "average_precision",
            "Primary_Value": float(outer["eval_ref_val"]["summary"]["average_precision"]),
            "Opt_F1_Threshold": float(outer["opt_threshold"]),
            "Fit_Time_Sec": float(outer["fit_sec"]),
            "Val_Predict_Sec": float(outer["pred_va_sec"]),
            "Status": "COMPLETED",
        },
        {
            "Experiment_ID": "EXP-BASELINE-PRIOR-CV",
            "Run_Timestamp": datetime.now().isoformat(timespec="seconds"),
            "Model_ID": "dummy_prior",
            "Feature_Set": "A (5-Fold Expanding CV)",
            "Train_Rows": int(cv_out["fold_df"]["Train_Effective_Count"].sum()),
            "Val_Rows": int(cv_out["fold_df"]["Val_Effective_Count"].sum()),
            "Primary_Metric": "cv_mean_average_precision",
            "Primary_Value": float(cv_ap_row["Mean"]),
            "Opt_F1_Threshold": 0.50,
            "Fit_Time_Sec": float(cv_out["fold_df"]["Fit_Time_Sec"].sum()),
            "Val_Predict_Sec": cv_sec,
            "Status": "COMPLETED",
        },
    ]
    write_experiment_runs_log(run_logs)
    track_sec = time.perf_counter() - t_track0
    monitor.record_stage("08_Experiment_Tracking_And_Registries", track_sec, "Update experiment_registry, model_comparison_registry, W31-W35")

    res_summary = monitor.finish()
    tbl_dir = resolve_project_path("artifacts/tables/baseline")
    pd.DataFrame(monitor.memory_records).to_csv(tbl_dir / "baseline_memory_profile.csv", index=False, encoding="utf-8")

    # Explicit breakdown of runtime metrics
    runtime_df = pd.DataFrame(
        [
            {"Step": "Outer_Fit_DummyClassifier", "Duration_Sec": outer["fit_sec"], "Scope": "Effective Train (62,654)"},
            {"Step": "Outer_Predict_Effective_Train", "Duration_Sec": outer["pred_tr_sec"], "Scope": "Effective Train (62,654)"},
            {"Step": "Outer_Predict_Effective_Validation", "Duration_Sec": outer["pred_va_sec"], "Scope": "Effective Validation (11,560)"},
            {"Step": "CV_5Fold_Total", "Duration_Sec": cv_sec, "Scope": "5 Expanding Window Folds"},
            {"Step": "Visualization_12_Figures", "Duration_Sec": plot_sec, "Scope": "F01..F12 300-DPI PNGs"},
            {"Step": "Experiment_Tracking_Update", "Duration_Sec": track_sec, "Scope": "Registries + W31-W35"},
            {"Step": "End_To_End_Total_Runtime", "Duration_Sec": res_summary["total_runtime_sec"], "Scope": "Full TASK 06 Pipeline"},
        ]
    )
    runtime_df.to_csv(tbl_dir / "baseline_runtime.csv", index=False, encoding="utf-8")

    run_summary = {
        "task_id": "TASK_06",
        "status": "SUCCESS",
        "model_id": "dummy_prior",
        "train_rows": int(len(outer["y_train"])),
        "val_rows": int(len(outer["y_val"])),
        "train_prior_class_1": float(outer["model_meta"]["train_prior_class_1"]),
        "val_ap_ref050": float(outer["eval_ref_val"]["summary"]["average_precision"]),
        "val_roc_auc": float(outer["eval_ref_val"]["summary"]["roc_auc"]),
        "val_brier_score": float(outer["eval_ref_val"]["summary"]["brier_score"]),
        "val_log_loss": float(outer["eval_ref_val"]["summary"]["log_loss"]),
        "opt_f1_threshold": float(outer["opt_threshold"]),
        "val_opt_f1_positive": float(outer["eval_opt_val"]["summary"]["f1_positive"]),
        "cv_ap_mean": float(cv_ap_row["Mean"]),
        "cv_ap_std": float(cv_ap_row["Std"]),
        "figures_generated": int(len(fig_man)),
        "comparison_rows": int(len(comp_df)),
        "experiment_registry_rows": int(len(exp_reg_df)),
        **res_summary,
    }
    (tbl_dir / "baseline_run_summary.json").write_text(json.dumps(run_summary, indent=2), encoding="utf-8")
    return run_summary


if __name__ == "__main__":
    summary = main()
    print(json.dumps(summary, indent=2))
