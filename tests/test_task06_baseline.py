"""Comprehensive Verification Suite for TASK 06 — Dummy Classifier Baseline & Shared Evaluation Framework."""

from __future__ import annotations

import ast
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import yaml

from src.evaluation.classification_metrics import compute_confusion_metrics, compute_threshold_metrics
from src.evaluation.model_evaluator import LONG_METRIC_COLUMNS, evaluate_binary_classifier
from src.evaluation.threshold_selection import search_optimal_threshold_f1
from src.training.model_registry import build_model
from src.utils.paths import resolve_project_path


# ==============================================================================
# GROUP A — SPECIFICATIONS, CONFIGS & LOCKED DECISIONS (DEC-029..033, W31-W35)
# ==============================================================================

def test_group_a_specs_decisions_and_configs():
    assert resolve_project_path("doc/requirements/PROJECT_REQUIREMENTS_V1.7.md").exists()
    assert resolve_project_path("configs/baseline_config.yaml").exists()

    dec_text = resolve_project_path("doc/logs/DECISION_LOG.md").read_text(encoding="utf-8")
    for dec in ["DEC-029", "DEC-030", "DEC-031", "DEC-032", "DEC-033"]:
        assert dec in dec_text

    ec = yaml.safe_load(resolve_project_path("configs/evaluation_config.yaml").read_text(encoding="utf-8"))["evaluation"]
    assert ec["refit_protocol"]["dec_reference"] == "DEC-029"
    assert "Option A" in ec["refit_protocol"]["approved_option"]
    assert ec["model_selection_protocol"]["use_unrounded_metrics_for_ranking"] is True
    assert ec["model_selection_protocol"]["disallow_exp02_delta_as_cross_family_tiebreaker"] is True
    assert ec["threshold_protocol"]["reference_threshold"] == 0.50
    from src.utils.config_loader import load_all_configs
    status = load_all_configs()["project"]["project"]["status"]
    if status.startswith(("TASK_05", "TASK_06", "TASK_07")):
        assert ec["threshold_protocol"]["selected_threshold"] is None
    assert ec["threshold_protocol"]["tie_break_order"] == ["highest_f1_positive", "highest_recall_positive", "highest_precision_positive", "highest_threshold"]

    mc = yaml.safe_load(resolve_project_path("configs/model_config.yaml").read_text(encoding="utf-8"))
    if status.startswith(("TASK_05", "TASK_06", "TASK_07")):
        assert mc["selection"]["selected_main_model"] is None
    assert mc["models"]["baseline"][0]["search_space"]["strategy"] == ["prior"]


# ==============================================================================
# GROUP B — INPUT VALIDATION, POPULATION & TEST LOCK COMPLIANCE
# ==============================================================================

def test_group_b_inputs_population_and_test_lock():
    iv = pd.read_csv(resolve_project_path("artifacts/tables/baseline/baseline_input_validation.csv"))
    assert (iv["Status"] == "PASS").all()

    tl = pd.read_csv(resolve_project_path("artifacts/tables/baseline/baseline_test_lock_audit.csv"))
    assert (tl["Status"] == "PASS").all()

    pop = pd.read_csv(resolve_project_path("artifacts/tables/baseline/baseline_population_summary.csv")).set_index("Population")
    assert int(pop.loc["Effective_Train", "Count"]) == 62_654
    assert int(pop.loc["Effective_Validation", "Count"]) == 11_560
    assert int(pop.loc["Nominal_Test", "Count"]) == 14_171
    assert bool(pop.loc["Effective_Train", "Used_In_Baseline_Fit"]) is True
    assert bool(pop.loc["Nominal_Test", "Used_In_Baseline_Fit"]) is False

    tlog = pd.read_csv(resolve_project_path("doc/logs/TEST_ACCESS_LOG.csv"))
    assert "AUTHORIZED_TEST_READ" not in set(tlog.loc[tlog["Task_ID"] == "TASK_06", "Access_Type"])


# ==============================================================================
# GROUP C — DUMMY CLASSIFIER MODEL INVARIANTS & THEORETICAL MATH PARITY
# ==============================================================================

