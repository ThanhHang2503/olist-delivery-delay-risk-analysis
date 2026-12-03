"""Independent CLI runner for TASK 01 data acquisition and quality audit."""

from __future__ import annotations

import argparse
import json
import logging
from typing import Any

import pandas as pd

from src.data_ingestion.acquire import acquire_olist_dataset
from src.data_ingestion.inventory import run_inventory_audit
from src.data_ingestion.keys_and_relationships import run_keys_and_relationships_audit
from src.data_ingestion.metadata_generator import (
    generate_business_question_feasibility,
    generate_data_card,
    generate_data_dictionary,
    generate_integration_plan,
)
from src.data_ingestion.schema_and_quality import run_schema_and_quality_audit
from src.data_ingestion.target_and_delivery import run_target_and_delivery_audit
from src.utils.config_loader import load_all_configs
from src.utils.paths import resolve_project_path

LOGGER = logging.getLogger(__name__)


def run_full_task01_audit(skip_download: bool = False) -> dict[str, Any]:
    """Execute the full TASK 01 ingestion, audit, and metadata generation pipeline."""
    configs = load_all_configs()
    audit_tables_dir = resolve_project_path(configs["project"]["paths"]["tables_dir"]) / "data_audit"
    metadata_dir = resolve_project_path(configs["project"]["paths"]["metadata_dir"])

    if skip_download:
        source_json_path = metadata_dir / "dataset_source.json"
        if source_json_path.exists():
            source_record = json.loads(source_json_path.read_text(encoding="utf-8"))
        else:
            acq = acquire_olist_dataset(force_download=False)
            source_record = acq["source_record"]
    else:
        acq = acquire_olist_dataset(force_download=False)
        source_record = acq["source_record"]

    inv_res = run_inventory_audit()
    qual_res = run_schema_and_quality_audit()
    key_res = run_keys_and_relationships_audit()
    tgt_res = run_target_and_delivery_audit()

    schema_df = pd.read_csv(audit_tables_dir / "schema_profile.csv")
    missing_df = pd.read_csv(audit_tables_dir / "missing_values.csv")

    dd_res = generate_data_dictionary(schema_df, missing_df)
    card_path = generate_data_card(inv_res["inventory_records"], source_record, tgt_res, qual_res)
    bq_path = generate_business_question_feasibility()
    plan_path = generate_integration_plan(tgt_res, key_res["fk_rows"])

    summary = {
        "inventory": inv_res,
        "quality": qual_res,
        "keys_and_relationships": key_res,
        "target_and_delivery": tgt_res,
        "data_dictionary": dd_res,
        "data_card_path": card_path,
        "business_question_feasibility_path": bq_path,
        "integration_plan_path": plan_path,
        "source_record": source_record,
    }
    LOGGER.info("TASK 01 full audit completed successfully.")
    return summary


def main() -> int:
    """CLI entry point for running TASK 01 data audit."""
    parser = argparse.ArgumentParser(description="Run TASK 01 Olist Data Acquisition and Quality Audit.")
    parser.add_argument(
        "--skip-download",
        action="store_true",
        help="Skip online Kaggle metadata/download check if raw CSVs are already present.",
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    summary = run_full_task01_audit(skip_download=args.skip_download)
    print(f"Audited files: {summary['inventory']['file_count']}")
    print(f"Total orders : {summary['target_and_delivery']['total_orders']:,}")
    print(f"Data dict col: {summary['data_dictionary']['total_columns']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
