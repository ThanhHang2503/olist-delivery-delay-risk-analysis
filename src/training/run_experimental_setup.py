"""End-to-End Orchestrator for TASK 05 — Experimental Setup, Temporal Split, Preprocessing & Protocol Lock."""

from __future__ import annotations

import json
import logging
import os
import platform
import time
import tracemalloc
from datetime import datetime
from typing import Any

import pandas as pd
import psutil

from src.business_analysis.task04_corrections import (
    run_w22_seller_population_correction,
    run_w25_snapshot_assumption_audit,
    run_w30_acceptance_and_git_audit,
    write_task04_correction_register,
)
from src.evaluation.evaluation_contract import validate_evaluation_and_test_lock_contracts
from src.evaluation.metric_definitions import write_metric_registry_and_validate_fixtures
from src.feature_engineering.expanded_pit_validation import run_expanded_pit_validation
from src.feature_engineering.historical_events import build_historical_event_store
from src.inference.input_validation import export_inference_contracts_v2
from src.inference.parity_validation import run_training_serving_parity_validation
from src.preprocessing.feature_schema import build_model_feature_type_registry
from src.preprocessing.preprocessing_validation import run_preprocessing_verification
from src.training.dataset_loader import (
    log_test_access,
    revalidate_model_ready_inputs,
    write_test_access_policy,
)
from src.training.experiment_protocol import (
    generate_experimental_setup_figures,
    lock_experimental_contracts_and_protocol,
)
from src.training.label_purging import apply_outer_label_purging
from src.training.model_registry import build_model_and_experiment_registries
from src.training.temporal_cv import build_temporal_cv_folds
from src.training.temporal_split import compute_nominal_temporal_split
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
LOGGER = logging.getLogger("run_experimental_setup")


def _sample_rss_mb(proc: psutil.Process, peak_rss: list[float]) -> float:
    rss_mb = proc.memory_info().rss / (1024 * 1024)
    if rss_mb > peak_rss[0]:
        peak_rss[0] = rss_mb
    return round(rss_mb, 2)


