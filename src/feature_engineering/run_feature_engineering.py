"""End-to-end deterministic runner for TASK 04 Feature Engineering & Point-in-Time Validation."""

from __future__ import annotations

import json
import logging
import time
import tracemalloc
from datetime import datetime
from typing import Any

import pandas as pd

from src.business_analysis.population import verify_task03_inputs
from src.feature_engineering.base_features import compute_base_features
from src.feature_engineering.feature_availability import run_feature_availability_audit
from src.feature_engineering.feature_contract import generate_contracts_lineage_and_figures
from src.feature_engineering.feature_validation import validate_features_and_coverage
from src.feature_engineering.historical_events import build_historical_event_store
from src.feature_engineering.leakage_audit import run_leakage_and_pit_audits
from src.feature_engineering.point_in_time import compute_point_in_time_historical_features
from src.feature_engineering.population_selection import build_cutoff_target_and_population
from src.utils.paths import resolve_project_path

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
LOGGER = logging.getLogger("run_feature_engineering")


def run_task04_pipeline() -> dict[str, Any]:
    """Execute the full TASK 04 Feature Engineering & Point-in-Time Leakage Verification pipeline."""
    t0 = time.perf_counter()
    tracemalloc.start()

    LOGGER.info("Step 1: Verifying raw & interim data integrity (SHA-256)...")
    input_summary = verify_task03_inputs()
    clean_orders = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))
    seller_bridge = pd.read_parquet(resolve_project_path("data/interim/order_seller_bridge.parquet"))

    LOGGER.info("Step 2: Auditing 126 columns for T1 Availability (W20) & Prediction Cutoff Contract...")
    avail_res = run_feature_availability_audit(clean_orders)

    LOGGER.info("Step 3: Constructing Target, Label Availability, Prediction Cutoff T1 & Model Population Funnel...")
    pop_res = build_cutoff_target_and_population(clean_orders)
    work_df = pop_res["work_df"]
    eligible_orders = (
        work_df[work_df["is_model_eligible"]]
        .sort_values(["prediction_timestamp", "order_id"])
        .reset_index(drop=True)
    )

    LOGGER.info("Step 4: Computing Base Features (Feature Set A, n=%d)...", len(eligible_orders))
    feat_a = compute_base_features(eligible_orders)

    LOGGER.info("Step 5: Building Historical Event Store & Vectorized Point-in-Time Engine (Seller + Route)...")
    event_store = build_historical_event_store(clean_orders, seller_bridge)
    pit_res = compute_point_in_time_historical_features(eligible_orders, seller_bridge, event_store)
    seller_hist = pit_res["seller_features"]
    route_hist = pit_res["route_features"]
    provenance = pit_res["provenance"]

    # Feature Set B = Feature Set A + Seller History + Route History (identical order_id alignment)
    feat_b = feat_a.merge(seller_hist, on="order_id", validate="one_to_one").merge(
        route_hist, on="order_id", validate="one_to_one"
    )
    assert feat_a["order_id"].equals(feat_b["order_id"])

    proc_dir = resolve_project_path("data/processed")
    proc_dir.mkdir(parents=True, exist_ok=True)
    feat_a.to_parquet(proc_dir / "feature_set_a.parquet", index=False)
    feat_b.to_parquet(proc_dir / "feature_set_b.parquet", index=False)
    seller_hist.to_parquet(proc_dir / "seller_historical_features.parquet", index=False)
    route_hist.to_parquet(proc_dir / "route_historical_features.parquet", index=False)

    LOGGER.info("Step 6: Validating Feature Quality, Coverage & Cold-Start...")
    val_res = validate_features_and_coverage(eligible_orders, feat_a, feat_b, seller_hist, route_hist)

    LOGGER.info("Step 7: Running Leakage Audits, Truncation Test, Future Perturbation & Split Readiness...")
    leak_res = run_leakage_and_pit_audits(
        clean_orders=clean_orders,
        seller_bridge=seller_bridge,
        eligible_orders=eligible_orders,
        feat_a=feat_a,
        feat_b=feat_b,
        seller_hist=seller_hist,
        route_hist=route_hist,
        provenance=provenance,
        event_store=event_store,
        blacklist_df=avail_res["blacklist"],
    )

    LOGGER.info("Step 8: Generating Schemas, Feature Lineage, Contracts, EXP-02 Protocol, Manifest & Figures...")
    cont_res = generate_contracts_lineage_and_figures(
        feat_a=feat_a,
        feat_b=feat_b,
        eligible_orders=eligible_orders,
        funnel_df=pop_res["funnel_df"],
        avail_summary=avail_res["summary"],
        seller_cold_m=val_res["seller_cold_monthly"],
        route_cold_m=val_res["route_cold_monthly"],
        seller_cov=val_res["seller_coverage"],
        route_cov=val_res["route_coverage"],
    )

    _, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    elapsed = time.perf_counter() - t0

    run_summary = {
        "timestamp": datetime.now().isoformat(),
        "elapsed_seconds": round(elapsed, 3),
        "peak_memory_mb": round(peak_mem / (1024 * 1024), 2),
        "input_summary": input_summary,
        "model_eligible_orders": int(len(eligible_orders)),
        "feature_set_a_cols": int(feat_a.shape[1] - 1),
        "feature_set_b_cols": int(feat_b.shape[1] - 1),
        "target_positive_count": int((eligible_orders["target_low_review"] == 1).sum()),
        "target_positive_rate": round(float((eligible_orders["target_low_review"] == 1).mean()), 6),
        "processed_files": cont_res["processed_files"],
        "figures_generated": cont_res["figures_generated"],
    }
    summary_path = resolve_project_path("artifacts/tables/feature_engineering/fe_run_summary.json")
    summary_path.write_text(json.dumps(run_summary, indent=2, ensure_ascii=False), encoding="utf-8")
    LOGGER.info("Completed TASK 04 pipeline in %.2fs (peak mem %.1f MB): Set A=%d cols, Set B=%d cols, n=%d", elapsed, run_summary["peak_memory_mb"], run_summary["feature_set_a_cols"], run_summary["feature_set_b_cols"], run_summary["model_eligible_orders"])
    return run_summary


if __name__ == "__main__":
    run_task04_pipeline()
