"""Model-ready dataset loader, integrity verifier, and Test Lock enforcer (TASK 05.2 & 05.22)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import numpy as np
import pandas as pd
import yaml

from src.data_ingestion.inventory import compute_sha256
from src.utils.paths import resolve_project_path


def log_test_access(
    task_id: str,
    purpose: str,
    access_type: str,
    authorized_scope: str,
    result: str,
    notes: str,
    dataset_version: str = "Olist_v2_FE_v1",
) -> None:
    """Append an auditable read-access record to doc/logs/TEST_ACCESS_LOG.csv."""
    log_p = resolve_project_path("doc/logs/TEST_ACCESS_LOG.csv")
    log_p.parent.mkdir(parents=True, exist_ok=True)
    cols = [
        "Access_Date", "Task_ID", "Dataset_Version", "Access_Purpose",
        "Access_Type", "Authorized_Scope", "Result", "Notes",
    ]
    new_row = {
        "Access_Date": datetime.now().strftime("%Y-%m-%d"),
        "Task_ID": task_id,
        "Dataset_Version": dataset_version,
        "Access_Purpose": purpose,
        "Access_Type": access_type,
        "Authorized_Scope": authorized_scope,
        "Result": result,
        "Notes": notes,
    }
    if log_p.exists():
        df = pd.read_csv(log_p)
        # Avoid spamming duplicate setup logs on repeated reproducible runs by matching key
        dup_mask = (
            (df["Task_ID"] == task_id)
            & (df["Access_Purpose"] == purpose)
            & (df["Access_Type"] == access_type)
        )
        if dup_mask.any():
            df.loc[dup_mask, ["Access_Date", "Result", "Notes"]] = [
                new_row["Access_Date"], new_row["Result"], new_row["Notes"]
            ]
        else:
            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    else:
        df = pd.DataFrame([new_row], columns=cols)
    df.to_csv(log_p, index=False, encoding="utf-8")


def write_test_access_policy() -> dict[str, Any]:
    """Create data/metadata/test_access_policy.yaml enforcing TEST_LOCKED_FOR_MODEL_SELECTION."""
    policy = {
        "policy_version": "1.0",
        "status": "TEST_LOCKED_FOR_MODEL_SELECTION",
        "test_ratio_nominal": 0.15,
        "eda_full_history_disclaimer": (
            "TASK 03 EDA examined full historical aggregate distributions; therefore Test is NOT claimed "
            "to have never been viewed in aggregate, but from TASK 05 onward Test is strictly isolated "
            "from all feature selection, preprocessing fitting, CV, tuning, model selection, and threshold choices."
        ),
        "allowed_in_task_05": [
            "Record split membership and deterministic order_id hashes",
            "Verify prediction_timestamp boundary (> max Validation.prediction_timestamp)",
            "Verify technical schema, dtypes, and zero-overlap constraints",
            "Verify mechanical pipeline schema compatibility ONLY without inspecting Test target or metrics",
        ],
        "forbidden_until_task_08_lock": [
            "Computing or tuning model hyperparameters using Test",
            "Selecting features, models, or thresholds based on Test",
            "Fitting imputers, encoders, scalers, or class weights using Test",
            "Computing Test target-specific optimization or calibration",
        ],
        "unlock_condition": "Only after Main Model, Feature Set, Preprocessor, Hyperparameters, and Decision Threshold are permanently locked in TASK 08.",
    }
    out_p = resolve_project_path("data/metadata/test_access_policy.yaml")
    with open(out_p, "w", encoding="utf-8") as f:
        yaml.safe_dump(policy, f, allow_unicode=True, sort_keys=False)
    return policy


def revalidate_model_ready_inputs() -> dict[str, Any]:
    """Verify SHA-256 of raw (9), interim (12), processed (6), and Feature Set A/B parity."""
    raw_m = pd.read_csv(resolve_project_path("data/metadata/raw_data_manifest.csv"))
    int_m = pd.read_csv(resolve_project_path("data/metadata/interim_data_manifest.csv"))
    proc_m = pd.read_csv(resolve_project_path("data/metadata/processed_data_manifest.csv"))

    raw_ok = all(compute_sha256(resolve_project_path(r["Relative_Path"])) == r["SHA256"] for _, r in raw_m.iterrows())
    int_ok = all(compute_sha256(resolve_project_path(r["Relative_Path"])) == r["SHA256"] for _, r in int_m.iterrows())
    proc_ok = all(compute_sha256(resolve_project_path(r["Relative_Path"])) == r["SHA256"] for _, r in proc_m.iterrows())
    if not (raw_ok and int_ok and proc_ok):
        raise ValueError(f"Integrity verification failed: raw={raw_ok}, interim={int_ok}, processed={proc_ok}")

    fa = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet"))
    fb = pd.read_parquet(resolve_project_path("data/processed/feature_set_b.parquet"))
    tgts = pd.read_parquet(resolve_project_path("data/processed/model_targets.parquet"))
    elig = pd.read_parquet(resolve_project_path("data/processed/model_eligibility.parquet"))
    sh = pd.read_parquet(resolve_project_path("data/processed/seller_historical_features.parquet"))
    rh = pd.read_parquet(resolve_project_path("data/processed/route_historical_features.parquet"))

    wl = set(pd.read_csv(resolve_project_path("data/metadata/feature_whitelist.csv"))["Feature_Name"])
    bl = set(pd.read_csv(resolve_project_path("data/metadata/feature_blacklist.csv"))["Column_Name"])

    a_cols = [c for c in fa.columns if c != "order_id"]
    b_cols = [c for c in fb.columns if c != "order_id"]
    sh_cols = [c for c in sh.columns if c != "order_id"]
    rh_cols = [c for c in rh.columns if c != "order_id"]

    # Strict alignment checks
    assert fa["order_id"].is_unique and fb["order_id"].is_unique and tgts["order_id"].is_unique
    assert fa["order_id"].notna().all() and fb["order_id"].notna().all()
    assert fa["order_id"].equals(fb["order_id"])
    assert fa["order_id"].equals(tgts["order_id"])
    assert fa["order_id"].equals(sh["order_id"])
    assert fa["order_id"].equals(rh["order_id"])
    assert len(elig) == 99_441
    assert len(fa) == 94_472
    assert len(a_cols) == 66 and len(b_cols) == 93
    assert len(sh_cols) == 16 and len(rh_cols) == 11
    assert not (set(b_cols) & bl), f"Blacklist leakage detected: {set(b_cols) & bl}"
    assert set(a_cols).issubset(set(b_cols))
    for col in a_cols:
        assert fa[col].equals(fb[col]), f"Set A/B mismatch in {col}"

    # Verify zero Inf in numeric columns
    num_b = fb[b_cols].select_dtypes(include=[np.number])
    assert int(np.isinf(num_b.to_numpy(dtype="float64")).sum()) == 0, "Unexpected Inf values in feature_set_b"

    return {
        "raw_files": len(raw_m),
        "raw_ok": raw_ok,
        "interim_files": len(int_m),
        "interim_ok": int_ok,
        "processed_files": len(proc_m),
        "processed_ok": proc_ok,
        "total_orders": int(len(elig)),
        "eligible_orders": int(len(fa)),
        "excluded_orders": int(len(elig) - len(fa)),
        "target_positive": int((tgts["target_low_review"] == 1).sum()),
        "target_negative": int((tgts["target_low_review"] == 0).sum()),
        "target_positive_rate": float((tgts["target_low_review"] == 1).mean()),
        "set_a_features": len(a_cols),
        "set_b_features": len(b_cols),
        "seller_hist_features": len(sh_cols),
        "route_hist_features": len(rh_cols),
        "seller_cold_start_orders": int((sh["seller_cold_start_flag"] == 1).sum()),
        "route_cold_start_orders": int((rh["route_cold_start_flag"] == 1).sum()),
        "conflict_orders_in_model": int(tgts["has_review_binary_conflict"].sum()),
        "whitelist_count": len(wl),
        "blacklist_count": len(bl),
    }


def load_experimental_data(
    feature_set: str = "B",
    allow_test: bool = False,
    task_id: str = "TASK_05",
) -> dict[str, Any]:
    """Load X, y, metadata cleanly enforcing Test Lock unless explicitly authorized at TASK 08+."""
    fb_path = "data/processed/feature_set_b.parquet" if feature_set in ("B", "B1", "B2", "B3") else "data/processed/feature_set_a.parquet"
    df_feat = pd.read_parquet(resolve_project_path(fb_path))
    tgts = pd.read_parquet(resolve_project_path("data/processed/model_targets.parquet"))
    split_reg = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))

    merged = split_reg.merge(
        tgts[["order_id", "target_low_review", "label_available_at", "has_review_binary_conflict"]],
        on="order_id",
        how="left",
        validate="one_to_one",
    ).merge(df_feat, on="order_id", how="left", validate="one_to_one")

    if not allow_test:
        merged = merged[merged["nominal_split"] != "Test"].copy().reset_index(drop=True)
        log_test_access(
            task_id=task_id,
            purpose=f"Load Train+Validation data (Feature Set {feature_set})",
            access_type="READ_EXCLUDING_TEST",
            authorized_scope="Train & Validation ONLY (Test Excluded)",
            result="ALLOWED_TEST_EXCLUDED",
            notes="Enforced allow_test=False per test_access_policy.yaml",
        )
    else:
        log_test_access(
            task_id=task_id,
            purpose=f"Load Full Experimental Data incl. Test (Feature Set {feature_set})",
            access_type="AUTHORIZED_TEST_READ",
            authorized_scope="Full dataset including Test",
            result="ALLOWED",
            notes="Explicitly authorized test read",
        )

    feat_cols = [c for c in df_feat.columns if c != "order_id"]
    if feature_set == "B1":
        feat_cols = [c for c in feat_cols if not c.startswith("route_hist_") and c not in ("route_has_history", "route_cold_start_flag", "route_low_history_sample_flag")]
    elif feature_set == "B2":
        feat_cols = [c for c in feat_cols if not c.startswith(("seller_hist_", "sellers_")) and c not in ("seller_has_history", "seller_cold_start_flag", "seller_low_history_sample_flag")]

    meta_cols = [c for c in split_reg.columns] + ["label_available_at", "has_review_binary_conflict"]
    return {
        "X": merged[feat_cols].copy(),
        "y": merged["target_low_review"].astype("int64").copy(),
        "metadata": merged[meta_cols].copy(),
        "feature_names": feat_cols,
    }