def run_experimental_setup_pipeline() -> dict[str, Any]:
    """Execute complete TASK 05 setup strictly without classifier fitting, tuning, or Test selection."""
    proc = psutil.Process(os.getpid())
    peak_rss = [proc.memory_info().rss / (1024 * 1024)]
    tracemalloc.start()
    t_total0 = time.perf_counter()

    tbl_dir = resolve_project_path("artifacts/tables/experimental_setup")
    tbl_dir.mkdir(parents=True, exist_ok=True)
    split_cfg = load_yaml_config("configs/temporal_split_config.yaml")

    runtime_rows: list[dict[str, Any]] = []
    mem_rows: list[dict[str, Any]] = []

    def _rec(step_name: str, t_start: float) -> None:
        sec = round(time.perf_counter() - t_start, 4)
        rss_now = _sample_rss_mb(proc, peak_rss)
        cur_tr, peak_tr = tracemalloc.get_traced_memory()
        runtime_rows.append({"Step": step_name, "Runtime_Seconds": sec})
        mem_rows.append(
            {
                "Step": step_name,
                "Process_RSS_MB": rss_now,
                "Running_Peak_RSS_MB": round(peak_rss[0], 2),
                "Tracemalloc_Current_MB": round(cur_tr / (1024 * 1024), 2),
                "Tracemalloc_Peak_MB": round(peak_tr / (1024 * 1024), 2),
                "Measurement_Scope": "Single-process Python RSS via psutil (distinct from tracemalloc heap)",
            }
        )

    # 1. Load & Revalidate Model-Ready Inputs + Lock Test Policy
    LOGGER.info("Step 1: Revalidating raw/interim/processed SHA-256 and writing Test Lock policy...")
    t0 = time.perf_counter()
    write_test_access_policy()
    reval = revalidate_model_ready_inputs()
    clean_orders = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))
    seller_bridge = pd.read_parquet(resolve_project_path("data/interim/order_seller_bridge.parquet"))
    feat_b = pd.read_parquet(resolve_project_path("data/processed/feature_set_b.parquet"))
    targets_df = pd.read_parquet(resolve_project_path("data/processed/model_targets.parquet"))
    seller_hist = pd.read_parquet(resolve_project_path("data/processed/seller_historical_features.parquet"))
    route_hist = pd.read_parquet(resolve_project_path("data/processed/route_historical_features.parquet"))
    _rec("01_Revalidate_Inputs_And_Test_Policy", t0)

    # 2. W22, W25, W30 Corrections
    LOGGER.info("Step 2: Executing W22 (Seller Taxonomy), W25 (Snapshot Audit), W30 (Manifests & Git Read-Only)...")
    t0 = time.perf_counter()
    w22_res = run_w22_seller_population_correction(clean_orders)
    w25_df = run_w25_snapshot_assumption_audit()
    w30_res = run_w30_acceptance_and_git_audit()
    _rec("02_W22_W25_W30_Corrections", t0)

    # 3. W26 Expanded 27-Feature Point-in-Time Validation
    LOGGER.info("Step 3: Running W26 Expanded 27-Feature Point-in-Time Truncation, Perturbation & Boundary Tests...")
    t0 = time.perf_counter()
    elig_meta = targets_df[["order_id", "prediction_timestamp", "order_purchase_timestamp", "label_available_at"]].merge(
        clean_orders[["order_id", "primary_seller_id", "primary_seller_state", "customer_state_clean", "order_approved_at"]],
        on="order_id",
        validate="one_to_one",
    )
    pit_res = run_expanded_pit_validation(clean_orders, seller_bridge, elig_meta, seller_hist, route_hist)
    pit_pass = bool(
        (pit_res["expanded_truncation"]["Status"] == "PASS").all()
        and (pit_res["expanded_perturbation"]["Status"] == "PASS").all()
        and (pit_res["pit_edge_cases"]["Status"] == "PASS").all()
    )
    _rec("03_Expanded_27Feature_PIT_Validation", t0)

    # 4. Temporal Split T1 (DEC-022 / W24) & Label Availability Purging (DEC-023 / W23)
    LOGGER.info("Step 4: Computing Temporal Split T1 (70/15/15 with tie-group preservation) & Outer Label Purging...")
    t0 = time.perf_counter()
    ts_cfg = split_cfg["temporal_split"]
    split_res = compute_nominal_temporal_split(
        targets_df,
        sort_col=ts_cfg["sort_column"],
        train_ratio=float(ts_cfg["target_ratios"]["train"]),
        val_ratio=float(ts_cfg["target_ratios"]["validation"]),
    )
    purge_res = apply_outer_label_purging(split_res, clean_orders)
    log_test_access(
        task_id="TASK_05",
        purpose="Determine deterministic Test order_id membership & T1 lower boundary ONLY (no target/feature analysis)",
        access_type="METADATA_BOUNDARY_ONLY",
        authorized_scope="order_id membership, prediction_timestamp lower bound, SHA-256 hash",
        result="ALLOWED_TEST_LOCKED",
        notes=f"Nominal Test count={int((purge_res['split_registry']['nominal_split'] == 'Test').sum())}; metrics/tuning/threshold untouched",
    )
    _rec("04_Temporal_Split_And_Label_Purging", t0)

    # 5. Expanding Window 5-Fold CV inside Nominal Train
    LOGGER.info("Step 5: Building 5-Fold Expanding Window Time-Aware CV with Fold-Level Purging...")
    t0 = time.perf_counter()
    cv_cfg = split_cfg["cross_validation"]
    cv_res = build_temporal_cv_folds(
        split_res["assigned_df"],
        c_val=split_res["c_val"],
        n_splits=int(cv_cfg["n_splits"]),
        init_train_frac=float(cv_cfg["init_train_fraction_of_nominal_train"]),
        val_block_frac=float(cv_cfg["val_block_fraction_of_nominal_train"]),
    )
    _rec("05_Expanding_Window_CV", t0)

    # 6. Feature Schema & W27 Training-Serving Parity
    LOGGER.info("Step 6: Building Feature Type Registry, Inference Contract v2 & Testing Training-Serving Parity (W27)...")
    t0 = time.perf_counter()
    build_model_feature_type_registry(feat_b)
    export_inference_contracts_v2()
    event_store = build_historical_event_store(clean_orders, seller_bridge)
    cv_assign_df = pd.read_parquet(resolve_project_path("data/processed/splits/cv_fold_assignments.parquet"))
    parity_res = run_training_serving_parity_validation(clean_orders, feat_b, purge_res["split_registry"], event_store)
    parity_pass = bool((parity_res["parity_results"]["Parity_Status"] == "PARITY_PASS").all())
    _rec("06_Training_Serving_Parity_W27", t0)

    # 7. Preprocessing Pipelines Fit-Scope Validation & Unfitted Artifacts
    LOGGER.info("Step 7: Verifying Effective Train-only & Fold Train-only Preprocessing Pipelines (ZERO classifier fit)...")
    t0 = time.perf_counter()
    prep_res = run_preprocessing_verification(feat_b, purge_res["split_registry"], cv_assign_df)
    _rec("07_Preprocessing_Fit_And_Validation", t0)

    # 8. Metric Registry, Test Lock, Model/Experiment Registries & Contracts
    LOGGER.info("Step 8: Validating Metric Definitions, Unfitted Model Factories & Locking EXP-PROP-02 Protocol...")
    t0 = time.perf_counter()
    write_metric_registry_and_validate_fixtures()
    validate_evaluation_and_test_lock_contracts()
    all_b_cols = [c for c in feat_b.columns if c != "order_id"]
    model_reg = build_model_and_experiment_registries(all_b_cols, n_splits_val := int(cv_cfg["n_splits"]))
    lock_res = lock_experimental_contracts_and_protocol(split_res, purge_res, cv_res, prep_res)
    write_task04_correction_register(w22_res, w25_df, w30_res, pit_pass=pit_pass, parity_pass=parity_pass)
    _rec("08_Model_Metric_Protocol_Lock", t0)

    # 9. 14 Figures (300 DPI Vietnamese)
    LOGGER.info("Step 9: Generating 14 TASK 05 Experimental Setup Figures (300 DPI)...")
    t0 = time.perf_counter()
    figs = generate_experimental_setup_figures(split_res, purge_res, cv_res, prep_res)
    _rec("09_Generate_14_Figures", t0)

    total_sec = round(time.perf_counter() - t_total0, 4)
    _, tm_peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    final_peak_rss = round(max(peak_rss[0], proc.memory_info().rss / (1024 * 1024)), 2)

    runtime_rows.append({"Step": "TOTAL_EXPERIMENTAL_SETUP", "Runtime_Seconds": total_sec})
    pd.DataFrame(runtime_rows).to_csv(tbl_dir / "pipeline_runtime.csv", index=False, encoding="utf-8")
    pd.DataFrame(mem_rows).to_csv(tbl_dir / "memory_usage_profile.csv", index=False, encoding="utf-8")

    summary = {
        "timestamp": datetime.now().isoformat(),
        "total_runtime_sec": total_sec,
        "peak_rss_mb": final_peak_rss,
        "tracemalloc_peak_mb": round(tm_peak_bytes / (1024 * 1024), 2),
        "environment": {
            "python": platform.python_version(),
            "os": platform.platform(),
            "cpu_physical": psutil.cpu_count(logical=False),
            "cpu_logical": psutil.cpu_count(logical=True),
            "ram_gb": round(psutil.virtual_memory().total / (1024 ** 3), 2),
        },
        "revalidation": reval,
        "pit_27_pass": pit_pass,
        "parity_pass": parity_pass,
        "split_hashes": purge_res["split_hashes"],
        "cv_hashes": cv_res["cv_hashes"],
        "transformed_cols_a": prep_res["transformed_cols_a"],
        "transformed_cols_b": prep_res["transformed_cols_b"],
        "figures_count": len(figs),
    }
    (tbl_dir / "experimental_setup_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    LOGGER.info(
        "Completed TASK 05 Experimental Setup in %.2fs | Peak RSS=%.1f MB | tracemalloc=%.1f MB | SetA_OHE=%d | SetB_OHE=%d",
        total_sec, final_peak_rss, summary["tracemalloc_peak_mb"], prep_res["transformed_cols_a"], prep_res["transformed_cols_b"],
    )
    return summary


if __name__ == "__main__":
    run_experimental_setup_pipeline()
