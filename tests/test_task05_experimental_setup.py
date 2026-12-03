"""Comprehensive pytest suite for TASK 05 Experimental Setup, Temporal Split, Preprocessing & Protocol Lock (Groups A-M)."""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest
import yaml
from scipy import sparse

from src.evaluation.metric_definitions import compute_binary_classification_metrics, extract_positive_proba
from src.inference.input_validation import validate_structured_order_payload
from src.preprocessing.feature_schema import BINARY_FEATURES, CYCLICAL_FEATURES, prepare_X_for_sklearn
from src.training.dataset_loader import revalidate_model_ready_inputs
from src.training.temporal_split import _choose_group_boundary
from src.utils.paths import get_project_root, resolve_project_path


# ==============================================================================
# GROUP A — APPROVALS, DECISIONS & W22-W30 CORRECTIONS
# ==============================================================================

def test_group_a_approvals_decisions_and_w22_to_w30():
    assert get_project_root() == Path(r"D:\olist-delivery-delay-risk-analysis")
    assert ".venv" in sys.executable.lower()
    assert resolve_project_path("doc/requirements/PROJECT_REQUIREMENTS_V1.6.md").exists()

    ps = pd.read_csv(resolve_project_path("doc/requirements/PROJECT_STATUS.csv")).set_index("Task_ID")
    assert ps.loc["TASK_04", "Approval_Status"] == "APPROVED"

    dec_txt = resolve_project_path("doc/logs/DECISION_LOG.md").read_text(encoding="utf-8")
    for d in ["DEC-022", "DEC-023", "DEC-024", "DEC-025", "DEC-026", "DEC-027", "DEC-028"]:
        assert d in dec_txt

    corr = pd.read_csv(resolve_project_path("artifacts/tables/experimental_setup/task04_correction_register.csv"))
    assert set([f"W{i}" for i in range(22, 31)]).issubset(set(corr["Warning_ID"]))
    assert (corr["Validation_Status"] == "PASS").all()

    # W22: Single-seller vs Multi-seller vs No-item separated explicitly
    w22 = pd.read_csv(resolve_project_path("artifacts/tables/experimental_setup/seller_population_correction.csv"))
    has_rev = w22[w22["Population"] == "POP_HAS_REVIEW"].set_index("Seller_Structure_Group")
    assert int(has_rev.loc["Single-seller (1)", "Reviewed_Orders"]) == 96653
    assert int(has_rev.loc["Single-seller (1)", "Low_Review_Orders"]) == 13296
    assert int(has_rev.loc["No-item/Unknown-seller", "Reviewed_Orders"]) == 756
    assert int(has_rev.loc["No-item/Unknown-seller", "Low_Review_Orders"]) == 601

    pop_reg = pd.read_csv(resolve_project_path("data/metadata/population_registry.csv"))
    assert {"POP_SINGLE_SELLER", "POP_MULTI_SELLER", "POP_NO_ITEM_UNKNOWN_SELLER"}.issubset(set(pop_reg["Population_ID"]))


# ==============================================================================
# GROUP B — DATA INTEGRITY & EXPERIMENTAL CONTRACT
# ==============================================================================

def test_group_b_model_ready_integrity_and_contract():
    reval = revalidate_model_ready_inputs()
    assert reval["raw_ok"] and reval["interim_ok"] and reval["processed_ok"]
    assert reval["total_orders"] == 99441
    assert reval["eligible_orders"] == 94472
    assert reval["set_a_features"] == 66
    assert reval["set_b_features"] == 93

    with open(resolve_project_path("data/metadata/experimental_data_contract.yaml"), encoding="utf-8") as f:
        contract = yaml.safe_load(f)
    assert contract["contract_version"] == "2.0"
    assert contract["split_strategy"]["dec_reference"] == "DEC-022"


# ==============================================================================
# GROUP C & D — TEMPORAL SPLIT T1, TIMESTAMP TIES & LABEL PURGING
# ==============================================================================

