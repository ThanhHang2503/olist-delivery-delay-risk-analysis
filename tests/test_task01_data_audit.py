"""Verification test suite for TASK 01 data acquisition and data quality audit."""

from __future__ import annotations

import json
import subprocess
import sys

import pandas as pd

from src.data_ingestion.acquire import EXPECTED_OLIST_FILES
from src.data_ingestion.inventory import compute_sha256, run_inventory_audit
from src.utils.paths import resolve_project_path


def test_raw_dataset_files_and_source_metadata() -> None:
    """Verify official source metadata and presence/readability of all 9 Olist CSVs."""
    source_path = resolve_project_path("data/metadata/dataset_source.json")
    assert source_path.is_file()
    source_data = json.loads(source_path.read_text(encoding="utf-8"))
    assert source_data["dataset_identifier"] == "olistbr/brazilian-ecommerce"
    assert "kaggle.com/datasets/olistbr/brazilian-ecommerce" in source_data["source_url"]

    raw_dir = resolve_project_path("data/raw_data")
    for fname in EXPECTED_OLIST_FILES:
        fpath = raw_dir / fname
        assert fpath.is_file(), f"Missing raw CSV: {fname}"
        assert fpath.stat().st_size > 0, f"Empty raw CSV: {fname}"


def test_raw_manifest_sha256_integrity_unchanged() -> None:
    """Verify manifest SHA-256 hashes exist and match current raw files unchanged."""
    manifest_path = resolve_project_path("data/metadata/raw_data_manifest.csv")
    assert manifest_path.is_file()
    manifest_df = pd.read_csv(manifest_path)
    assert len(manifest_df) == len(EXPECTED_OLIST_FILES)
    assert set(manifest_df["File_Name"]) == set(EXPECTED_OLIST_FILES)
    assert (manifest_df["Status"] == "VALID").all()

    for _, row in manifest_df.iterrows():
        fpath = resolve_project_path(row["Relative_Path"])
        assert fpath.is_file()
        assert len(str(row["SHA256"])) == 64
        assert compute_sha256(fpath) == row["SHA256"]


def test_metadata_documents_and_data_dictionary_coverage() -> None:
    """Verify Data Card, Data Dictionary, ERD, Business Feasibility, and Integration Plan."""
    required_meta_files = [
        "data/metadata/data_card.md",
        "data/metadata/data_dictionary.md",
        "data/metadata/data_dictionary.csv",
        "data/metadata/dataset_erd.mmd",
        "data/metadata/business_question_feasibility.csv",
        "data/metadata/integration_plan.csv",
        "artifacts/figures/data_audit/dataset_erd.png",
        "artifacts/figures/data_audit/order_status_and_review_audit.png",
        "artifacts/figures/data_audit/delivery_availability_by_month.png",
    ]
    for rel in required_meta_files:
        p = resolve_project_path(rel)
        assert p.is_file(), f"Missing metadata/figure file: {rel}"
        assert p.stat().st_size > 0, f"Empty metadata/figure file: {rel}"

    schema_df = pd.read_csv(resolve_project_path("artifacts/tables/data_audit/schema_profile.csv"))
    dd_df = pd.read_csv(resolve_project_path("data/metadata/data_dictionary.csv"))
    assert len(dd_df) == len(schema_df)
    assert set(zip(dd_df["Table_Name"], dd_df["Column_Name"])) == set(
        zip(schema_df["Table_Name"], schema_df["Column_Name"])
    )


def test_audit_tables_exist_and_are_populated() -> None:
    """Verify all required TASK 01 audit CSV tables exist and contain real audit records."""
    audit_files = [
        "dataset_inventory.csv",
        "schema_profile.csv",
        "missing_values.csv",
        "duplicate_profile.csv",
        "primary_key_audit.csv",
        "foreign_key_audit.csv",
        "relationship_cardinality.csv",
        "invalid_values.csv",
        "statistical_outliers.csv",
        "datetime_quality.csv",
        "order_status_profile.csv",
        "review_score_profile.csv",
        "review_multiplicity.csv",
        "target_feasibility.csv",
        "delivery_data_availability.csv",
    ]
    for fname in audit_files:
        fpath = resolve_project_path(f"artifacts/tables/data_audit/{fname}")
        assert fpath.is_file(), f"Missing audit table: {fname}"
        df = pd.read_csv(fpath)
        assert not df.empty, f"Empty audit table: {fname}"


def test_no_out_of_scope_artifacts_or_models_created() -> None:
    """Ensure out-of-scope processed datasets, models, or fake metrics are not created."""
    from src.utils.config_loader import load_all_configs

    status = load_all_configs()["project"]["project"]["status"]
    dirs_to_check: list[str] = []
    if status.startswith(("TASK_01", "TASK_02", "TASK_03", "TASK_04", "TASK_05", "TASK_06", "TASK_07")):
        dirs_to_check.append("models/main_model")
    if status.startswith(("TASK_01", "TASK_02", "TASK_03", "TASK_04", "TASK_05", "TASK_06")):
        dirs_to_check.append("models/trained")
    if status.startswith(("TASK_01", "TASK_02", "TASK_03", "TASK_04", "TASK_05")):
        dirs_to_check.extend(["models/baseline", "artifacts/metrics", "artifacts/predictions"])
    if status.startswith(("TASK_01", "TASK_02", "TASK_03")):
        dirs_to_check.insert(0, "data/processed")
    if status.startswith("TASK_01"):
        dirs_to_check.insert(0, "data/interim")

    for empty_dir in dirs_to_check:
        dir_path = resolve_project_path(empty_dir)
        files = [p for p in dir_path.rglob("*") if p.is_file()]
        assert files == [], f"Unexpected out-of-scope files in {empty_dir}: {files}"


def test_inventory_rerun_is_idempotent_and_preserves_sha256() -> None:
    """Verify inventory audit can be re-executed cleanly without modifying raw files."""
    before_df = pd.read_csv(resolve_project_path("data/metadata/raw_data_manifest.csv"))
    res = run_inventory_audit()
    after_df = pd.read_csv(resolve_project_path("data/metadata/raw_data_manifest.csv"))
    assert res["file_count"] == len(EXPECTED_OLIST_FILES)
    assert list(before_df["SHA256"]) == list(after_df["SHA256"])
    assert list(before_df["Row_Count"]) == list(after_df["Row_Count"])


def test_pip_check_clean() -> None:
    """Verify no dependency conflicts exist in .venv."""
    proc = subprocess.run(
        [sys.executable, "-m", "pip", "check"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "No broken requirements found." in proc.stdout
