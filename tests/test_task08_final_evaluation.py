"""Comprehensive Verification Suite for TASK 08 (Groups A-L)."""

from __future__ import annotations

import ast
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import yaml

from src.data_ingestion.inventory import compute_sha256
from src.inference.model_loader import verify_main_model_package_integrity
from src.inference.prediction_service import PredictionService
from src.utils.paths import resolve_project_path


# ==============================================================================
# GROUP A & B — V1.9 GOVERNANCE, DEC-038..041 & W43-W49 PREFLIGHT
# ==============================================================================

def test_group_ab_governance_and_w43_w49_followup():
    assert resolve_project_path("doc/requirements/PROJECT_REQUIREMENTS_V1.9.md").exists()
    assert resolve_project_path("configs/final_evaluation_config.yaml").exists()
    assert resolve_project_path("configs/main_model_config.yaml").exists()

    dec_txt = resolve_project_path("doc/logs/DECISION_LOG.md").read_text(encoding="utf-8")
    for dec in ["DEC-038", "DEC-039", "DEC-040", "DEC-041"]:
        assert dec in dec_txt

    reg = pd.read_csv(resolve_project_path("artifacts/tables/final_evaluation/task07_followup_register.csv"))
    assert len(reg) == 7
    assert (reg["Status"] == "PASS").all()

    w44 = pd.read_csv(resolve_project_path("artifacts/tables/final_evaluation/w44_fit_budget_reconciliation.csv"))
    assert int(w44["Actual_Fits"].sum()) == 1002
    assert int(w44.loc[w44["In_DEC035_Budget"] == True, "Actual_Fits"].sum()) == 888

    w45 = pd.read_csv(resolve_project_path("artifacts/tables/final_evaluation/w45_lr_convergence_audit.csv"))
    lr_b_after = w45[w45["Model_ID"] == "logistic_regression_b_after_tuning"].iloc[0]
    assert bool(lr_b_after["Outer_Converged"]) is False
    assert "NO_RETRAIN" in str(lr_b_after["Action_Taken"])

    w46 = pd.read_csv(resolve_project_path("artifacts/tables/final_evaluation/w46_unrounded_selection_verification.csv"))
    assert str(w46.iloc[0]["Model_ID"]) == "random_forest_a_after_tuning"
    assert bool(w46["Matches_TASK07_Rank"].all())

    fig_a = resolve_project_path("artifacts/figures/training/fig05_groupC_confusion_matrices_setA.png")
    assert fig_a.exists() and fig_a.stat().st_size > 10_000


# ==============================================================================
# GROUP C, D & E — PRE-TEST MAIN MODEL LOCK, CONTROLLED ABLATION & MANIFEST SEAL
# ==============================================================================

