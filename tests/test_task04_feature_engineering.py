"""Comprehensive pytest suite for TASK 04 Feature Engineering, Target & Point-in-Time Validation (Groups A-M)."""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from src.business_analysis.population import verify_task03_inputs
from src.feature_engineering.base_features import BASE_FEATURE_LIST, compute_base_features
from src.feature_engineering.historical_events import build_historical_event_store
from src.feature_engineering.point_in_time import (
    compute_point_in_time_historical_features,
    compute_single_order_historical_features,
)
from src.utils.paths import get_project_root, resolve_project_path


# ==============================================================================
# GROUP A — APPROVALS, DECISIONS & SCOPE
# ==============================================================================

def test_group_a_specs_decisions_and_w15_to_w21():
    assert get_project_root() == Path(r"D:\olist-delivery-delay-risk-analysis")
    assert ".venv" in sys.executable.lower()
    assert resolve_project_path("doc/requirements/PROJECT_REQUIREMENTS_V1.5.md").exists()
    assert resolve_project_path("configs/feature_config.yaml").exists()

    corr = pd.read_csv(resolve_project_path("artifacts/tables/eda/task03_correction_register.csv"))
    assert {"W15", "W16", "W17", "W18", "W19", "W20", "W21"}.issubset(set(corr["Warning_ID"]))

    hyp = pd.read_csv(resolve_project_path("data/metadata/hypothesis_registry.csv"))
    assert len(hyp) >= 13
    assert hyp["Test_ID"].is_unique

    j18 = pd.read_csv(resolve_project_path("artifacts/tables/eda/june_2018_diagnostic_comparison.csv"))
    r0 = j18.iloc[0]
    assert int(r0["Late_Orders"]) == 71
    assert int(r0["Eligible_Delivery_KPI_Orders"]) == 6096


# ==============================================================================
# GROUP B — RAW & INTERIM INTEGRITY
# ==============================================================================

def test_group_b_raw_and_interim_integrity():
    s = verify_task03_inputs()
    assert s["raw_sha256_all_match"] is True
    assert s["interim_sha256_all_match"] is True
    assert s["clean_orders_rows"] == 99441
    assert s["clean_orders_cols"] == 126


# ==============================================================================
# GROUP C — TARGET CONSTRUCTION & LABEL AVAILABILITY
# ==============================================================================

def test_group_c_target_and_label_availability():
    elig = pd.read_parquet(resolve_project_path("data/processed/model_eligibility.parquet"))
    tgts = pd.read_parquet(resolve_project_path("data/processed/model_targets.parquet"))
    assert len(elig) == 99441

    # Missing review never coerced to 0
    miss_rev = elig[~elig["has_review"]]
    assert len(miss_rev) == 768
    assert miss_rev["target_low_review"].isna().all()

    # Valid target values strictly in {0, 1} on eligible orders and match review_score <= 2
    assert set(tgts["target_low_review"].unique()) == {0, 1}
    assert ((tgts["review_score"] <= 2).astype(int) == tgts["target_low_review"].astype(int)).all()
    assert (tgts["label_available_at"] > tgts["prediction_timestamp"]).all()


# ==============================================================================
# GROUP D — PREDICTION CUTOFF T1
# ==============================================================================

def test_group_d_prediction_cutoff_t1():
    clean_orders = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))
    elig = pd.read_parquet(resolve_project_path("data/processed/model_eligibility.parquet"))
    tgts = pd.read_parquet(resolve_project_path("data/processed/model_targets.parquet"))

    m = tgts.merge(
        clean_orders[["order_id", "order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date", "order_delivered_customer_date"]],
        on="order_id", suffixes=("", "_src"),
    )
    assert (m["prediction_timestamp"] == m["order_approved_at"]).all()
    assert (m["prediction_timestamp"] >= m["order_purchase_timestamp"]).all()
    assert (m["order_delivered_carrier_date"].isna() | (m["order_delivered_carrier_date"] > m["prediction_timestamp"])).all()
    assert (m["order_delivered_customer_date"].isna() | (m["order_delivered_customer_date"] > m["prediction_timestamp"])).all()
    assert (~elig["is_model_eligible"]).sum() == 99441 - len(tgts)


# ==============================================================================
# GROUP E — FEATURE SET A QUALITY & ZERO LEAKAGE
# ==============================================================================

