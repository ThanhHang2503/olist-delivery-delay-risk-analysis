"""TASK 08 Orchestrator CLI: Pre-Test Gate, Locks, Controlled Test Evaluation & Packaging."""

from __future__ import annotations

import argparse
import json

import joblib
import numpy as np
import pandas as pd

from src.data_ingestion.inventory import compute_sha256
from src.evaluation.final_evaluator import run_final_test_evaluation
from src.evaluation.final_model_comparison import generate_final_evaluation_figures
from src.evaluation.generalization_analysis import run_generalization_and_drift_analysis
from src.evaluation.metric_definitions import extract_positive_proba
from src.evaluation.model_lock import lock_and_package_main_model
from src.evaluation.model_selection import write_main_model_selection_decision
from src.evaluation.pre_test_gate import run_pre_test_preflight
from src.evaluation.test_access_guard import (
    build_pre_test_registry_and_manifest,
    verify_pre_test_gate_before_test_unlock,
    write_exp02_and_task09_pre_test_docs,
)
from src.evaluation.test_prediction_runner import (
    run_stage_a_frozen_test_predictions,
    run_stage_b_attach_target_and_export_frozen,
)
from src.inference.prediction_service import run_inference_package_verification
from src.preprocessing.feature_schema import get_feature_columns_for_set, prepare_X_for_sklearn
from src.training.controlled_ablation import prepare_and_lock_controlled_ablation
from src.utils.paths import resolve_project_path


def run_non_refit_reproducibility_check() -> pd.DataFrame:
    """Verify non-refit prediction determinism and hash stability across key Test artifacts."""
    verify_pre_test_gate_before_test_unlock()
    split_reg = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    fb = pd.read_parquet(resolve_project_path("data/processed/feature_set_b.parquet"))
    test_merged = split_reg[split_reg["nominal_split"] == "Test"].merge(fb, on="order_id", how="left", validate="one_to_one")
    all_b_cols = [c for c in fb.columns if c != "order_id"]

    reg_df = pd.read_csv(resolve_project_path("artifacts/metrics/final_evaluation/pre_test_model_registry.csv")).set_index("Model_ID")
    check_models = [
        "dummy_prior",
        "random_forest_a_after_tuning",
        "random_forest_b_after_tuning",
        "lightgbm_a_after_tuning",
        "exp02_ablation_rf_b1",
        "exp02_ablation_rf_b2",
    ]
    rows = []
    for mid in check_models:
        r = reg_df.loc[mid]
        fs = "A" if str(r["Feature_Set"]) in ("A", "A_B_INVARIANT") else str(r["Feature_Set"])
        cols = get_feature_columns_for_set(all_b_cols, fs)
        X_in = prepare_X_for_sklearn(test_merged[all_b_cols], cols)
        pipe = joblib.load(resolve_project_path(r["Pipeline_Path"]))
        s1 = extract_positive_proba(pipe, X_in, positive_label=1)
        s2 = extract_positive_proba(pipe, X_in, positive_label=1)
        frozen = pd.read_parquet(resolve_project_path(f"artifacts/predictions/final_evaluation/{mid}_test_predictions.parquet"))
        diff_replay = float(np.max(np.abs(s1 - s2)))
        diff_frozen = float(np.max(np.abs(s1 - frozen["Y_Score"].to_numpy())))
        sha_ok = compute_sha256(resolve_project_path(r["Pipeline_Path"])) == str(r["Pipeline_SHA256"])
        rows.append(
            {
                "Model_ID": mid,
                "Pipeline_SHA256_Match": sha_ok,
                "Replay_Max_Abs_Diff": diff_replay,
                "Frozen_Max_Abs_Diff": diff_frozen,
                "Status": "PASS" if (sha_ok and diff_replay < 1e-12 and diff_frozen < 1e-12) else "FAIL",
            }
        )
    out_df = pd.DataFrame(rows)
    out_df.to_csv(resolve_project_path("artifacts/metrics/final_evaluation/final_evaluation_reproducibility.csv"), index=False, encoding="utf-8")
    if not (out_df["Status"] == "PASS").all():
        raise RuntimeError("Final evaluation reproducibility check failed")
    return out_df


def run_stage(stage: str) -> None:
    if stage in ("preflight", "all_pre_test"):
        run_pre_test_preflight(execute_pytest=True)
    if stage in ("lock-main-model", "all_pre_test"):
        write_main_model_selection_decision()
        lock_and_package_main_model()
    if stage in ("prepare-ablation", "all_pre_test"):
        abl = prepare_and_lock_controlled_ablation()
        write_exp02_and_task09_pre_test_docs(abl)
    if stage in ("lock-experiment", "all_pre_test"):
        build_pre_test_registry_and_manifest()
    if stage in ("evaluate-test", "all_post_lock"):
        verify_pre_test_gate_before_test_unlock()
        run_stage_a_frozen_test_predictions()
        run_stage_b_attach_target_and_export_frozen()
        run_final_test_evaluation()
        run_generalization_and_drift_analysis()
        generate_final_evaluation_figures()
    if stage in ("package-main-model", "all_post_lock"):
        run_inference_package_verification()
    if stage in ("verify", "all_post_lock"):
        run_non_refit_reproducibility_check()


def main() -> None:
    parser = argparse.ArgumentParser(description="TASK 08 Final Model Selection, Pre-Test Lock & Test Evaluation")
    parser.add_argument(
        "--stage",
        choices=["preflight", "lock-main-model", "prepare-ablation", "lock-experiment", "evaluate-test", "package-main-model", "verify", "all_post_lock"],
        required=True,
    )
    args = parser.parse_args()
    run_stage(args.stage)


if __name__ == "__main__":
    main()
