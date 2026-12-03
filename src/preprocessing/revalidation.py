"""Raw data revalidation (W06) and offline TASK 01 audit reproducibility check (W08)."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import pandas as pd

from src.data_ingestion.acquire import EXPECTED_OLIST_FILES
from src.data_ingestion.inventory import (
    compute_sha256,
    detect_encoding_and_delimiter,
    inspect_csv_structure,
    run_inventory_audit,
)
from src.data_ingestion.keys_and_relationships import run_keys_and_relationships_audit
from src.data_ingestion.schema_and_quality import run_schema_and_quality_audit
from src.data_ingestion.target_and_delivery import run_target_and_delivery_audit
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path

LOGGER = logging.getLogger(__name__)

AUDIT_TABLES_TO_COMPARE = [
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


def revalidate_raw_data_and_audit(cfg: dict[str, Any] | None = None) -> dict[str, Any]:
    """Re-verify raw CSVs (W06) and re-run full TASK 01 audit offline into a separate folder (W08)."""
    cfg = cfg or load_yaml_config("configs/data_integration_config.yaml")
    raw_dir = resolve_project_path(cfg["paths"]["raw_data_dir"])
    metadata_dir = resolve_project_path(cfg["paths"]["metadata_dir"])
    baseline_audit_dir = resolve_project_path(cfg["paths"]["audit_baseline_dir"])
    reval_audit_dir = resolve_project_path(cfg["paths"]["audit_revalidation_dir"])
    reval_meta_dir = reval_audit_dir / "_meta"
    reval_figs_dir = resolve_project_path("artifacts/figures/data_audit_revalidation")
    out_dir = resolve_project_path(cfg["paths"]["integration_tables_dir"])

    reval_audit_dir.mkdir(parents=True, exist_ok=True)
    reval_meta_dir.mkdir(parents=True, exist_ok=True)
    reval_figs_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. W06: Direct filesystem measurement & manifest reconciliation
    manifest_df = pd.read_csv(metadata_dir / "raw_data_manifest.csv")
    reval_rows = []
    total_bytes = 0
    total_rows = 0

    for fname in EXPECTED_OLIST_FILES:
        fpath = raw_dir / fname
        if not fpath.is_file():
            raise FileNotFoundError(f"Missing raw file during TASK 02 revalidation: {fpath}")
        size_bytes = int(fpath.stat().st_size)
        sha256_now = compute_sha256(fpath)
        enc, delim = detect_encoding_and_delimiter(fpath)
        struct = inspect_csv_structure(fpath, enc, delim)
        total_bytes += size_bytes
        total_rows += struct["row_count"]

        m_row = manifest_df[manifest_df["File_Name"] == fname]
        manifest_bytes = int(m_row["Size_Bytes"].iloc[0]) if not m_row.empty else -1
        manifest_sha = str(m_row["SHA256"].iloc[0]) if not m_row.empty else ""
        manifest_rows = int(m_row["Row_Count"].iloc[0]) if not m_row.empty else -1

        reval_rows.append(
            {
                "File_Name": fname,
                "Observed_Size_Bytes": size_bytes,
                "Manifest_Size_Bytes": manifest_bytes,
                "Size_Match": size_bytes == manifest_bytes,
                "Observed_Decimal_MB": round(size_bytes / 1_000_000, 4),
                "Observed_Binary_MiB": round(size_bytes / (1024 ** 2), 4),
                "Observed_Row_Count": struct["row_count"],
                "Manifest_Row_Count": manifest_rows,
                "Row_Count_Match": struct["row_count"] == manifest_rows,
                "Observed_Column_Count": struct["column_count"],
                "Encoding": enc,
                "Delimiter": delim,
                "Malformed_Rows": struct["malformed_rows"],
                "SHA256_Now": sha256_now,
                "SHA256_Manifest": manifest_sha,
                "SHA256_Match": sha256_now == manifest_sha,
                "Status": "PASS"
                if (size_bytes == manifest_bytes and struct["row_count"] == manifest_rows and sha256_now == manifest_sha and struct["malformed_rows"] == 0)
                else "MISMATCH",
            }
        )

    reval_df = pd.DataFrame(reval_rows)
    reval_df.to_csv(out_dir / "raw_data_revalidation.csv", index=False, encoding="utf-8")

    # 2. W08: Re-run full TASK 01 audit pipeline offline into separate revalidation directory
    LOGGER.info("Re-running full TASK 01 audit offline into %s (preserving TASK 01 baseline)...", reval_audit_dir)
    run_inventory_audit(audit_tables_dir=reval_audit_dir, metadata_dir=reval_meta_dir)
    run_schema_and_quality_audit(audit_dir=reval_audit_dir)
    run_keys_and_relationships_audit(
        audit_tables_dir=reval_audit_dir,
        metadata_dir=reval_meta_dir,
        audit_figs_dir=reval_figs_dir,
    )
    run_target_and_delivery_audit(audit_tables_dir=reval_audit_dir, audit_figs_dir=reval_figs_dir)

    comp_rows = []
    all_reproducible = True
    for table_file in AUDIT_TABLES_TO_COMPARE:
        base_path = baseline_audit_dir / table_file
        new_path = reval_audit_dir / table_file
        if not base_path.is_file() or not new_path.is_file():
            all_reproducible = False
            comp_rows.append(
                {
                    "Audit_Table": table_file,
                    "Baseline_Rows": -1,
                    "Rerun_Rows": -1,
                    "Columns_Match": False,
                    "Content_Logically_Equal": False,
                    "Status": "MISSING_FILE",
                    "Notes": "Thiếu bảng để đối chiếu",
                }
            )
            continue

        df_base = pd.read_csv(base_path)
        df_new = pd.read_csv(new_path)
        cols_match = list(df_base.columns) == list(df_new.columns)
        rows_match = len(df_base) == len(df_new)
        equal_logical = False
        if cols_match and rows_match:
            try:
                pd.testing.assert_frame_equal(
                    df_base.fillna("__NA__").astype(str),
                    df_new.fillna("__NA__").astype(str),
                    check_dtype=False,
                )
                equal_logical = True
            except AssertionError:
                equal_logical = False
        if not equal_logical:
            all_reproducible = False

        comp_rows.append(
            {
                "Audit_Table": table_file,
                "Baseline_Rows": len(df_base),
                "Rerun_Rows": len(df_new),
                "Columns_Match": cols_match,
                "Content_Logically_Equal": equal_logical,
                "Status": "PASS" if equal_logical else "DIFF_FOUND",
                "Notes": "Khớp 100% nội dung logic" if equal_logical else "Có khác biệt so với baseline TASK 01",
            }
        )

    comp_df = pd.DataFrame(comp_rows)
    comp_df.to_csv(out_dir / "audit_reproducibility_comparison.csv", index=False, encoding="utf-8")

    return {
        "total_files": len(reval_df),
        "total_bytes": total_bytes,
        "total_decimal_mb": round(total_bytes / 1_000_000, 4),
        "total_binary_mib": round(total_bytes / (1024 ** 2), 4),
        "total_rows": total_rows,
        "all_sha256_match": bool((reval_df["SHA256_Match"]).all()),
        "all_sizes_match_manifest": bool((reval_df["Size_Match"]).all()),
        "all_audit_tables_reproducible": all_reproducible,
        "w06_prose_discrepancy_bytes": 126_209_000 - total_bytes,
        "revalidation_records": reval_rows,
        "comparison_records": comp_rows,
    }