def test_group_cd_temporal_split_ties_and_label_purging():
    reg = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    tgts = pd.read_parquet(resolve_project_path("data/processed/model_targets.parquet"))
    m = reg.merge(tgts[["order_id", "label_available_at", "target_low_review"]], on="order_id", validate="one_to_one")

    assert len(m) == 94472
    assert m["order_id"].is_unique
    assert set(m["nominal_split"].unique()) == {"Train", "Validation", "Test"}

    tr = m[m["nominal_split"] == "Train"]
    va = m[m["nominal_split"] == "Validation"]
    te = m[m["nominal_split"] == "Test"]

    # Strict timestamp inequality & no tied timestamp split across boundaries (W24)
    assert tr["prediction_timestamp"].max() < va["prediction_timestamp"].min()
    assert va["prediction_timestamp"].max() < te["prediction_timestamp"].min()
    assert len(set(tr["prediction_timestamp"]) & set(va["prediction_timestamp"])) == 0
    assert len(set(va["prediction_timestamp"]) & set(te["prediction_timestamp"])) == 0

    # Ratios close to 70/15/15
    assert abs(len(tr) / len(m) - 0.70) < 0.005
    assert abs(len(va) / len(m) - 0.15) < 0.005
    assert abs(len(te) / len(m) - 0.15) < 0.005

    # Unit check tie-group helper keeps identical timestamps together
    cum = np.array([3, 8, 12])
    assert _choose_group_boundary(cum, 6) == 2

    # Label Availability Purging (DEC-023)
    c_val = va["prediction_timestamp"].min()
    c_test = te["prediction_timestamp"].min()
    tr_eff = m[m["Eligible_For_Train_Fit"]]
    va_eff = m[m["Eligible_For_Validation_Selection"]]
    rf_eff = m[m["Eligible_For_Final_Refit"]]

    assert (tr_eff["nominal_split"] == "Train").all()
    assert (tr_eff["prediction_timestamp"] < c_val).all()
    assert (tr_eff["label_available_at"] < c_val).all()

    assert (va_eff["nominal_split"] == "Validation").all()
    assert (va_eff["prediction_timestamp"] < c_test).all()
    assert (va_eff["label_available_at"] < c_test).all()

    assert (rf_eff["nominal_split"].isin(["Train", "Validation"])).all()
    assert (rf_eff["label_available_at"] < c_test).all()

    # Purged samples still exist in source model_targets (not deleted) & match counts
    purged_reg = pd.read_parquet(resolve_project_path("data/processed/splits/purged_sample_registry.parquet"))
    assert len(purged_reg) == (len(tr) - len(tr_eff)) + (len(va) - len(va_eff))


# ==============================================================================
# GROUP E — TIME-AWARE EXPANDING WINDOW CROSS-VALIDATION
# ==============================================================================

def test_group_e_expanding_window_cv():
    reg = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    tgts = pd.read_parquet(resolve_project_path("data/processed/model_targets.parquet"))
    cv = pd.read_parquet(resolve_project_path("data/processed/splits/cv_fold_assignments.parquet"))

    m = reg.merge(tgts[["order_id", "label_available_at", "target_low_review"]], on="order_id")
    c_val = m.loc[m["nominal_split"] == "Validation", "prediction_timestamp"].min()
    non_train_ids = set(m.loc[m["nominal_split"] != "Train", "order_id"])

    # Outer Validation & Test never enter CV!
    assert len(set(cv["order_id"]) & non_train_ids) == 0

    cv_val_tbl = pd.read_csv(resolve_project_path("artifacts/tables/experimental_setup/cv_fold_validation.csv"))
    assert len(cv_val_tbl) == 5
    assert (cv_val_tbl["Status"] == "PASS").all()

    m_idx = m.set_index("order_id")
    prev_tr_n = 0
    for fid in sorted(cv["fold_id"].unique()):
        ftr_ids = cv.loc[(cv["fold_id"] == fid) & (cv["role"] == "Fold_Train_Effective"), "order_id"]
        fva_ids = cv.loc[(cv["fold_id"] == fid) & (cv["role"] == "Fold_Val_Effective"), "order_id"]
        ftr = m_idx.loc[ftr_ids]
        fva = m_idx.loc[fva_ids]
        assert len(ftr) > prev_tr_n
        prev_tr_n = len(ftr)
        assert ftr["prediction_timestamp"].max() < fva["prediction_timestamp"].min()
        assert (ftr["label_available_at"] < fva["prediction_timestamp"].min()).all()
        assert (fva["label_available_at"] < c_val).all()
        assert ftr["target_low_review"].nunique() == 2 and fva["target_low_review"].nunique() == 2


# ==============================================================================
# GROUP F & G — PREPROCESSING FIT SCOPE & OUTPUT VALIDATION
# ==============================================================================