def test_group_c_dummy_invariants_and_theoretical_math():
    pipe = joblib.load(resolve_project_path("models/baseline/dummy_prior.joblib"))
    clf = pipe.named_steps["classifier"]
    assert clf.strategy == "prior"
    assert clf.random_state == 42

    tr_pred = pd.read_parquet(resolve_project_path("artifacts/predictions/baseline/baseline_train_predictions.parquet"))
    va_pred = pd.read_parquet(resolve_project_path("artifacts/predictions/baseline/baseline_validation_predictions.parquet"))
    assert len(tr_pred) == 62_654 and len(va_pred) == 11_560
    assert len(set(tr_pred["order_id"]) & set(va_pred["order_id"])) == 0

    expected_prior = float(tr_pred["y_true"].mean())
    pos_idx = clf.classes_.tolist().index(1)
    assert abs(float(clf.class_prior_[pos_idx]) - expected_prior) < 1e-12
    assert va_pred["y_score_prior"].nunique() == 1
    assert abs(float(va_pred["y_score_prior"].iloc[0]) - expected_prior) < 1e-12

    # Invariance across Feature Set B and synthetic feature modification
    inv = pd.read_csv(resolve_project_path("artifacts/tables/baseline/baseline_feature_set_invariance.csv"))
    assert (inv["Status"] == "PASS").all()
    assert float(inv["Max_Abs_Prediction_Diff"].iloc[0]) == 0.0

    fb_sample = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet")).head(5).copy()
    p1 = pipe.predict_proba(fb_sample.drop(columns=["order_id"]))[:, pos_idx]
    fb_mod = fb_sample.drop(columns=["order_id"]).copy()
    if "n_items" in fb_mod.columns:
        fb_mod["n_items"] = fb_mod["n_items"] + 99
    p2 = pipe.predict_proba(fb_mod)[:, pos_idx]
    assert np.array_equal(p1, p2)

    theory = pd.read_csv(resolve_project_path("artifacts/tables/baseline/baseline_theoretical_verification.csv"))
    assert len(theory) >= 20
    assert (theory["Status"] == "PASS").all()


# ==============================================================================
# GROUP D — SHARED EVALUATION FRAMEWORK UNIT TESTS & CANDIDATE FACTORY CHECKS
# ==============================================================================

def test_group_d_shared_evaluation_unit_tests():
    # Threshold >= boundary test & zero pred positive NaN check
    y_t = np.array([0, 0, 1, 1])
    y_s = np.array([0.10, 0.4999999, 0.50, 0.90])
    m_05 = compute_threshold_metrics(y_t, y_s, threshold=0.50)
    assert (m_05["tn"], m_05["fp"], m_05["fn"], m_05["tp"]) == (2, 0, 0, 2)

    m_high = compute_threshold_metrics(y_t, y_s, threshold=0.95)
    assert (m_high["tp"], m_high["fp"]) == (0, 0)
    assert np.isnan(m_high["precision_positive"])
    assert np.isnan(m_high["mcc"])

    # Confusion matrix zero-count explicit labels=[0, 1]
    cm = compute_confusion_metrics([0, 0, 0], [0, 0, 0])
    assert cm["tn"] == 3 and cm["tp"] == 0 and cm["fp"] == 0 and cm["fn"] == 0

    # DEC-030 tie-break: same F1+ & Recall+ & Precision+, picks highest threshold
    ts = search_optimal_threshold_f1([0, 1], [0.2, 0.8], extra_grid_points=0)
    assert abs(ts["best_threshold"] - 0.8) < 1e-12

    # Evaluator long schema matches 19 columns
    ev = evaluate_binary_classifier(
        y_t, y_s,
        experiment_id="UNIT_EXP",
        model_id="unit",
        model_name="Unit",
        model_family="UNIT",
        feature_set="A",
        evaluation_population="Unit",
        evaluation_cutoff="2018-04-12",
    )
    assert list(ev["long_df"].columns) == LONG_METRIC_COLUMNS

    # Verify all 5 model factory identifiers instantiate UNFIT cleanly without fitting candidates
    for mid in ["dummy_prior", "logistic_regression", "decision_tree", "random_forest", "lightgbm"]:
        est = build_model(mid)
        assert not hasattr(est, "classes_")


# ==============================================================================
# GROUP E & F — THRESHOLD, CALIBRATION HONESTY, 5-FOLD CV & W31 FOLD 5 AUDIT
# ==============================================================================

def test_group_ef_threshold_calibration_and_5fold_cv():
    cal = pd.read_csv(resolve_project_path("artifacts/metrics/baseline/baseline_calibration_metrics.csv"))
    assert len(cal) == 1
    assert int(cal["Sample_Count"].iloc[0]) == 11_560

    cv_f = pd.read_csv(resolve_project_path("artifacts/metrics/baseline/baseline_cv_fold_metrics.csv"))
    assert len(cv_f) == 5
    f5 = cv_f.loc[cv_f["Fold_ID"] == 5].iloc[0]
    assert int(f5["Val_Nominal_Count"]) == 8_597
    assert int(f5["Val_Effective_Count"]) == 5_231
    assert int(f5["Val_Purged_Count"]) == 3_366
    assert abs(float(f5["Purge_Rate_Val_Pct"]) - 39.1532) < 0.05

    cv_th = pd.read_csv(resolve_project_path("artifacts/tables/baseline/baseline_cv_theoretical_verification.csv"))
    assert (cv_th["Status"] == "PASS").all()

    oof = pd.read_parquet(resolve_project_path("artifacts/predictions/baseline/baseline_oof_predictions.parquet"))
    assert len(oof) == int(cv_f["Val_Effective_Count"].sum())


