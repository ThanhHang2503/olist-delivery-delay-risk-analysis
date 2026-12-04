"""Comprehensive Verification Suite for TASK 10 (Groups A-N)."""

from __future__ import annotations

import json
import subprocess

import numpy as np
import pandas as pd
import yaml

from src.data_ingestion.inventory import compute_sha256
from src.evaluation.model_lock_verification import EXPECTED_MAIN_SHA256, EXPECTED_THRESHOLD
from src.inference.explanation_service import ExplanationService
from src.inference.output_schema import validate_prediction_explanation_output
from src.inference.prediction_service import PredictionService
from src.utils.paths import resolve_project_path


# ==============================================================================
# GROUP A & B — GIT GOVERNANCE, W58-W64 & MAIN MODEL INTEGRITY
# ==============================================================================

def test_group_ab_git_governance_w58_w64_and_model_integrity():
    assert resolve_project_path("doc/requirements/PROJECT_REQUIREMENTS_V2.1.md").exists()
    dec_txt = resolve_project_path("doc/logs/DECISION_LOG.md").read_text(encoding="utf-8")
    for dec in ["DEC-046", "DEC-047", "DEC-048", "DEC-049"]:
        assert dec in dec_txt

    ps = pd.read_csv(resolve_project_path("doc/requirements/PROJECT_STATUS.csv")).set_index("Task_ID")
    assert ps.loc["TASK_09", "Status"] == "PASS"
    assert ps.loc["TASK_09", "Approval_Status"] == "APPROVED"

    git_head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=resolve_project_path("."), text=True).strip()
    assert git_head == "20bbe40bbd67dabefb37c7a9a393d0a85d71f0c4"

    assert compute_sha256(resolve_project_path("models/main_model/main_model.joblib")) == EXPECTED_MAIN_SHA256
    fup = pd.read_csv(resolve_project_path("artifacts/tables/explainability/task09_followup_register.csv"))
    assert len(fup) == 7 and (fup["Status"] == "PASS").all()

    w61 = pd.read_csv(resolve_project_path("artifacts/tables/explainability/all_19_pipelines_replay_verification.csv"))
    assert len(w61) == 19 and (w61["Status"] == "PASS").all()
    assert float(w61["Max_Abs_Score_Diff"].max()) < 1e-12


# ==============================================================================
# GROUP C, D & E — SHAP ENGINE, 563->66->8 MAPPING & GLOBAL SHAP
# ==============================================================================

def test_group_cde_shap_mapping_and_global_importance():
    fmap_ver = pd.read_csv(resolve_project_path("artifacts/explainability/feature_mapping/feature_mapping_verification.csv"))
    assert (fmap_ver["Status"] == "PASS").all()

    tmap = pd.read_csv(resolve_project_path("artifacts/explainability/feature_mapping/transformed_to_raw_feature_mapping.csv"))
    rmap = pd.read_csv(resolve_project_path("artifacts/explainability/feature_mapping/raw_feature_group_mapping.csv"))
    assert len(tmap) == 563
    assert len(rmap) == 66
    assert rmap["Feature_Group_ID"].nunique() == 8

    add_df = pd.read_csv(resolve_project_path("artifacts/explainability/global/shap_additivity_verification.csv"))
    assert (add_df["Status"] == "PASS").all()
    assert int(add_df["Failed_Cases"].sum()) == 0
    assert float(add_df["Max_Additivity_Error"].max()) < 1e-6

    glob_raw = pd.read_csv(resolve_project_path("artifacts/explainability/global/global_shap_raw_importance.csv"))
    assert len(glob_raw[glob_raw["Population"] == "Effective_Validation"]) == 66
    assert len(glob_raw[glob_raw["Population"] == "Nominal_Test"]) == 66
    # EXP-PROP-02 Set B features MUST NOT appear inside Set A SHAP
    assert not glob_raw["Raw_Feature_Name"].str.startswith("seller_hist_").any()


# ==============================================================================
# GROUP F & G — PERMUTATION IMPORTANCE, NATIVE MDI & COMPARISON
# ==============================================================================