def test_group_fg_preprocessing_fit_scope_and_outputs():
    lin_b = joblib.load(resolve_project_path("artifacts/preprocessing/feature_set_b/linear_preprocessor.joblib"))
    tree_b = joblib.load(resolve_project_path("artifacts/preprocessing/feature_set_b/tree_preprocessor.joblib"))

    assert lin_b["artifact_type"] == "PREPROCESSOR_ONLY"
    assert lin_b["is_trained_classifier"] is False
    assert tree_b["artifact_type"] == "PREPROCESSOR_ONLY"
    assert tree_b["is_trained_classifier"] is False

    # Check leakage audit & scope audit tables PASS
    lk = pd.read_csv(resolve_project_path("artifacts/tables/experimental_setup/preprocessing_leakage_audit.csv"))
    assert (lk["Status"] == "PASS").all()
    assert lk["Matches_Train_Only"].all()

    sc = pd.read_csv(resolve_project_path("artifacts/tables/experimental_setup/preprocessing_fit_scope_audit.csv"))
    assert (sc["Status"] == "PASS").all()
    assert (~sc["Outer_Train_Reused"]).all()

    edge = pd.read_csv(resolve_project_path("artifacts/tables/experimental_setup/missing_edge_case_tests.csv"))
    assert (edge["Status"] == "PASS").all()

    # Check tree has no StandardScaler, linear scales continuous/count only
    tree_steps = [s[0] for s in tree_b["preprocessor"].named_transformers_["num_scale"].steps]
    lin_steps = [s[0] for s in lin_b["preprocessor"].named_transformers_["num_scale"].steps]
    assert "scaler" not in tree_steps
    assert "scaler" in lin_steps

    # Transformed feature names match transformed matrix width
    fb = pd.read_parquet(resolve_project_path("data/processed/feature_set_b.parquet")).head(10)
    X_sk = prepare_X_for_sklearn(fb, lin_b["input_features"])
    X_tf = lin_b["preprocessor"].transform(X_sk)
    names_df = pd.read_csv(resolve_project_path("artifacts/preprocessing/feature_set_b/transformed_feature_names.csv"))
    assert X_tf.shape[1] == len(names_df)
    if sparse.issparse(X_tf):
        assert not np.isnan(X_tf.data).any() and not np.isinf(X_tf.data).any()


# ==============================================================================
# GROUP H & I — EXPANDED 27-FEATURE PIT & TRAINING-SERVING PARITY (W26 & W27)
# ==============================================================================

def test_group_hi_expanded_pit_and_training_serving_parity():
    t27 = pd.read_csv(resolve_project_path("artifacts/tables/experimental_setup/expanded_truncation_test_results.csv"))
    assert (t27["Features_Verified"] == 27).all()
    assert (t27["Status"] == "PASS").all()
    assert (t27["Max_Abs_Diff"] < 1e-12).all()

    p27 = pd.read_csv(resolve_project_path("artifacts/tables/experimental_setup/expanded_future_perturbation_test_results.csv"))
    assert len(p27) >= 4
    assert (p27["Features_Verified"] == 27).all()
    assert (p27["Status"] == "PASS").all()

    edges = pd.read_csv(resolve_project_path("artifacts/tables/experimental_setup/pit_edge_case_tests.csv"))
    assert (edges["Status"] == "PASS").all()

    par = pd.read_csv(resolve_project_path("artifacts/tables/experimental_setup/training_serving_parity_results.csv"))
    assert len(par) >= 10
    assert (par["Parity_Status"] == "PARITY_PASS").all()
    assert (par["Mismatch_Count"] == 0).all()

    fmap = pd.read_csv(resolve_project_path("data/metadata/training_serving_feature_mapping.csv"))
    assert len(fmap) == 93
    assert (fmap["Parity_Status"] == "PARITY_PASS").all()

    # Reject forbidden post-event fields at inference validation
    with pytest.raises(ValueError, match="Forbidden"):
        validate_structured_order_payload(
            {
                "order_info": {
                    "order_purchase_timestamp": "2018-01-01 10:00:00",
                    "order_approved_at": "2018-01-01 11:00:00",
                    "order_estimated_delivery_date": "2018-01-15 00:00:00",
                    "customer_state_clean": "SP",
                    "is_late": 1,
                },
                "items": [{"order_item_id": 1, "product_id": "P1", "seller_id": "S1", "price": 50.0, "freight_value": 10.0}],
                "payments": [],
            }
        )


