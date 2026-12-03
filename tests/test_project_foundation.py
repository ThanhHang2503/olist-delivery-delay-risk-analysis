"""Foundation test suite for TASK 00 verification."""

from __future__ import annotations

import importlib
import subprocess
import sys
from pathlib import Path

import pytest

from main import REQUIRED_DIRECTORIES, REQUIRED_PACKAGES, check_environment
from src.utils.config_loader import load_all_configs
from src.utils.paths import get_project_root, resolve_project_path


def test_project_root_and_path_resolution() -> None:
    """Verify dynamic pathlib resolution points to the project root."""
    root = get_project_root()
    assert root.is_dir()
    assert root.name == "olist-delivery-delay-risk-analysis"
    assert resolve_project_path("configs/project_config.yaml") == (
        root / "configs" / "project_config.yaml"
    ).resolve()


def test_required_project_structure() -> None:
    """Verify all required directories and foundational files exist."""
    for rel_dir in REQUIRED_DIRECTORIES:
        assert resolve_project_path(rel_dir).is_dir(), f"Missing directory: {rel_dir}"

    required_files = [
        ".gitignore",
        "README.md",
        "main.py",
        "requirements.txt",
        "configs/project_config.yaml",
        "configs/experiment_config.yaml",
        "configs/model_config.yaml",
        "doc/requirements/PROJECT_REQUIREMENTS_V1.1.md",
        "doc/requirements/REQUIREMENTS_TRACEABILITY_MATRIX.csv",
        "doc/requirements/WORKING_RULES.md",
        "doc/requirements/PROJECT_ROADMAP.md",
        "doc/requirements/PROJECT_STATUS.csv",
        "doc/logs/AI_USE_LOG.csv",
        "doc/logs/CONTRIBUTION_LOG.csv",
        "doc/logs/DECISION_LOG.md",
    ]
    for rel_file in required_files:
        assert resolve_project_path(rel_file).is_file(), f"Missing file: {rel_file}"


def test_config_validation() -> None:
    """Validate central YAML configuration constraints for TASK 00."""
    configs = load_all_configs()
    project_cfg = configs["project"]
    exp_cfg = configs["experiment"]
    model_cfg = configs["model"]

    # Target rules
    assert project_cfg["dataset"]["observation_unit"] == "order_id"
    assert project_cfg["target"]["positive_class_rule"] == "review_score <= 2"
    assert project_cfg["target"]["negative_class_rule"] == "review_score > 2"
    assert project_cfg["target"]["claim_actual_return"] is False

    # Application scope
    assert project_cfg["application"]["framework"] == "streamlit"
    assert project_cfg["application"]["language"] == "Vietnamese"
    assert project_cfg["application"]["num_main_pages"] == 4
    assert len(project_cfg["application"]["main_pages"]) == 4
    assert len(project_cfg["application"]["dashboard_tabs"]) == 7
    assert project_cfg["application"]["use_power_bi"] is False
    assert project_cfg["application"]["use_llm_or_chatbot_for_insights"] is False

    # Experimental split & leakage control
    split_cfg = exp_cfg["experiment"]["split"]
    assert split_cfg["method"] == "temporal"
    assert split_cfg["time_column"] in ("order_purchase_timestamp", "prediction_timestamp")
    assert split_cfg["shuffle"] is False
    assert exp_cfg["experiment"]["random_seed"] == 42
    assert split_cfg["use_test_for_tuning"] is False
    assert split_cfg["use_test_for_model_selection"] is False
    total_ratio = split_cfg["train_ratio"] + split_cfg["validation_ratio"] + split_cfg["test_ratio"]
    assert total_ratio == pytest.approx(1.0)

    # Unresolved experimental placeholders must remain null
    unresolved = exp_cfg["unresolved_until_experiments"]
    for key in [
        "best_model",
        "best_hyperparameters",
        "optimal_threshold",
        "final_feature_list",
        "experimental_results",
    ]:
        assert unresolved[key] is None

    # Models list (1 baseline + 4 candidates) and no pre-selected winner
    baseline_ids = [m["id"] for m in model_cfg["models"]["baseline"]]
    candidate_ids = [m["id"] for m in model_cfg["models"]["candidates"]]
    assert baseline_ids == ["dummy_classifier"]
    assert candidate_ids == [
        "logistic_regression",
        "decision_tree",
        "random_forest",
        "lightgbm",
    ]
    if project_cfg["project"]["status"].startswith(("TASK_00", "TASK_01", "TASK_02", "TASK_03", "TASK_04", "TASK_05", "TASK_06", "TASK_07")):
        assert model_cfg["selection"]["selected_main_model"] is None
    else:
        assert model_cfg["selection"]["selected_main_model"] == "random_forest_a_after_tuning"


@pytest.mark.parametrize("pkg_name,import_name", REQUIRED_PACKAGES)
def test_dependency_imports(pkg_name: str, import_name: str) -> None:
    """Verify every required dependency imports cleanly from .venv."""
    module = importlib.import_module(import_name)
    assert module is not None, f"Failed to import {pkg_name} ({import_name})"


def test_main_entrypoint_and_venv() -> None:
    """Verify main.py runs in the project .venv and reports zero errors."""
    report = check_environment()
    assert report["in_venv"] is True
    assert report["venv_matches_project"] is True
    assert report["missing_directories"] == []
    assert report["failed_imports"] == []
    assert Path(sys.prefix).resolve() == (get_project_root() / ".venv").resolve()

    proc = subprocess.run(
        [sys.executable, str(resolve_project_path("main.py"))],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert "FOUNDATION READY (TASK 00)" in proc.stdout
