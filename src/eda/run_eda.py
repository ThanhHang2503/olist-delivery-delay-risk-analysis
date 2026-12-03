"""End-to-end CLI runner for TASK 03 Exploratory Data Analysis & Business Analytics."""

from __future__ import annotations

import json
import logging
import time
import tracemalloc
from datetime import datetime
from typing import Any

from src.business_analysis.bias_analysis import run_bias_and_sensitivity_analysis
from src.business_analysis.contribution_analysis import run_contribution_analysis
from src.business_analysis.customer_experience import run_customer_experience_analysis
from src.business_analysis.geographic_analysis import run_geographic_analysis
from src.business_analysis.insight_generator import generate_business_insights_and_metadata
from src.business_analysis.kpi import build_kpi_registry, compute_kpis
from src.business_analysis.population import (
    build_population_registry,
    load_interim_datasets,
    verify_task03_inputs,
)
from src.business_analysis.product_analysis import run_product_analysis
from src.business_analysis.seller_analysis import run_seller_analysis
from src.business_analysis.statistical_tests import run_statistical_tests
from src.business_analysis.temporal_analysis import run_temporal_analysis
from src.eda.descriptive_statistics import run_descriptive_statistics
from src.eda.univariate_bivariate_multivariate import (
    enrich_eda_working_columns,
    run_univariate_bivariate_multivariate,
)
from src.eda.visualization import generate_all_eda_figures
from src.utils.paths import resolve_project_path

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
LOGGER = logging.getLogger("run_eda")


def run_task03_pipeline() -> dict[str, Any]:
    """Execute the full deterministic TASK 03 EDA & Business Analytics pipeline."""
    t0 = time.perf_counter()
    tracemalloc.start()

    LOGGER.info("Step 1: Verifying TASK 03 input integrity (raw & interim SHA-256)...")
    input_summary = verify_task03_inputs()
    datasets = load_interim_datasets()
    clean_orders = datasets["clean_orders"]
    items_enriched = datasets["order_items_enriched"]
    seller_bridge = datasets["order_seller_bridge"]
    category_bridge = datasets["order_category_bridge"]

    # Create in-memory working copy with categorical bins so all 5 Contribution dimensions work cleanly
    work_df = enrich_eda_working_columns(clean_orders)

    LOGGER.info("Step 2: Building Population Registry & KPI Registry...")
    pop_reg = build_population_registry(work_df, items_enriched)
    kpi_reg = build_kpi_registry()
    overall_kpis = compute_kpis(work_df)

    LOGGER.info("Step 3: Running Descriptive & Univariate/Bivariate/Multivariate EDA...")
    desc_res = run_descriptive_statistics(clean_orders)
    ubm_res = run_univariate_bivariate_multivariate(work_df)
    eda_res = {**desc_res, **ubm_res}

    LOGGER.info("Step 4: Running Temporal & Contribution Analysis...")
    temporal_res = run_temporal_analysis(work_df)
    contrib_res = run_contribution_analysis(work_df, temporal_res["monthly_kpis"])

    LOGGER.info("Step 5: Running Geographic, Product, Seller & Customer Experience Analysis...")
    geo_res = run_geographic_analysis(work_df, items_enriched, seller_bridge)
    prod_res = run_product_analysis(work_df, items_enriched, category_bridge)
    seller_res = run_seller_analysis(work_df, seller_bridge)
    cust_res = run_customer_experience_analysis(work_df)

    LOGGER.info("Step 6: Running Statistical Hypothesis Tests (H01-H07 + Holm)...")
    stat_res = run_statistical_tests(work_df)

    LOGGER.info("Step 7: Running Data Bias & Multi-Dimensional Sensitivity Analysis...")
    bias_res = run_bias_and_sensitivity_analysis(work_df, seller_bridge, category_bridge)

    LOGGER.info("Step 8: Generating Dynamic Business Insights, Q01-Q28 Matrix, Contract & Feature Candidates...")
    insight_res = generate_business_insights_and_metadata(
        work_df,
        temporal_res=temporal_res,
        contrib_res=contrib_res,
        geo_res=geo_res,
        prod_res=prod_res,
        seller_res=seller_res,
        cust_res=cust_res,
        stat_res=stat_res,
        bias_res=bias_res,
        eda_res=eda_res,
    )

    LOGGER.info("Step 9: Generating 300 DPI Vietnamese Figures & Manifests...")
    fig_manifest, table_manifest = generate_all_eda_figures(
        work_df,
        pop_reg=pop_reg,
        temporal_res=temporal_res,
        contrib_res=contrib_res,
        geo_res=geo_res,
        prod_res=prod_res,
        seller_res=seller_res,
        cust_res=cust_res,
        stat_res=stat_res,
        bias_res=bias_res,
        eda_res=eda_res,
    )

    current_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    elapsed = time.perf_counter() - t0

    run_summary = {
        "timestamp": datetime.now().isoformat(),
        "elapsed_seconds": round(elapsed, 3),
        "peak_memory_mb": round(peak_mem / (1024 * 1024), 2),
        "input_summary": input_summary,
        "overall_kpis": {k: (None if (isinstance(v, float) and v != v) else v) for k, v in overall_kpis.items()},
        "population_count": int(len(pop_reg)),
        "kpi_count": int(len(kpi_reg)),
        "tables_generated": int(len(table_manifest)),
        "figures_generated": int(len(fig_manifest)),
        "insights_generated": int(len(insight_res["business_insight_registry"])),
    }

    log_path = resolve_project_path("artifacts/tables/eda/eda_run_summary.json")
    log_path.write_text(json.dumps(run_summary, indent=2, ensure_ascii=False), encoding="utf-8")
    LOGGER.info("Completed TASK 03 pipeline in %.2fs (peak mem %.1f MB): %d tables, %d figures.", elapsed, run_summary["peak_memory_mb"], run_summary["tables_generated"], run_summary["figures_generated"])
    return run_summary


if __name__ == "__main__":
    run_task03_pipeline()