def test_group_e_feature_set_a_and_availability():
    reg_v2 = pd.read_csv(resolve_project_path("data/metadata/feature_availability_registry_v2.csv"))
    assert len(reg_v2) == 126

    fa = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet"))
    bl = pd.read_csv(resolve_project_path("data/metadata/feature_blacklist.csv"))
    forbidden = set(bl["Column_Name"])
    fa_cols = set(fa.columns) - {"order_id"}
    assert len(fa_cols & forbidden) == 0

    for bad_kw in ["review", "target", "is_late", "delivery_delay_days", "transit_time", "processing_time", "order_status"]:
        assert not any(bad_kw in c.lower() for c in fa_cols)

    # Zero inf in numeric columns
    for c in fa_cols:
        if pd.api.types.is_numeric_dtype(fa[c]):
            assert not np.isinf(fa[c].dropna().to_numpy(dtype=float)).any()

    # Stateless check: single row base features == batch base features
    clean = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))
    sample_row = clean[clean["order_id"] == fa["order_id"].iloc[100]].copy()
    single_a = compute_base_features(sample_row)
    for col in BASE_FEATURE_LIST:
        v1 = fa.loc[fa["order_id"] == sample_row["order_id"].iloc[0], col].iloc[0]
        v2 = single_a[col].iloc[0]
        if pd.isna(v1):
            assert pd.isna(v2)
        else:
            assert v1 == v2


# ==============================================================================
# GROUP F, G, H — POINT-IN-TIME SELLER & ROUTE HISTORY, TRUNCATION & PERTURBATION
# ==============================================================================

def test_group_fgh_point_in_time_truncation_and_perturbation():
    pit = pd.read_csv(resolve_project_path("artifacts/tables/feature_engineering/point_in_time_validation.csv"))
    assert (pit["Violation_Count"] == 0).all()

    trunc = pd.read_csv(resolve_project_path("artifacts/tables/feature_engineering/truncation_test_results.csv"))
    assert (trunc["Status"] == "PASS").all()
    assert (trunc["Max_Abs_Diff"] < 1e-12).all()

    pert = pd.read_csv(resolve_project_path("artifacts/tables/feature_engineering/future_perturbation_test_results.csv"))
    assert (pert["Status"] == "PASS").all()
    assert (pert["Max_Abs_Diff_On_Pre_Cutoff"] < 1e-12).all()

    samp = pd.read_csv(resolve_project_path("artifacts/tables/feature_engineering/historical_feature_sample_validation.csv"))
    assert samp["Exact_Match"].all()

    # Verify cold-start rules on parquet directly
    sh = pd.read_parquet(resolve_project_path("data/processed/seller_historical_features.parquet"))
    rh = pd.read_parquet(resolve_project_path("data/processed/route_historical_features.parquet"))
    assert sh.loc[sh["seller_cold_start_flag"] == 1, "seller_hist_late_rate"].isna().all()
    assert rh.loc[rh["route_cold_start_flag"] == 1, "route_hist_late_rate"].isna().all()

    # Synthetic same-timestamp & self-exclusion unit test
    toy_orders = pd.DataFrame(
        {
            "order_id": ["O1", "O2", "O3"],
            "order_purchase_timestamp": pd.to_datetime(["2018-01-01 10:00:00", "2018-01-05 10:00:00", "2018-01-05 12:00:00"]),
            "order_approved_at": pd.to_datetime(["2018-01-01 11:00:00", "2018-01-05 12:00:00", "2018-01-05 12:00:00"]),
            "order_delivered_customer_date": pd.to_datetime(["2018-01-05 12:00:00", "2018-01-09 12:00:00", "2018-01-10 12:00:00"]),
            "eligible_for_delivery_kpi": [True, True, True],
            "is_late": [1, 0, 1],
            "delivery_delay_days": [2, -1, 3],
            "total_delivery_time_hours": [97.0, 96.0, 120.0],
            "primary_seller_id": ["S1", "S1", "S1"],
            "primary_seller_state": ["SP", "SP", "SP"],
            "customer_state_clean": ["RJ", "RJ", "RJ"],
            "has_items": [True, True, True],
        }
    )
    toy_sb = pd.DataFrame({"order_id": ["O1", "O2", "O3"], "seller_id": ["S1", "S1", "S1"]})
    toy_ev = build_historical_event_store(toy_orders, toy_sb)
    # Query at 2018-01-05 12:00:00 -> O1 delivered AT 12:00:00 exact tie MUST NOT be included under strict '<'!
    res_tie = compute_single_order_historical_features("2018-01-05 12:00:00", "S1", "SP -> RJ", toy_ev, order_id="O2")
    assert res_tie["seller_hist_completed_delivery_count"] == 0
    assert res_tie["seller_cold_start_flag"] == 1
    assert res_tie["seller_hist_late_rate"] is None
    # Query at 2018-01-05 12:00:01 -> O1 delivered BEFORE 12:00:01 MUST be included!
    res_after = compute_single_order_historical_features("2018-01-05 12:00:01", "S1", "SP -> RJ", toy_ev, order_id="O2")
    assert res_after["seller_hist_completed_delivery_count"] == 1
    assert res_after["seller_hist_late_rate"] == 1.0


