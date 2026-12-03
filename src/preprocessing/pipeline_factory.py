"""Unfitted Model Pipeline Factory for TASK 05–09 (STRICTLY NO FITTING IN TASK 05)."""

from __future__ import annotations

from typing import Any

from lightgbm import LGBMClassifier
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

from src.preprocessing.feature_schema import get_feature_columns_for_set
from src.preprocessing.model_preprocessing import build_preprocessor
from src.utils.config_loader import load_yaml_config


MODEL_FAMILY_MAP = {
    "dummy_classifier": "DUMMY_PREPROCESSOR",
    "dummy_prior": "DUMMY_PREPROCESSOR",
    "logistic_regression": "LINEAR_PREPROCESSOR",
    "decision_tree": "TREE_PREPROCESSOR",
    "random_forest": "TREE_PREPROCESSOR",
    "lightgbm": "TREE_PREPROCESSOR",
}

MODEL_ALIAS_MAP = {
    "dummy_prior": "dummy_classifier",
}


def instantiate_estimator(model_name: str, model_cfg: dict[str, Any] | None = None, **overrides: Any) -> Any:
    """Return an UNFIT estimator configured from model_config.yaml + seed=42."""
    cfg = model_cfg or load_yaml_config("configs/model_config.yaml")
    entries = cfg["models"]["baseline"] + cfg["models"]["candidates"]
    lookup = {e["id"]: e for e in entries}
    canonical_name = MODEL_ALIAS_MAP.get(model_name, model_name)
    if canonical_name not in lookup:
        raise ValueError(f"Unknown model_name: {model_name}")

    params = dict(lookup[canonical_name].get("default_params", {}))
    params.update(overrides)

    if canonical_name == "dummy_classifier":
        return DummyClassifier(**params)
    if canonical_name == "logistic_regression":
        return LogisticRegression(**params)
    if canonical_name == "decision_tree":
        return DecisionTreeClassifier(**params)
    if canonical_name == "random_forest":
        return RandomForestClassifier(**params)
    if canonical_name == "lightgbm":
        return LGBMClassifier(**params)
    raise ValueError(f"Unsupported model_name: {model_name}")


def build_model_pipeline(
    model_name: str,
    feature_set: str,
    all_b_cols: list[str],
    model_cfg: dict[str, Any] | None = None,
    **estimator_overrides: Any,
) -> Pipeline:
    """Create an UNFIT sklearn Pipeline(preprocessor, classifier) for fair comparison."""
    fcols = get_feature_columns_for_set(all_b_cols, feature_set)
    prep_family = MODEL_FAMILY_MAP[model_name]
    preprocessor = build_preprocessor(fcols, model_family=prep_family)
    estimator = instantiate_estimator(model_name, model_cfg=model_cfg, **estimator_overrides)
    return Pipeline(steps=[("preprocessor", preprocessor), ("classifier", estimator)])