# ==============================================================================
# GROUP J, K, L, M — PROTOCOLS, TEST LOCK, PERFORMANCE & STRICT SCOPE BOUNDARIES
# ==============================================================================

def test_group_jklm_protocol_test_lock_performance_and_scope():
    # Metric definitions & positive class extraction checks
    class _DummyReversed:
        classes_ = np.array([1, 0])
        def predict_proba(self, X):
            return np.array([[0.8, 0.2]] * len(X))

    probs = extract_positive_proba(_DummyReversed(), np.zeros((3, 2)), positive_label=1)
    assert np.allclose(probs, [0.8, 0.8, 0.8])

    und = compute_binary_classification_metrics([0, 0, 0], [0.1, 0.2, 0.3])
    assert und["metric_status"] == "UNDEFINED_SINGLE_CLASS"
    assert np.isnan(und["average_precision"])

    # EXP-PROP-02 locked protocol checks
    with open(resolve_project_path("configs/historical_experiment_config.yaml"), encoding="utf-8") as f:
        hc = yaml.safe_load(f)["historical_experiment"]
    assert hc["primary_metric"] == "average_precision"
    assert hc["practical_improvement_threshold_delta_ap"] == 0.005
    assert hc["paired_bootstrap"]["random_seed"] == 42

    from src.utils.config_loader import load_all_configs
    status = load_all_configs()["project"]["project"]["status"]
    if status.startswith(("TASK_05", "TASK_06", "TASK_07")):
        with open(resolve_project_path("configs/model_config.yaml"), encoding="utf-8") as f:
            mc = yaml.safe_load(f)
        assert mc["selection"]["selected_main_model"] is None
        with open(resolve_project_path("configs/evaluation_config.yaml"), encoding="utf-8") as f:
            ec = yaml.safe_load(f)
        assert ec["evaluation"]["threshold_protocol"]["selected_threshold"] is None
    er = pd.read_csv(resolve_project_path("data/metadata/experiment_registry.csv"))
    if status.startswith("TASK_05"):
        assert set(er["Status"].unique()).issubset({"PLANNED", "READY"})
    elif status.startswith("TASK_06"):
        assert set(er["Status"].unique()).issubset({"PLANNED", "READY", "COMPLETED"})
        assert set(er.loc[er["Task_ID"] != "TASK_06", "Status"].unique()).issubset({"PLANNED"})
    elif status.startswith(("TASK_07", "TASK_08")):
        assert set(er["Status"].unique()).issubset({"PLANNED", "READY", "COMPLETED"})
        assert set(er.loc[er["Task_ID"] == "TASK_09", "Status"].unique()).issubset({"PLANNED"})
    else:
        assert set(er["Status"].unique()).issubset({"PLANNED", "READY", "COMPLETED"})

    # Test Lock + Performance RSS checks
    assert resolve_project_path("data/metadata/test_access_policy.yaml").exists()
    assert resolve_project_path("doc/logs/TEST_ACCESS_LOG.csv").exists()
    mem = pd.read_csv(resolve_project_path("artifacts/tables/experimental_setup/memory_usage_profile.csv"))
    assert (mem["Running_Peak_RSS_MB"] > 0).all()

    # Zero out-of-scope ML candidate training, tuning, or Streamlit UI files created
    dirs_to_check = ["app"]
    if status.startswith(("TASK_05", "TASK_06", "TASK_07")):
        dirs_to_check.append("models/main_model")
    if status.startswith(("TASK_05", "TASK_06")):
        dirs_to_check.extend(["models/trained", "artifacts/tuning"])
    if status.startswith("TASK_05"):
        dirs_to_check.extend(["models/baseline", "artifacts/metrics", "artifacts/predictions"])
    for empty_dir in dirs_to_check:
        p = resolve_project_path(empty_dir)
        if p.exists():
            real_files = [f for f in p.rglob("*") if f.is_file() and f.name != ".gitkeep"]
            assert len(real_files) == 0, f"Out-of-scope files in {empty_dir}: {real_files}"

    # No streamlit dependency in training/evaluation/inference/preprocessing
    for pkg in ["src/training", "src/evaluation", "src/inference", "src/preprocessing"]:
        for py_file in resolve_project_path(pkg).glob("*.py"):
            tree = ast.parse(py_file.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        assert "streamlit" not in alias.name
                elif isinstance(node, ast.ImportFrom):
                    assert "streamlit" not in (node.module or "")
