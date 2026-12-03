"""Atomic State, Resume Validation & Trial Tracking for TASK 07 Tuning (TASK 07.12)."""

from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from src.utils.paths import resolve_project_path


def write_json_atomic(path: Path, data: Any) -> None:
    """Write JSON atomically via temp file + os.replace to survive interruption."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
    os.replace(tmp, path)


def write_csv_atomic(path: Path, df: pd.DataFrame) -> None:
    """Write CSV atomically via temp file + os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    df.to_csv(tmp, index=False, encoding="utf-8")
    os.replace(tmp, path)


def write_parquet_atomic(path: Path, df: pd.DataFrame) -> None:
    """Write Parquet atomically via temp file + os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    df.to_parquet(tmp, index=False)
    os.replace(tmp, path)


def compute_protocol_hash() -> str:
    """Compute combined SHA-256 fingerprint of locked configs, data manifests & search space."""
    h = hashlib.sha256()
    for rel in [
        "configs/model_config.yaml",
        "configs/training_config.yaml",
        "configs/tuning_config.yaml",
        "configs/evaluation_config.yaml",
        "artifacts/tuning/search_space_lock.json",
        "data/metadata/processed_data_manifest.csv",
    ]:
        p = resolve_project_path(rel)
        if p.exists():
            h.update(p.read_bytes())
    return h.hexdigest()[:16]


def load_existing_fold_results(protocol_hash: str) -> tuple[pd.DataFrame, list[dict[str, Any]]]:
    """Load valid completed fold results matching current protocol_hash for safe resume."""
    tun_dir = resolve_project_path("artifacts/tuning")
    fold_p = tun_dir / "tuning_fold_results.parquet"
    audit_rows: list[dict[str, Any]] = []

    if not fold_p.exists():
        audit_rows.append(
            {
                "Audit_Timestamp": datetime.now().isoformat(timespec="seconds"),
                "Protocol_Hash": protocol_hash,
                "Existing_Rows": 0,
                "Valid_Reused_Rows": 0,
                "Incompatible_Dropped_Rows": 0,
                "Note": "Fresh tuning run started (no prior tuning_fold_results.parquet)",
            }
        )
        return pd.DataFrame(), audit_rows

    df = pd.read_parquet(fold_p)
    if df.empty:
        return df, audit_rows

    compat_mask = (df["Protocol_Hash"] == protocol_hash) & (df["Status"] == "COMPLETED")
    valid_df = df.loc[compat_mask].copy().reset_index(drop=True)
    dropped = int(len(df) - len(valid_df))
    audit_rows.append(
        {
            "Audit_Timestamp": datetime.now().isoformat(timespec="seconds"),
            "Protocol_Hash": protocol_hash,
            "Existing_Rows": int(len(df)),
            "Valid_Reused_Rows": int(len(valid_df)),
            "Incompatible_Dropped_Rows": dropped,
            "Note": "Resumed compatible COMPLETED fold evaluations" if dropped == 0 else "Dropped incompatible/incomplete rows on protocol change",
        }
    )
    return valid_df, audit_rows


def persist_tuning_progress(
    *,
    fold_rows: list[dict[str, Any]],
    trial_rows: list[dict[str, Any]],
    failures: list[dict[str, Any]],
    retries: list[dict[str, Any]],
    resume_audits: list[dict[str, Any]],
    protocol_hash: str,
    planned_total_trials: int,
) -> None:
    """Persist fold results, trial log, failures, retries, resume audit, and atomic run state."""
    tun_dir = resolve_project_path("artifacts/tuning")
    tun_dir.mkdir(parents=True, exist_ok=True)

    if fold_rows:
        write_parquet_atomic(tun_dir / "tuning_fold_results.parquet", pd.DataFrame(fold_rows))
    if trial_rows:
        write_csv_atomic(tun_dir / "tuning_trial_log.csv", pd.DataFrame(trial_rows))
    write_csv_atomic(
        tun_dir / "tuning_failures.csv",
        pd.DataFrame(failures) if failures else pd.DataFrame(columns=["Candidate_ID", "Fold_ID", "Error_Type", "Error_Message", "Timestamp"]),
    )
    write_csv_atomic(
        tun_dir / "tuning_retry_log.csv",
        pd.DataFrame(retries) if retries else pd.DataFrame(columns=["Candidate_ID", "Retry_Attempt", "Reason", "Action", "Outcome", "Timestamp"]),
    )
    if resume_audits:
        audit_p = tun_dir / "tuning_resume_audit.csv"
        if audit_p.exists():
            prev = pd.read_csv(audit_p)
            combined = pd.concat([prev, pd.DataFrame(resume_audits)], ignore_index=True).drop_duplicates(
                subset=["Audit_Timestamp", "Protocol_Hash", "Existing_Rows", "Valid_Reused_Rows"]
            )
        else:
            combined = pd.DataFrame(resume_audits)
        write_csv_atomic(audit_p, combined)

    completed_trials = sum(1 for r in trial_rows if r.get("Status") == "COMPLETED")
    state = {
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "protocol_hash": protocol_hash,
        "planned_total_candidates": planned_total_trials,
        "completed_candidates": completed_trials,
        "completed_fold_fits": len(fold_rows),
        "failed_events": len(failures),
        "retry_events": len(retries),
        "status": "COMPLETED" if completed_trials == planned_total_trials else "IN_PROGRESS",
    }
    write_json_atomic(tun_dir / "tuning_run_state.json", state)
