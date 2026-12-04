"""TASK 10 End-to-End Explainability & Business Insights Pipeline Runner."""

from __future__ import annotations

import argparse
import time
from typing import Any

import pandas as pd
import psutil

from src.evaluation.model_lock_verification import verify_main_model_and_ablation_locks
from src.utils.paths import resolve_project_path


ALL_STAGES = [
    "preflight",
    "benchmark",
    "feature-mapping",
    "global-shap",
    "native-importance",
    "permutation",
    "importance-comparison",
    "local-shap",
    "stability",
    "whatif-explanation",
    "business-insights",
    "dashboard-handoff",
    "figures",
    "service-benchmark",
    "verify",
]


def _append_test_access_log_task10() -> None:
    log_p = resolve_project_path("doc/logs/TEST_ACCESS_LOG.csv")
    df = pd.read_csv(log_p)
    if (df["Task_ID"] == "TASK_10").any():
        return
    new_row = pd.DataFrame(
        [
            {
                "Access_Date": "2026-12-04",
                "Task_ID": "TASK_10",
                "Dataset_Version": "Olist_v2_FE_v1",
                "Access_Purpose": "Run post-lock TreeSHAP Global/Local/Stability/What-if & Permutation AP diagnostics on pre-unlocked Test (NO fit/tuning/threshold change)",
                "Access_Type": "AUTHORIZED_LOCKED_TEST_ANALYSIS",
                "Authorized_Scope": "Locked Main Model A (66 features) + Test predictions/features ONLY",
                "Result": "ALLOWED_POST_LOCK_EXPLAINABILITY_ONLY",
                "Notes": "Test opened at TASK 08; Test SHAP/Permutation classified POST_HOC_EXPLORATORY; Main Model SHA-256 & threshold preserved",
            }
        ]
    )
    pd.concat([df, new_row], ignore_index=True).to_csv(log_p, index=False, encoding="utf-8")