def test_group_cde_main_model_ablation_and_pretest_manifest():
    assert resolve_project_path("doc/experiments/MAIN_MODEL_SELECTION_DECISION.md").exists()
    assert resolve_project_path("doc/experiments/EXP_02_FINAL_PRE_TEST_PROTOCOL.md").exists()
    assert resolve_project_path("doc/experiments/TASK_09_ANALYSIS_PRE_TEST_PLAN.md").exists()

    main_dir = resolve_project_path("models/main_model")
    req_files = [
        "main_model.joblib", "preprocessor.joblib", "classifier.joblib",
        "main_model_lock.json", "model_metadata.json", "feature_schema.json",
        "transformed_feature_names.csv", "threshold_config.json", "model_config.yaml",
        "model_manifest.csv", "README.md", "MODEL_CARD.md", "inference_contract.json",
        "dependency_versions.json",
    ]
    for fn in req_files:
        assert (main_dir / fn).exists(), f"Missing main_model artifact: {fn}"

    lock_obj = json.loads((main_dir / "main_model_lock.json").read_text(encoding="utf-8"))
    assert lock_obj["model_id"] == "random_forest_a_after_tuning"
    assert lock_obj["feature_set"] == "A"
    assert int(lock_obj["n_input_features"]) == 66
    assert abs(float(lock_obj["locked_threshold"]) - 0.1547673640213468) < 1e-15
    assert bool(lock_obj["calibration_applied"]) is False
    assert float(lock_obj["validation_reload_parity_max_abs_diff"]) < 1e-12
    assert compute_sha256(main_dir / "main_model.joblib") == lock_obj["source_pipeline_sha256"]

    abl_lock = json.loads(
        resolve_project_path("models/experiments/exp_prop_02/controlled_ablation_lock.json").read_text(encoding="utf-8")
    )
    assert abl_lock["lock_status"] == "LOCKED_BEFORE_TEST_UNLOCK"
    expected_counts = {"A": 66, "B1": 82, "B2": 77, "B3": 93}
    for var, cnt in expected_counts.items():
        assert int(abl_lock["variants"][var]["N_Input_Features"]) == cnt
        assert float(abl_lock["variants"][var]["Reload_Max_Abs_Diff"]) < 1e-12

    pre_reg = pd.read_csv(resolve_project_path("artifacts/metrics/final_evaluation/pre_test_model_registry.csv"))
    assert len(pre_reg) == 19
    assert int(pre_reg["Include_In_17_Official_Eval"].sum()) == 17

    gate_df = pd.read_csv(resolve_project_path("artifacts/metrics/final_evaluation/pre_test_gate_results.csv"))
    assert (gate_df["Passed"] == True).all()

    man_p = resolve_project_path("doc/experiments/PRE_TEST_LOCK_MANIFEST.json")
    sha_p = resolve_project_path("doc/experiments/PRE_TEST_LOCK_MANIFEST.sha256")
    assert sha_p.read_text(encoding="utf-8").strip().split()[0] == compute_sha256(man_p)

    mc = yaml.safe_load(resolve_project_path("configs/model_config.yaml").read_text(encoding="utf-8"))
    ec = yaml.safe_load(resolve_project_path("configs/evaluation_config.yaml").read_text(encoding="utf-8"))
    assert mc["selection"]["selected_main_model"] == "random_forest_a_after_tuning"
    assert abs(float(ec["evaluation"]["threshold_protocol"]["selected_threshold"]) - 0.1547673640213468) < 1e-15


# ==============================================================================
# GROUP F, G & H — CONTROLLED TEST EVALUATION, FROZEN PREDICTIONS & MATH PARITY
# ==============================================================================

def test_group_fgh_test_evaluation_and_math_verification():
    tlog = pd.read_csv(resolve_project_path("doc/logs/TEST_ACCESS_LOG.csv"))
    task8_auth = tlog[(tlog["Task_ID"] == "TASK_08") & (tlog["Access_Type"] == "AUTHORIZED_TEST_READ")]
    assert len(task8_auth) == 2  # Stage A features-only + Stage B target join

    pre_reg = pd.read_csv(resolve_project_path("artifacts/metrics/final_evaluation/pre_test_model_registry.csv"))
    pred_dir = resolve_project_path("artifacts/predictions/final_evaluation")
    for mid in pre_reg["Model_ID"]:
        p = pred_dir / f"{mid}_test_predictions.parquet"
        assert p.exists()
        df_p = pd.read_parquet(p)
        assert len(df_p) == 14_171
        assert {"order_id", "y_true", "Y_Score", "Y_Pred_Ref050", "Y_Pred_OptF1"}.issubset(df_p.columns)
        assert not df_p["Y_Score"].isna().any()

    assert (pred_dir / "all_models_test_predictions_wide.parquet").exists()
    assert (pred_dir / "exp02_test_paired_predictions.parquet").exists()
    err_pop = resolve_project_path("artifacts/error_analysis/main_model_test_error_population.parquet")
    assert err_pop.exists() and len(pd.read_parquet(err_pop)) == 14_171

    met_dir = resolve_project_path("artifacts/metrics/final_evaluation")
    off17 = pd.read_csv(met_dir / "test_official_17_states_metrics.csv")
    assert len(off17) == 34  # 17 states x 2 thresholds
    assert (off17["Ranking_Status"] == "DESCRIPTIVE_TEST_RANKING_ONLY").all()

    math_df = pd.read_csv(met_dir / "test_metric_verification.csv")
    assert len(math_df) == 19
    assert (math_df["Verification_Status"] == "PASS").all()
    assert float(math_df["Max_Abs_Verification_Diff"].max()) < 1e-12

    reg = pd.read_csv(resolve_project_path("artifacts/metrics/model_comparison_registry.csv"))
    main_test = reg[(reg["Task_ID"] == "TASK_08") & (reg["Model_ID"] == "random_forest_a_after_tuning")]
    assert len(main_test) == 2
    assert (main_test["Status"] == "SELECTED_MAIN_MODEL_BEFORE_TEST").all()


