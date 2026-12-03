"""TASK 09 Master CLI & Reproducibility / Resource Orchestrator."""

from __future__ import annotations

import argparse
import time
from typing import Any

import pandas as pd

from src.analysis.advanced_visualization import generate_advanced_analysis_figures
from src.analysis.business_cost import run_business_cost_analysis
from src.analysis.business_insight_preparation import run_business_insight_and_readiness
from src.analysis.capacity_analysis import run_capacity_analysis
from src.analysis.cold_start_analysis import run_cold_start_and_thin_history_analysis
from src.analysis.drift_analysis import run_drift_analysis
from src.analysis.error_analysis import run_error_analysis
from src.analysis.historical_sensitivity import run_rolling_vs_frozen_history_sensitivity
from src.analysis.segment_analysis import run_segment_error_analysis
from src.analysis.snapshot_sensitivity import run_snapshot_assumption_sensitivity
from src.analysis.statistical_comparison import run_statistical_error_comparisons
from src.analysis.temporal_analysis import run_temporal_analysis
from src.analysis.threshold_sensitivity import run_threshold_sensitivity
from src.analysis.whatif_analysis import run_whatif_analysis
from src.evaluation.model_lock_verification import verify_main_model_and_ablation_locks
from src.evaluation.task09_preflight import run_task09_preflight
from src.experiments.bootstrap_validation import run_bootstrap_validation_and_repro
from src.experiments.controlled_ablation_analysis import run_controlled_ablation_analysis
from src.experiments.paired_bootstrap import run_paired_bootstrap
from src.training.dataset_loader import log_test_access
from src.utils.paths import resolve_project_path
from src.utils.resource_monitor import ResourceMonitor


def run_stages(stage: str, resume: bool = True) -> pd.DataFrame:
    """Execute requested TASK 09 analytical stage(s) cleanly with timing & RSS profiling."""
    mon = ResourceMonitor(track_tracemalloc=True)
    mon.start()
    stage_rows: list[dict[str, Any]] = []

    def _run(step_name: str, fn) -> Any:
        t0 = time.perf_counter()
        res = fn()
        dur = float(time.perf_counter() - t0)
        mon.record_stage(step_name, dur)
        rss = mon._current_rss_mb()
        stage_rows.append({"Stage": step_name, "Duration_Sec": round(dur, 4), "RSS_MB": round(rss, 2), "Status": "COMPLETED"})
        return res

    if stage in ("preflight", "all"):
        _run("preflight_w50_w57", lambda: run_task09_preflight(execute_pytest=(stage == "preflight")))

    if stage in ("error-analysis", "all"):
        _run("error_analysis", run_error_analysis)
        _run("segment_analysis", run_segment_error_analysis)
        _run("statistical_comparison", run_statistical_error_comparisons)

    if stage in ("threshold-sensitivity", "all"):
        _run("threshold_sensitivity", run_threshold_sensitivity)
        _run("capacity_analysis", run_capacity_analysis)

    if stage in ("cost-analysis", "all"):
        _run("business_cost_analysis", run_business_cost_analysis)

    if stage in ("drift", "all"):
        _run("temporal_analysis", run_temporal_analysis)
        _run("drift_analysis", run_drift_analysis)

    if stage in ("ablation", "all"):
        _run("controlled_ablation", run_controlled_ablation_analysis)

    if stage in ("bootstrap", "all"):
        _run("paired_bootstrap_2000", lambda: run_paired_bootstrap(resume=resume))

    if stage in ("cold-start", "all"):
        _run("cold_start_thin_history", run_cold_start_and_thin_history_analysis)

    if stage in ("snapshot", "all"):
        _run("snapshot_sensitivity", run_snapshot_assumption_sensitivity)

    if stage in ("historical-sensitivity", "all"):
        _run("rolling_vs_frozen_history", run_rolling_vs_frozen_history_sensitivity)

    if stage in ("whatif", "all"):
        _run("whatif_analysis", run_whatif_analysis)

    if stage in ("figures", "all"):
        _run("insights_bq_readiness", run_business_insight_and_readiness)
        _run("advanced_visualization", generate_advanced_analysis_figures)

    if stage in ("verify", "all"):
        _run("bootstrap_validation_repro", run_bootstrap_validation_and_repro)
        _run("final_lock_reverification", verify_main_model_and_ablation_locks)
        log_test_access(
            task_id="TASK_09",
            purpose="Analyze frozen Test predictions, error population, sensitivity (snapshot/frozen history) & 2,000-rep Bootstrap using pre-unlocked Test artifacts",
            access_type="AUTHORIZED_LOCKED_TEST_ANALYSIS",
            authorized_scope="Frozen Test predictions (14,171) + Test features/metadata ONLY (NO fit/tuning/threshold change)",
            result="ALLOWED_POST_LOCK_ANALYSIS_ONLY",
            notes="Verified Main Model SHA-256 & Threshold unchanged; EXP-PROP-02 pre-registered conclusions preserved",
        )

    rep = mon.finish()
    perf_df = pd.DataFrame(stage_rows)
    if not perf_df.empty:
        perf_df["Peak_RSS_MB_Overall"] = rep["peak_rss_mb"]
        perf_df["Total_Runtime_Sec"] = rep["total_runtime_sec"]
        adv_dir = resolve_project_path("artifacts/tables/advanced_analysis")
        adv_dir.mkdir(parents=True, exist_ok=True)
        perf_df.to_csv(adv_dir / "advanced_analysis_verification.csv", index=False, encoding="utf-8")
    return perf_df


def main() -> None:
    parser = argparse.ArgumentParser(description="TASK 09 Advanced Error, Sensitivity & Paired Bootstrap Orchestrator")
    parser.add_argument(
        "--stage",
        choices=[
            "preflight", "error-analysis", "threshold-sensitivity", "cost-analysis",
            "drift", "ablation", "bootstrap", "cold-start", "snapshot",
            "historical-sensitivity", "whatif", "figures", "verify", "all",
        ],
        required=True,
    )
    parser.add_argument("--resume", action="store_true", help="Resume existing bootstrap replicates safely")
    args = parser.parse_args()
    run_stages(args.stage, resume=args.resume)


if __name__ == "__main__":
    main()