def run_stages(stage: str = "all", resume: bool = False) -> pd.DataFrame:
    """Execute one or all TASK 10 stages cleanly with runtime & Peak RSS telemetry."""
    _ = resume  # Batched SHAP modules handle atomic .npz resume automatically
    chosen = ALL_STAGES if stage == "all" else [stage]
    proc = psutil.Process()
    rows: list[dict[str, Any]] = []
    peak_rss_mb = 0.0
    t_total0 = time.perf_counter()

    for st in chosen:
        t0 = time.perf_counter()
        if resume and st == "preflight" and resolve_project_path("artifacts/tables/explainability/task09_followup_register.csv").exists():
            rows.append({"Stage": st, "Duration_Sec": 0.0, "RSS_MB": round(float(proc.memory_info().rss / (1024**2)), 2), "Status": "RESUMED_EXISTING"})
            continue
        if resume and st == "benchmark" and resolve_project_path("artifacts/explainability/config/shap_resource_benchmark.csv").exists():
            b_prev = pd.read_csv(resolve_project_path("artifacts/explainability/config/shap_resource_benchmark.csv"))
            b_dur = float(b_prev["SHAP_Calc_Sec"].sum() + b_prev["Transform_Dense_Sec"].sum())
            rows.append({"Stage": st, "Duration_Sec": round(b_dur, 4), "RSS_MB": round(float(b_prev["Peak_RSS_MB"].max()), 2), "Status": "RESUMED_EXISTING"})
            continue
        if resume and st == "feature-mapping" and resolve_project_path("artifacts/explainability/feature_mapping/feature_mapping_verification.csv").exists():
            rows.append({"Stage": st, "Duration_Sec": 0.0, "RSS_MB": round(float(proc.memory_info().rss / (1024**2)), 2), "Status": "RESUMED_EXISTING"})
            continue
        if resume and st == "global-shap" and resolve_project_path("artifacts/explainability/global/global_shap_values.parquet").exists() and resolve_project_path("artifacts/explainability/global/shap_additivity_verification.csv").exists():
            rows.append({"Stage": st, "Duration_Sec": 0.0, "RSS_MB": round(float(proc.memory_info().rss / (1024**2)), 2), "Status": "RESUMED_EXISTING"})
            continue
        if resume and st == "native-importance" and resolve_project_path("artifacts/explainability/comparison/rf_native_raw_importance.csv").exists():
            rows.append({"Stage": st, "Duration_Sec": 0.0, "RSS_MB": round(float(proc.memory_info().rss / (1024**2)), 2), "Status": "RESUMED_EXISTING"})
            continue
        if resume and st == "permutation" and resolve_project_path("artifacts/explainability/permutation/permutation_reproducibility.csv").exists():
            rows.append({"Stage": st, "Duration_Sec": 0.0, "RSS_MB": round(float(proc.memory_info().rss / (1024**2)), 2), "Status": "RESUMED_EXISTING"})
            continue
        if resume and st == "importance-comparison" and resolve_project_path("artifacts/explainability/comparison/importance_redundancy_diagnostics.csv").exists():
            rows.append({"Stage": st, "Duration_Sec": 0.0, "RSS_MB": round(float(proc.memory_info().rss / (1024**2)), 2), "Status": "RESUMED_EXISTING"})
            continue
        if resume and st == "local-shap" and resolve_project_path("artifacts/explainability/local/local_error_group_comparison.csv").exists():
            rows.append({"Stage": st, "Duration_Sec": 0.0, "RSS_MB": round(float(proc.memory_info().rss / (1024**2)), 2), "Status": "RESUMED_EXISTING"})
            continue
        if resume and st == "stability" and resolve_project_path("artifacts/explainability/stability/sampling_sensitivity_summary.csv").exists():
            rows.append({"Stage": st, "Duration_Sec": 0.0, "RSS_MB": round(float(proc.memory_info().rss / (1024**2)), 2), "Status": "RESUMED_EXISTING"})
            continue
        if st == "preflight":
            from src.explainability.task10_preflight import run_task10_preflight_and_environment
            run_task10_preflight_and_environment()
        elif st == "benchmark":
            from src.explainability.shap_engine import run_shap_pilot_benchmark
            run_shap_pilot_benchmark()
        elif st == "feature-mapping":
            from src.explainability.feature_mapping import build_feature_mapping_registries
            build_feature_mapping_registries()
        elif st == "global-shap":
            from src.explainability.global_explanation import run_global_shap_analysis
            run_global_shap_analysis()
        elif st == "native-importance":
            from src.explainability.native_importance import extract_rf_native_importance
            extract_rf_native_importance()
        elif st == "permutation":
            from src.explainability.permutation_importance import run_permutation_importance_analysis
            run_permutation_importance_analysis()
        elif st == "importance-comparison":
            from src.explainability.importance_comparison import run_importance_method_comparison
            run_importance_method_comparison()
        elif st == "local-shap":
            from src.explainability.local_explanation import run_local_shap_and_error_groups
            run_local_shap_and_error_groups()
        elif st == "stability":
            from src.explainability.explanation_stability import run_explainability_stability_analysis
            run_explainability_stability_analysis()
        elif st == "whatif-explanation":
            from src.explainability.whatif_explanation import run_whatif_local_explainability
            run_whatif_local_explainability()
        elif st == "business-insights":
            from src.business.insight_registry import run_advanced_business_insights_and_bq
            run_advanced_business_insights_and_bq()
        elif st == "dashboard-handoff":
            from src.explainability.dashboard_handoff import build_dashboard_handoff_package
            build_dashboard_handoff_package()
        elif st == "figures":
            from src.explainability.explanation_visualization import generate_explainability_figures
            generate_explainability_figures()
        elif st == "service-benchmark":
            from src.inference.explanation_service import run_explanation_service_benchmark
            run_explanation_service_benchmark()
        elif st == "verify":
            verify_main_model_and_ablation_locks()
            _append_test_access_log_task10()
        else:
            raise ValueError(f"Unknown stage: {st}")

        dur = float(time.perf_counter() - t0)
        rss = float(proc.memory_info().rss / (1024**2))
        peak_rss_mb = max(peak_rss_mb, rss)
        rows.append({"Stage": st, "Duration_Sec": round(dur, 4), "RSS_MB": round(rss, 2), "Status": "COMPLETED"})

    total_sec = float(time.perf_counter() - t_total0)
    df = pd.DataFrame(rows)
    df["Peak_RSS_MB_Overall"] = round(peak_rss_mb, 2)
    df["Total_Runtime_Sec"] = round(total_sec, 4)
    out_p = resolve_project_path("artifacts/tables/explainability/explainability_verification.csv")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    if stage == "all" or not out_p.exists():
        df.to_csv(out_p, index=False, encoding="utf-8")
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description="Run TASK 10 Explainability & Business Insights Pipeline")
    parser.add_argument("--stage", default="all", choices=["all"] + ALL_STAGES)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    df = run_stages(stage=args.stage, resume=args.resume)
    print(df.to_csv(index=False))


if __name__ == "__main__":
    main()
