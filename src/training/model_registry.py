"""Unfitted Model Registry, Search Spaces, Resource Budget & Experiment Registry (TASK 05.18 & 05.23)."""

from __future__ import annotations

import math
from typing import Any

import pandas as pd

from src.preprocessing.pipeline_factory import (
    MODEL_FAMILY_MAP,
    build_model_pipeline,
    instantiate_estimator,
)
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def build_model(model_name: str, model_cfg: dict[str, Any] | None = None, **overrides: Any) -> Any:
    """Instantiate an UNFIT estimator from the central model registry."""
    return instantiate_estimator(model_name, model_cfg=model_cfg, **overrides)


def list_registered_models() -> list[str]:
    """List supported model factory identifiers across baseline and candidates."""
    return ["dummy_prior", "dummy_classifier", "logistic_regression", "decision_tree", "random_forest", "lightgbm"]


def build_model_and_experiment_registries(
    all_b_cols: list[str],
    n_folds: int = 5,
) -> dict[str, pd.DataFrame]:
    """Instantiate unfitted model pipelines (ZERO .fit()), compute CPU resource budget, and populate registries."""
    cfg = load_yaml_config("configs/model_config.yaml")
    meta_dir = resolve_project_path("data/metadata")
    tbl_dir = resolve_project_path("artifacts/tables/experimental_setup")
    meta_dir.mkdir(parents=True, exist_ok=True)
    tbl_dir.mkdir(parents=True, exist_ok=True)

    entries = cfg["models"]["baseline"] + cfg["models"]["candidates"]
    budget_cfg = cfg["resource_budget"]

    model_rows = []
    space_rows = []
    budget_rows = []
    exp_reg_rows = []

    for entry in entries:
        mid = entry["id"]
        role = entry["role"]
        fam = MODEL_FAMILY_MAP[mid]

        # Validate instantiation on both Feature Set A and B without fitting
        pipe_a = build_model_pipeline(mid, "A", all_b_cols, model_cfg=cfg)
        pipe_b = build_model_pipeline(mid, "B", all_b_cols, model_cfg=cfg)
        assert not hasattr(pipe_b.named_steps["classifier"], "classes_"), f"{mid} must remain UNFIT in TASK 05"

        model_rows.append(
            {
                "Model_ID": mid,
                "Display_Name": entry["display_name"],
                "Role": role,
                "Library": entry["library"],
                "Class_Name": entry["class_name"],
                "Preprocessor_Family": fam,
                "Target_Task": "TASK_06" if role == "baseline" else "TASK_07",
                "Instantiated_Unfitted_Verified": True,
                "Random_Seed": entry.get("default_params", {}).get("random_state", 42),
                "Status": "READY_UNFITTED",
            }
        )

        # Search space expansion
        sp = entry.get("search_space", {})
        total_combos = 1
        for param_name, vals in sp.items():
            total_combos *= len(vals)
            space_rows.append(
                {
                    "Model_ID": mid,
                    "Parameter": param_name,
                    "Candidate_Values": str(vals),
                    "Cardinality": len(vals),
                    "Note": "Proposed space ONLY — no best value selected in TASK 05",
                }
            )

        planned_evals = min(total_combos, 24) if role != "baseline" and total_combos > 24 else total_combos
        search_method = (
            "Single Baseline Fit (prior/most_frequent)"
            if role == "baseline"
            else ("GridSearch (Exhaustive)" if total_combos <= 24 else "Bounded RandomizedSearch (n_iter=24)")
        )
        n_fits = 1 if role == "baseline" else planned_evals * n_folds + 1
        est_n_jobs = entry.get("default_params", {}).get("n_jobs", 1)
        search_n_jobs = 1 if est_n_jobs > 1 else min(4, int(budget_cfg["max_recommended_n_jobs"]))

        budget_rows.append(
            {
                "Model_ID": mid,
                "Total_Grid_Combinations": total_combos,
                "Planned_Evaluated_Configs": planned_evals,
                "CV_Folds": 0 if role == "baseline" else n_folds,
                "Total_Planned_Fits_Per_Set": n_fits,
                "Search_Strategy": search_method,
                "Estimator_n_jobs": est_n_jobs,
                "Search_Outer_n_jobs": search_n_jobs,
                "Oversubscription_Risk": "NONE (max effective threads <= 4)",
            }
        )

        # Planned experiments in experiment_registry.csv
        target_task = "TASK_06" if role == "baseline" else "TASK_07"
        for fs_code in ["A", "B"]:
            exp_reg_rows.append(
                {
                    "Experiment_ID": f"EXP_{target_task}_{mid.upper()}_SET_{fs_code}",
                    "Task_ID": target_task,
                    "Model_Name": entry["display_name"],
                    "Feature_Set": f"Feature_Set_{fs_code}",
                    "Dataset_Version": "Olist_v2_FE_v1",
                    "Split_Version": "SPLIT_T1_V1",
                    "CV_Version": "NONE" if role == "baseline" else "EXPANDING_5FOLD_V1",
                    "Preprocessing_Version": fam,
                    "Hyperparameter_Config": search_method,
                    "Metric_Config": "AP_PRIMARY (Recall+, F1+, ROC-AUC, Brier)",
                    "Threshold_Protocol": "CANDIDATE_ON_VAL_LOCK_TASK08",
                    "Random_Seed": 42,
                    "Status": "READY" if target_task == "TASK_06" else "PLANNED",
                    "Evidence": f"configs/model_config.yaml#{mid}",
                }
            )

    # Add EXP-PROP-02 Ablation A/B1/B2/B3 planned rows
    for abl in ["A", "B1", "B2", "B3"]:
        exp_reg_rows.append(
            {
                "Experiment_ID": f"EXP_PROP_02_ABLATION_{abl}",
                "Task_ID": "TASK_09",
                "Model_Name": "Main_Model_Candidate_Locked_In_TASK08",
                "Feature_Set": f"Ablation_{abl}",
                "Dataset_Version": "Olist_v2_FE_v1",
                "Split_Version": "SPLIT_T1_V1",
                "CV_Version": "EXPANDING_5FOLD_V1",
                "Preprocessing_Version": "MATCHING_MAIN_MODEL",
                "Hyperparameter_Config": "Controlled Ablation + Fair Tuned Comparison",
                "Metric_Config": "AP_PRIMARY (Delta_AP >= 0.005, Paired Bootstrap CI 95%)",
                "Threshold_Protocol": "FROZEN_OR_VAL_MATCHED_PROTOCOL",
                "Random_Seed": 42,
                "Status": "PLANNED",
                "Evidence": "doc/experiments/EXP_02_HISTORICAL_FEATURES_PROTOCOL.md",
            }
        )

    m_df = pd.DataFrame(model_rows)
    s_df = pd.DataFrame(space_rows)
    b_df = pd.DataFrame(budget_rows)
    e_df = pd.DataFrame(exp_reg_rows)

    m_df.to_csv(tbl_dir / "model_configuration_registry.csv", index=False, encoding="utf-8")
    s_df.to_csv(tbl_dir / "hyperparameter_search_space.csv", index=False, encoding="utf-8")
    b_df.to_csv(tbl_dir / "experiment_budget_estimation.csv", index=False, encoding="utf-8")
    e_df.to_csv(meta_dir / "experiment_registry.csv", index=False, encoding="utf-8")

    return {
        "model_config_registry": m_df,
        "search_space": s_df,
        "budget_estimation": b_df,
        "experiment_registry": e_df,
    }