# ==============================================================================
# GROUP I & J — FEATURE SET A VS B & EXP-PROP-02
# ==============================================================================

def test_group_ij_feature_set_alignment_and_exp02_protocol():
    fa = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet"))
    fb = pd.read_parquet(resolve_project_path("data/processed/feature_set_b.parquet"))
    tgts = pd.read_parquet(resolve_project_path("data/processed/model_targets.parquet"))

    assert len(fa) == len(fb) == len(tgts)
    assert fa["order_id"].equals(fb["order_id"])
    assert fa["order_id"].equals(tgts["order_id"])
    assert set(fa.columns).issubset(set(fb.columns))
    for col in fa.columns:
        assert fa[col].equals(fb[col])

    assert resolve_project_path("doc/experiments/EXP_02_HISTORICAL_FEATURES_PROTOCOL.md").exists()


# ==============================================================================
# GROUP K, L, M — CONTRACTS, REPRODUCIBILITY, STREAMLIT INDEPENDENCE & NO OUT-OF-SCOPE ML
# ==============================================================================

def test_group_klm_contracts_reproducibility_and_scope_boundaries():
    with open(resolve_project_path("data/metadata/inference_feature_contract.yaml"), encoding="utf-8") as f:
        ic = yaml.safe_load(f)
    assert ic["prediction_cutoff"] == "T1 (order_approved_at)"

    with open(resolve_project_path("data/metadata/model_ready_data_contract.yaml"), encoding="utf-8") as f:
        mc = yaml.safe_load(f)
    assert mc["preprocessing_status"] == "UNFITTED_RAW_MODEL_READY_NO_LEAKAGE"

    pm = pd.read_csv(resolve_project_path("data/metadata/processed_data_manifest.csv"))
    assert len(pm) == 6

    repro = json.loads(resolve_project_path("artifacts/tables/feature_engineering/fe_reproducibility_check.json").read_text(encoding="utf-8"))
    assert repro["files_checked"] == repro["identical_sha256_count"]
    assert repro["diff_files"] == []

    # No streamlit dependency in src/feature_engineering
    for py_file in resolve_project_path("src/feature_engineering").glob("*.py"):
        tree = ast.parse(py_file.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert "streamlit" not in alias.name
            elif isinstance(node, ast.ImportFrom):
                assert "streamlit" not in (node.module or "")

    # Zero out-of-scope ML candidate training, tuning, or Streamlit UI files created
    from src.utils.config_loader import load_all_configs
    status = load_all_configs()["project"]["project"]["status"]
    dirs_to_check = ["app"]
    if status.startswith(("TASK_04", "TASK_05", "TASK_06", "TASK_07")):
        dirs_to_check.append("models/main_model")
    if status.startswith(("TASK_04", "TASK_05", "TASK_06")):
        dirs_to_check.extend(["models/trained", "artifacts/tuning"])
    if status.startswith(("TASK_04", "TASK_05")):
        dirs_to_check.extend(["models/baseline", "artifacts/metrics", "artifacts/predictions"])
    for empty_dir in dirs_to_check:
        p = resolve_project_path(empty_dir)
        if p.exists():
            real_files = [f for f in p.rglob("*") if f.is_file() and f.name != ".gitkeep"]
            assert len(real_files) == 0, f"Out-of-scope files in {empty_dir}: {real_files}"

    # No official train/validation/test split CSVs created in data/processed/
    for split_fn in ["train.csv", "validation.csv", "test.csv", "train.parquet", "validation.parquet", "test.parquet"]:
        assert not resolve_project_path(f"data/processed/{split_fn}").exists()
