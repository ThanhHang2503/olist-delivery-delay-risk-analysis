"""Independent CLI entry point for TASK 02 data integration and cleaning."""

from __future__ import annotations

import argparse
import logging
from typing import Any

from src.preprocessing.aggregators import (
    aggregate_payments,
    build_order_items_enriched_and_aggregated,
    select_reviews,
)
from src.preprocessing.metadata_builder import build_all_task02_metadata
from src.preprocessing.normalizers import (
    clean_geolocation,
    clean_products,
    enrich_customers_and_sellers,
)
from src.preprocessing.order_integrator import integrate_orders_dataset
from src.preprocessing.revalidation import revalidate_raw_data_and_audit
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path

LOGGER = logging.getLogger(__name__)


def run_task02_integration(skip_revalidation: bool = False) -> dict[str, Any]:
    """Execute the full TASK 02 data revalidation, normalization, cleaning, integration, and metadata pipeline."""
    cfg = load_yaml_config("configs/data_integration_config.yaml")

    reval_summary: dict[str, Any] = {}
    if not skip_revalidation:
        LOGGER.info("Step 1/6: Revalidating raw data and rerunning TASK 01 audit offline...")
        reval_summary = revalidate_raw_data_and_audit(cfg)

    cleaning_logs: list[dict[str, Any]] = []

    LOGGER.info("Step 2/6: Cleaning geolocation and enriching customers & sellers...")
    geo_by_zip = clean_geolocation(cfg, cleaning_logs)
    customers_df, sellers_df = enrich_customers_and_sellers(cfg, geo_by_zip, cleaning_logs)

    LOGGER.info("Step 3/6: Cleaning products & category translations...")
    products_df = clean_products(cfg, cleaning_logs)

    LOGGER.info("Step 4/6: Enriching and aggregating order_items, payments, and reviews...")
    raw_dir = resolve_project_path(cfg["paths"]["raw_data_dir"])
    import pandas as pd

    orders_keys = pd.read_csv(raw_dir / "olist_orders_dataset.csv", usecols=["order_id", "customer_id"])
    orders_cust = orders_keys.merge(customers_df, on="customer_id", how="left", validate="one_to_one")

    items_enriched_df, items_agg_df = build_order_items_enriched_and_aggregated(
        cfg, orders_cust, products_df, sellers_df, cleaning_logs
    )
    payments_agg_df = aggregate_payments(cfg, cleaning_logs)
    reviews_sel_df = select_reviews(cfg, cleaning_logs)

    LOGGER.info("Step 5/6: Integrating order-level clean_orders dataset and computing delivery KPIs...")
    clean_orders = integrate_orders_dataset(
        cfg,
        customers_df,
        items_agg_df,
        payments_agg_df,
        reviews_sel_df,
        items_enriched_df,
        cleaning_logs,
    )

    LOGGER.info("Step 6/6: Generating integrated Data Dictionary, Contract, Lineage, Leakage Registry, BQ v2, and Manifest...")
    meta_summary = build_all_task02_metadata(clean_orders, cfg)

    return {
        "revalidation": reval_summary,
        "clean_orders_shape": clean_orders.shape,
        "unique_order_ids": int(clean_orders["order_id"].nunique()),
        "eligible_delivery_kpi": int(clean_orders["eligible_for_delivery_kpi"].sum()),
        "metadata_summary": meta_summary,
    }


def main() -> int:
    """CLI entry point for TASK 02."""
    parser = argparse.ArgumentParser(description="Run TASK 02 Olist Data Integration and Cleaning.")
    parser.add_argument(
        "--skip-revalidation",
        action="store_true",
        help="Skip rerunning the full TASK 01 offline audit comparison.",
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    res = run_task02_integration(skip_revalidation=args.skip_revalidation)
    print(f"clean_orders shape   : {res['clean_orders_shape']}")
    print(f"unique order_ids     : {res['unique_order_ids']:,}")
    print(f"eligible delivery KPI: {res['eligible_delivery_kpi']:,}")
    print(f"metadata summary     : {res['metadata_summary']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