# ==============================================================================
# GROUP G & H — SERIALIZATION, W35, FIGURES, COMPARISON REGISTRY & REPRODUCIBILITY
# ==============================================================================

def test_group_gh_serialization_figures_and_reproducibility():
    ser = pd.read_csv(resolve_project_path("artifacts/tables/baseline/baseline_serialization_validation.csv"))
    assert (ser["Status"] == "PASS").all()
    assert float(ser["Max_Abs_Diff"].iloc[0]) == 0.0

    w35 = pd.read_csv(resolve_project_path("artifacts/tables/baseline/baseline_w35_contract_check.csv"))
    assert len(w35) == 3 and (w35["Status"] == "PASS").all()

    fman = pd.read_csv(resolve_project_path("artifacts/figures/baseline/figure_manifest.csv"))
    assert len(fman) == 12
    for rel in fman["Relative_Path"]:
        p = resolve_project_path(rel)
        assert p.exists() and p.stat().st_size > 1000

    from src.utils.config_loader import load_all_configs
    status = load_all_configs()["project"]["project"]["status"]
    comp = pd.read_csv(resolve_project_path("artifacts/metrics/model_comparison_registry.csv"))
    done_rows = comp[comp["Status"] == "COMPLETED"]
    not_tr = comp[comp["Status"] == "NOT_TRAINED"]
    if status.startswith("TASK_06"):
        assert len(done_rows) == 2
        assert len(not_tr) == 8
        assert not_tr["Average_Precision"].isna().all()
    elif status.startswith("TASK_07"):
        assert len(done_rows) == 34  # 2 Dummy + 32 TASK 07 candidate rows
    else:
        assert len(comp[comp["Task_ID"].isin(["TASK_06", "TASK_07"]) & (comp["Status"] == "COMPLETED")]) == 34

    rep = pd.read_csv(resolve_project_path("artifacts/tables/baseline/baseline_reproducibility.csv"))
    assert (rep["Status"] == "PASS").all()

    mem = pd.read_csv(resolve_project_path("artifacts/tables/baseline/baseline_memory_profile.csv"))
    assert (mem["Running_Peak_RSS_MB"] > 0).all()


# ==============================================================================
# GROUP I — STRICT TASK 06 SCOPE BOUNDARIES
# ==============================================================================

def test_group_i_strict_scope_boundaries():
    from src.utils.config_loader import load_all_configs
    status = load_all_configs()["project"]["project"]["status"]
    dirs_to_check = ["app"]
    if status.startswith(("TASK_06", "TASK_07")):
        dirs_to_check.append("models/main_model")
    if status.startswith("TASK_06"):
        dirs_to_check.extend(["models/trained", "artifacts/tuning"])
    for empty_dir in dirs_to_check:
        p = resolve_project_path(empty_dir)
        if p.exists():
            real_files = [f for f in p.rglob("*") if f.is_file() and f.name != ".gitkeep"]
            assert len(real_files) == 0, f"Out-of-scope files in {empty_dir}: {real_files}"

    er = pd.read_csv(resolve_project_path("data/metadata/experiment_registry.csv"))
    if status.startswith("TASK_06"):
        assert set(er.loc[er["Task_ID"].isin(["TASK_07", "TASK_09"]), "Status"].unique()) == {"PLANNED"}
    elif status.startswith(("TASK_07", "TASK_08")):
        assert set(er.loc[er["Task_ID"] == "TASK_09", "Status"].unique()) == {"PLANNED"}
    else:
        assert set(er.loc[er["Task_ID"] == "TASK_09", "Status"].unique()).issubset({"PLANNED", "COMPLETED"})

    for py_file in list(resolve_project_path("src/evaluation").glob("*.py")) + [
        resolve_project_path("src/training/baseline.py"),
        resolve_project_path("src/training/baseline_cv.py"),
        resolve_project_path("src/training/run_baseline.py"),
    ]:
        tree = ast.parse(py_file.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not any(k in alias.name for k in ["shap", "streamlit", "GridSearchCV", "RandomizedSearchCV"])
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert not any(k in mod for k in ["shap", "streamlit"])
