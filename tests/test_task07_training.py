"""Comprehensive Verification Suite for TASK 07 (Groups A–M per Section 33)."""

from __future__ import annotations

import ast
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import yaml

from src.evaluation.metric_definitions import extract_positive_proba
from src.evaluation.threshold_selection import search_optimal_threshold_f1
from src.utils.paths import resolve_project_path


# ==============================================================================
# GROUP A — PREFLIGHT (W36–W42), V1.8 & DEC-034..037
# ==============================================================================

def test_group_a_preflight_decisions_and_strict_w36():
    assert resolve_project_path("doc/requirements/PROJECT_REQUIREMENTS_V1.8.md").exists()
    assert resolve_project_path("configs/training_config.yaml").exists()
    assert resolve_project_path("configs/tuning_config.yaml").exists()

    dec_txt = resolve_project_path("doc/logs/DECISION_LOG.md").read_text(encoding="utf-8")
    for d in ["DEC-034", "DEC-035", "DEC-036", "DEC-037"]:
        assert d in dec_txt

    corr = pd.read_csv(resolve_project_path("artifacts/tables/training/task06_correction_register.csv"))
    assert len(corr) == 7 and set(corr["Warning_ID"]) == {"W36", "W37", "W38", "W39", "W40", "W41", "W42"}
    assert (corr["Status"] == "PASS").all()

    w36 = pd.read_csv(resolve_project_path("artifacts/tables/training/w36_strict_label_availability_audit.csv"))
    assert (w36["Status"] == "PASS").all()
    assert int(w36["Count_Equal_Cutoff"].sum()) == 0
    assert int(w36["Illegal_Included_Count"].sum()) == 0

    w37 = pd.read_csv(resolve_project_path("artifacts/tables/training/w37_threshold_optimizer_audit.csv"))
    assert (w37["Status"] == "PASS").all()


# ==============================================================================
# GROUP B & C — TRAINING POPULATION, FEATURE WHITELIST & BEFORE-TUNING
# ==============================================================================

def test_group_bc_population_and_before_tuning():
    bt = pd.read_csv(resolve_project_path("artifacts/metrics/trained/before_tuning_metrics.csv"))
    assert len(bt) == 16  # 8 pairs x 2 threshold protocols
    assert bt["Model_ID"].nunique() == 8

    for fam in ["logistic_regression", "decision_tree", "random_forest", "lightgbm"]:
        for fs in ["a", "b"]:
            p = resolve_project_path(f"models/trained/{fam}/feature_set_{fs}/before_tuning/pipeline.joblib")
            assert p.exists(), f"Missing before-tuning model: {p}"


# ==============================================================================
# GROUP D & E — TUNING BUDGET (16/24/24/24), CLASS WEIGHTING, CV & FOLD 5
# ==============================================================================

def test_group_de_tuning_budget_and_5fold_cv():
    cand = pd.read_csv(resolve_project_path("artifacts/tuning/search_candidate_registry.csv"))
    assert len(cand) == 176
    counts = cand.groupby(["Feature_Set", "Model_Family"])["Candidate_ID"].nunique().to_dict()
    for fs in ["A", "B"]:
        assert counts[(fs, "logistic_regression")] == 16
        assert counts[(fs, "decision_tree")] == 24
        assert counts[(fs, "random_forest")] == 24
        assert counts[(fs, "lightgbm")] == 24
        # Every family/set must test both unweighted and class weighting
        for fam in ["logistic_regression", "decision_tree", "random_forest", "lightgbm"]:
            wmodes = set(cand.loc[(cand["Feature_Set"] == fs) & (cand["Model_Family"] == fam), "Weighting_Mode"])
            assert "unweighted" in wmodes and len(wmodes) >= 2

    folds = pd.read_parquet(resolve_project_path("artifacts/tuning/tuning_fold_results.parquet"))
    assert len(folds) == 880
    assert (folds["Status"] == "COMPLETED").all()
    assert folds["Fold_ID"].nunique() == 5

    # Fold 5 retained with ~39.15% purge & per-fold cache isolation
    f5 = folds[folds["Fold_ID"] == 5]
    assert (f5["Val_Effective_Count"] == 5231).all()
    assert (f5["Val_Purged_Count"] == 3366).all()

    tlog = pd.read_csv(resolve_project_path("artifacts/tuning/tuning_trial_log.csv"))
    assert len(tlog) == 176 and (tlog["Status"] == "COMPLETED").all()


# ==============================================================================
# GROUP F, G & H — ALGORITHM PARITY, AFTER-TUNING, EVALUATION & THRESHOLDS
# ==============================================================================

