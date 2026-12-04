"""Central Configuration & Locked Main Model Constants Loader for TASK 10."""

from __future__ import annotations

import json
from typing import Any

import joblib

from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def load_task10_configs() -> dict[str, Any]:
    """Load all TASK 10 YAML configs and Main Model lock JSONs."""
    return {
        "project": load_yaml_config("configs/project_config.yaml")["project"],
        "explainability": load_yaml_config("configs/explainability_config.yaml")["explainability"],
        "shap": load_yaml_config("configs/shap_config.yaml")["shap"],
        "permutation": load_yaml_config("configs/permutation_config.yaml")["permutation_importance"],
        "business": load_yaml_config("configs/business_insight_config.yaml")["business_insights"],
        "handoff": load_yaml_config("configs/dashboard_handoff_config.yaml")["dashboard_handoff"],
        "main_lock": json.loads(resolve_project_path("models/main_model/main_model_lock.json").read_text(encoding="utf-8")),
        "feature_schema": json.loads(resolve_project_path("models/main_model/feature_schema.json").read_text(encoding="utf-8")),
        "threshold_config": json.loads(resolve_project_path("models/main_model/threshold_config.json").read_text(encoding="utf-8")),
    }


def load_locked_main_pipeline():
    """Load immutable fitted Main Model pipeline from models/main_model/main_model.joblib."""
    return joblib.load(resolve_project_path("models/main_model/main_model.joblib"))