def test_group_fg_permutation_native_and_method_comparison():
    perm_cfg = json.loads(resolve_project_path("artifacts/explainability/permutation/permutation_config.json").read_text(encoding="utf-8"))
    assert perm_cfg["scoring"] == "average_precision"
    assert perm_cfg["negative_importance_preserved"] is True

    perm_raw = pd.read_csv(resolve_project_path("artifacts/explainability/permutation/permutation_raw_importance.csv"))
    assert len(perm_raw[perm_raw["Population"] == "Effective_Validation"]) == 66
    perm_repro = pd.read_csv(resolve_project_path("artifacts/explainability/permutation/permutation_reproducibility.csv"))
    assert (perm_repro["Status"] == "PASS").all() and float(perm_repro["Max_Abs_Delta_AP_Diff"].max()) < 1e-12

    nat_t = pd.read_csv(resolve_project_path("artifacts/explainability/comparison/rf_native_transformed_importance.csv"))
    assert len(nat_t) == 563 and abs(float(nat_t["RF_Native_MDI_Importance"].sum()) - 1.0) < 1e-6

    agree = pd.read_csv(resolve_project_path("artifacts/explainability/comparison/importance_rank_agreement.csv"))
    assert len(agree) == 6


# ==============================================================================
# GROUP H, I & J — LOCAL SHAP, WHAT-IF RECONCILIATION & BINARY ALERT POLICY
# ==============================================================================

def test_group_hij_local_whatif_and_binary_alert_policy():
    loc_reg = pd.read_csv(resolve_project_path("artifacts/explainability/local/local_case_registry.csv"))
    assert len(loc_reg) >= 16
    for et in ["TP", "TN", "FP", "FN"]:
        assert (loc_reg["Error_Type"] == et).sum() >= 3

    loc_sum = pd.read_csv(resolve_project_path("artifacts/explainability/local/local_case_summary.csv"))
    assert float(loc_sum["Frozen_Score_Diff"].max()) < 1e-12
    assert float(loc_sum["Additivity_Error"].max()) < 1e-6

    wi_add = pd.read_csv(resolve_project_path("artifacts/explainability/whatif/whatif_additivity_verification.csv"))
    assert (wi_add["Status"] == "PASS").all()

    # DEC-047 Binary Alert Policy checks (strict boundary & NO risk_band in official output)
    svc = PredictionService()
    fa = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet")).head(5)
    pred_df = svc.predict_from_feature_frame(fa)
    assert "risk_band" not in pred_df.columns
    assert "alert" in pred_df.columns and "probability_score" in pred_df.columns
    assert np.array_equal(pred_df["alert"].to_numpy(), (pred_df["probability_score"].to_numpy() >= EXPECTED_THRESHOLD).astype("int64"))


# ==============================================================================
# GROUP K, L, M & N — BUSINESS INSIGHTS, SERVICE, REPORTS (26/26) & SCOPE
# ==============================================================================

def test_group_klmn_insights_service_reports_and_scope():
    ins_df = pd.read_csv(resolve_project_path("artifacts/business/advanced_insights/business_insight_registry.csv"))
    assert len(ins_df) >= 5
    assert not ins_df["Evidence_Reference"].isna().any()
    rec_df = pd.read_csv(resolve_project_path("artifacts/business/advanced_insights/business_recommendation_registry.csv"))
    assert len(rec_df) >= 4

    # ExplanationService parity & fault handling
    exp_svc = ExplanationService(max_batch_explain_rows=5)
    fa = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet")).head(3)
    res_row = exp_svc.explain_feature_row(fa.iloc[[0]])
    validate_prediction_explanation_output(res_row)
    assert res_row["explanation"]["status"] == "AVAILABLE"
    assert abs(float(res_row["explanation"]["additivity_error"])) < 1e-6

    # Graceful error fallback without fake SHAP
    broken_row = exp_svc._explain_single_prepared_row(fa.head(0), prob=0.1)
    assert broken_row["status"].startswith("UNAVAILABLE")
    assert broken_row["positive_contributors"] == []

    # Dashboard Handoff files & App still empty until TASK 11
    pol = yaml.safe_load(resolve_project_path("artifacts/dashboard_handoff/binary_alert_policy.yaml").read_text(encoding="utf-8"))
    assert pol["official_three_tier_risk_bands"] is False
    app_files = [f for f in resolve_project_path("app").rglob("*") if f.is_file() and f.name != ".gitkeep"]
    assert len(app_files) == 0

    # 26 mandatory files in doc/task_reports/TASK_10/
    rep_dir = resolve_project_path("doc/task_reports/TASK_10")
    all_files = sorted([p.name for p in rep_dir.iterdir() if p.is_file()])
    assert len(all_files) == 26
    for exact_csv in ["22_FILE_MANIFEST.csv", "23_REQUIREMENTS_COVERAGE.csv", "24_EXPLAINABILITY_ARTIFACT_MANIFEST.csv"]:
        assert (rep_dir / exact_csv).exists()