# ==============================================================================
# GROUP I, J, K & L — GENERALIZATION, FIGURES, INFERENCE, REPRO & SCOPE
# ==============================================================================

def test_group_ijkl_generalization_figures_inference_and_scope():
    met_dir = resolve_project_path("artifacts/metrics/final_evaluation")
    gen_df = pd.read_csv(met_dir / "train_cv_val_test_generalization.csv")
    assert len(gen_df) == 17

    drift_df = pd.read_csv(met_dir / "target_prevalence_and_score_drift.csv")
    assert len(drift_df) == 17 and not drift_df["Score_PSI_Val_to_Test"].isna().any()

    fman = pd.read_csv(resolve_project_path("artifacts/figures/final_evaluation/figure_manifest.csv"))
    assert len(fman) >= 11
    for rel in fman["Relative_Path"]:
        fp = resolve_project_path(rel)
        assert fp.exists() and fp.stat().st_size > 10_000
    assert "fig05_groupC_test_confusion_matrices_setA.png" in set(fman["File_Name"])
    assert "fig05_groupC_test_confusion_matrices_setB.png" in set(fman["File_Name"])

    integ = verify_main_model_package_integrity()
    assert integ["integrity_status"] == "PASS"

    inf_ver = pd.read_csv(met_dir / "main_model_inference_verification.csv")
    assert (inf_ver["Status"] == "PASS").all()
    assert float(inf_ver["Abs_Score_Diff"].max()) < 1e-12

    repro = pd.read_csv(met_dir / "final_evaluation_reproducibility.csv")
    assert (repro["Status"] == "PASS").all()

    # Check 26 TASK 08 reports exist (00..25)
    rep_dir = resolve_project_path("doc/task_reports/TASK_08")
    md_files = sorted([p.name for p in rep_dir.glob("*.md")])
    assert len(md_files) == 26
    for i in range(26):
        assert any(name.startswith(f"{i:02d}_") for name in md_files), f"Missing report {i:02d}_*"

    # App directory stays empty until TASK 11; TASK 09..14 remain PENDING
    app_files = [f for f in resolve_project_path("app").rglob("*") if f.is_file() and f.name != ".gitkeep"]
    assert len(app_files) == 0

    from src.utils.config_loader import load_all_configs
    status = load_all_configs()["project"]["project"]["status"]
    ps = pd.read_csv(resolve_project_path("doc/requirements/PROJECT_STATUS.csv")).set_index("Task_ID")
    if status.startswith("TASK_08"):
        pending_tasks = ["TASK_09", "TASK_10", "TASK_11", "TASK_12", "TASK_13", "TASK_14"]
    elif status.startswith("TASK_09"):
        pending_tasks = ["TASK_10", "TASK_11", "TASK_12", "TASK_13", "TASK_14"]
    else:
        pending_tasks = ["TASK_11", "TASK_12", "TASK_13", "TASK_14"]
    for tid in pending_tasks:
        assert ps.loc[tid, "Status"] == "PENDING"

    # Also check MODEL_CARD / MODEL_LOCK core invariants remain intact
    for pkg in ["src/training", "src/evaluation", "src/analysis", "src/experiments"]:
        pkg_p = resolve_project_path(pkg)
        if pkg_p.exists():
            for py_file in pkg_p.glob("*.py"):
                tree = ast.parse(py_file.read_text(encoding="utf-8"))
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            assert not any(k in alias.name for k in ["shap", "streamlit"])
                    elif isinstance(node, ast.ImportFrom):
                        assert not any(k in (node.module or "") for k in ["shap", "streamlit"])