def test_group_fgh_after_tuning_evaluation_and_thresholds():
    best = pd.read_csv(resolve_project_path("artifacts/tuning/tuning_best_candidates.csv"))
    assert len(best) == 8

    at = pd.read_csv(resolve_project_path("artifacts/metrics/trained/after_tuning_metrics.csv"))
    assert len(at) == 16
    assert at["Model_ID"].nunique() == 8

    # Ensure threshold-independent AP identical between reference_0.50 and opt_f1_positive
    for mid, grp in at.groupby("Model_ID"):
        assert len(grp) == 2
        assert abs(float(grp.iloc[0]["Val_AP"]) - float(grp.iloc[1]["Val_AP"])) < 1e-12
        assert abs(float(grp.iloc[0]["Val_ROC_AUC"]) - float(grp.iloc[1]["Val_ROC_AUC"])) < 1e-12

    tr_df = pd.read_csv(resolve_project_path("artifacts/metrics/candidate_threshold_registry.csv"))
    assert len(tr_df) == 16
    assert (tr_df["Status"] == "CANDIDATE_THRESHOLD_ONLY").all()
    assert ((tr_df["Optimized_Threshold"] >= 0.0) & (tr_df["Optimized_Threshold"] <= 1.0)).all()


# ==============================================================================
# GROUP I, J & K — FAIR A/B COMPARISON, RESUME, SERIALIZATION & SMOKE TEST
# ==============================================================================

def test_group_ijk_comparisons_resume_serialization_and_smoke():
    ab = pd.read_csv(resolve_project_path("artifacts/metrics/trained/feature_set_ab_comparison.csv"))
    assert len(ab) == 8

    ba = pd.read_csv(resolve_project_path("artifacts/metrics/trained/before_after_comparison.csv"))
    assert len(ba) == 16

    ser = pd.read_csv(resolve_project_path("artifacts/metrics/trained/serialization_reload_validation.csv"))
    assert len(ser) == 16
    assert (ser["reload_status"] == "PASS").all()
    assert (ser["positive_class_last_verified"]).all()
    assert (ser["reload_max_abs_diff"] < 1e-12).all()

    smk = pd.read_csv(resolve_project_path("artifacts/metrics/trained/inference_smoke_test_results.csv"))
    assert len(smk) == 16 and (smk["Status"] == "PASS").all()

    st = json.loads(resolve_project_path("artifacts/tuning/tuning_run_state.json").read_text(encoding="utf-8"))
    assert st["status"] == "COMPLETED" and st["completed_candidates"] == 176

    rep = pd.read_csv(resolve_project_path("artifacts/tables/training/task07_reproducibility_subset.csv"))
    assert (rep["Status"] == "PASS").all()


# ==============================================================================
# GROUP L & M — STRICT TEST LOCK, NO MAIN MODEL SELECTION, SCOPE & REGRESSION
# ==============================================================================

def test_group_lm_strict_test_lock_and_scope():
    from src.utils.config_loader import load_all_configs
    status = load_all_configs()["project"]["project"]["status"]
    ec = yaml.safe_load(resolve_project_path("configs/evaluation_config.yaml").read_text(encoding="utf-8"))["evaluation"]
    mc = yaml.safe_load(resolve_project_path("configs/model_config.yaml").read_text(encoding="utf-8"))
    if status.startswith("TASK_07"):
        assert ec["threshold_protocol"]["selected_threshold"] is None
        assert mc["selection"]["selected_main_model"] is None

    dirs_to_check = ["app"] + (["models/main_model"] if status.startswith("TASK_07") else [])
    for empty_dir in dirs_to_check:
        p = resolve_project_path(empty_dir)
        if p.exists():
            real_files = [f for f in p.rglob("*") if f.is_file() and f.name != ".gitkeep"]
            assert len(real_files) == 0, f"Out-of-scope files in {empty_dir}: {real_files}"

    pred_dirs = ["artifacts/predictions/baseline", "artifacts/predictions/trained"] if not status.startswith("TASK_07") else ["artifacts/predictions"]
    pred_files = [f.name.lower() for pd_dir in pred_dirs for f in resolve_project_path(pd_dir).rglob("*") if f.is_file()]
    assert not any("test" in fn for fn in pred_files), f"Unauthorized Test prediction file detected: {pred_files}"

    tlog = pd.read_csv(resolve_project_path("doc/logs/TEST_ACCESS_LOG.csv"))
    assert "AUTHORIZED_TEST_READ" not in set(tlog.loc[tlog["Task_ID"] == "TASK_07", "Access_Type"])

    # No SHAP or Streamlit in training/evaluation modules
    for pkg in ["src/training", "src/evaluation"]:
        for py_file in resolve_project_path(pkg).glob("*.py"):
            tree = ast.parse(py_file.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        assert not any(k in alias.name for k in ["shap", "streamlit"])
                elif isinstance(node, ast.ImportFrom):
                    mod = node.module or ""
                    assert not any(k in mod for k in ["shap", "streamlit"])

    # Dummy baseline preserved untouched inside comparison registry
    comp = pd.read_csv(resolve_project_path("artifacts/metrics/model_comparison_registry.csv"))
    assert len(comp[comp["Task_ID"].isin(["TASK_06", "TASK_07"])]) == 34  # 2 Dummy rows + 32 candidate rows
    if not status.startswith("TASK_07"):
        assert len(comp) == 68  # + 34 TASK 08 Nominal Test rows (17 states x 2 thresholds)
    dummy_ap = float(comp.loc[comp["Experiment_ID"] == "EXP-BASELINE-PRIOR-OUTER-REF050", "Average_Precision"].iloc[0])
    assert abs(dummy_ap - 0.10899653979238755) < 1e-12
