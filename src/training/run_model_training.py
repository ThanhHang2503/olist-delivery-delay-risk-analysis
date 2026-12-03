"""CLI Orchestrator for TASK 07 — Preflight, Benchmark, Before-Tuning, 5-Fold Tuning, After-Tuning & Evaluation."""

from __future__ import annotations

import os
# Limit BLAS/OpenMP threads per worker BEFORE importing numpy/sklearn/lightgbm
for _env_k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_k, "4")

import argparse
import json
from typing import Any

from src.evaluation.model_comparison import generate_training_comparisons_and_figures
from src.training.candidate_generation import generate_locked_search_candidates
from src.training.fold_runner import FoldContextManager
from src.training.model_training import (
    CANDIDATE_FAMILIES,
    run_after_tuning_all,
    run_before_tuning_all,
    run_temporal_tuning,
    select_best_cv_candidates,
)
from src.training.resource_benchmark import run_resource_benchmark
from src.training.training_preflight import run_preflight_and_input_revalidation
from src.utils.paths import resolve_project_path
from src.utils.resource_monitor import ResourceMonitor


def main(
    *,
    stage: str = "all",
    families: list[str] | None = None,
    resume: bool = True,
    skip_preflight: bool = False,
) -> dict[str, Any]:
    """Execute requested TASK 07 stage cleanly with CPU/RAM resource monitoring."""
    mon = ResourceMonitor(track_tracemalloc=False)
    mon.start()
    out: dict[str, Any] = {"stage": stage}

    if stage in ("preflight", "all") and not skip_preflight:
        pre = run_preflight_and_input_revalidation()
        cand_lock = generate_locked_search_candidates()
        out["preflight_passed"] = pre["gate_passed"]
        out["locked_candidates"] = cand_lock["lock_payload"]["total_candidates"]
        mon.record_stage("01_Preflight_And_Candidate_Lock", 0.0, "W36-W42 + 176 locked candidates")

    if stage in ("benchmark",):
        b_res = run_resource_benchmark()
        out["benchmark_est_sec"] = b_res["total_estimated_cv_sec"]
        return out

    ctx: FoldContextManager | None = None
    if stage in ("before-tuning", "tuning", "after-tuning", "all"):
        ctx = FoldContextManager()

    if stage in ("before-tuning", "all"):
        assert ctx is not None
        bt = run_before_tuning_all(ctx)
        out["before_tuning_count"] = len(bt)

    if stage in ("tuning", "all"):
        assert ctx is not None
        if not resolve_project_path("artifacts/tuning/search_candidate_registry.csv").exists():
            generate_locked_search_candidates()
        cv_sum = run_temporal_tuning(ctx, families=families, resume=resume)
        out["tuning_completed_trials"] = len(cv_sum)

    if stage in ("after-tuning", "all"):
        assert ctx is not None
        select_best_cv_candidates()
        at = run_after_tuning_all(ctx)
        out["after_tuning_count"] = len(at["after_results"])
        out["smoke_tests"] = len(at["smoke_df"])

    if stage in ("evaluation", "all"):
        comp = generate_training_comparisons_and_figures()
        out["comparison_rows"] = len(comp["all_candidate_metrics"])
        out["figures_generated"] = len(comp["figure_manifest"])

    res_meta = mon.finish()
    out["resource_summary"] = res_meta
    tbl_dir = resolve_project_path("artifacts/tables/training")
    tbl_dir.mkdir(parents=True, exist_ok=True)
    if stage in ("evaluation", "all"):
        resolve_project_path("artifacts/tables/training/task07_run_summary.json").write_text(
            json.dumps(out, indent=2, default=str), encoding="utf-8"
        )
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="TASK 07 Model Training & Hyperparameter Tuning Runner")
    parser.add_argument(
        "--stage",
        default="all",
        choices=["preflight", "benchmark", "before-tuning", "tuning", "after-tuning", "evaluation", "all"],
    )
    parser.add_argument("--family", nargs="*", default=None, choices=CANDIDATE_FAMILIES)
    parser.add_argument("--no-resume", action="store_true")
    parser.add_argument("--skip-preflight", action="store_true")
    args = parser.parse_args()

    res = main(
        stage=args.stage,
        families=args.family,
        resume=not args.no_resume,
        skip_preflight=args.skip_preflight,
    )
    print(json.dumps(res, indent=2, default=str))
