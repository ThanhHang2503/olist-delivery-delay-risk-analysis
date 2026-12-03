"""Leakage-free Sklearn Preprocessing Builders (TASK 05.12-05.15)."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.preprocessing.feature_schema import split_feature_roles


def build_preprocessor(
    feature_cols: list[str],
    model_family: str = "TREE_PREPROCESSOR",
) -> ColumnTransformer:
    """Construct an unfitted leakage-free ColumnTransformer for LINEAR, TREE, or DUMMY families."""
    family = model_family.upper()
    roles = split_feature_roles(feature_cols)

    if family == "DUMMY_PREPROCESSOR":
        # Minimal deterministic transformer preserving sample count without exposing metadata/target
        keep_cols = roles["num_passthrough"][:1] if roles["num_passthrough"] else feature_cols[:1]
        return ColumnTransformer(
            transformers=[("dummy_pass", SimpleImputer(strategy="median", keep_empty_features=True), keep_cols)],
            remainder="drop",
            sparse_threshold=0.0,
        )

    if family == "LINEAR_PREPROCESSOR":
        num_scale_pipe = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="median", keep_empty_features=True)),
                ("scaler", StandardScaler(with_mean=False)),
            ]
        )
    elif family == "TREE_PREPROCESSOR":
        num_scale_pipe = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="median", keep_empty_features=True)),
            ]
        )
    else:
        raise ValueError(f"Unsupported model_family for build_preprocessor: {model_family}")

    num_pass_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median", keep_empty_features=True)),
        ]
    )
    cat_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="constant", fill_value="__MISSING__", keep_empty_features=True)),
            ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=True, dtype=np.float64)),
        ]
    )

    transformers: list[tuple[str, Any, list[str]]] = []
    if roles["num_scale"]:
        transformers.append(("num_scale", num_scale_pipe, roles["num_scale"]))
    if roles["num_passthrough"]:
        transformers.append(("num_pass", num_pass_pipe, roles["num_passthrough"]))
    if roles["categorical"]:
        transformers.append(("cat", cat_pipe, roles["categorical"]))

    return ColumnTransformer(
        transformers=transformers,
        remainder="drop",
        sparse_threshold=0.8,
        verbose_feature_names_out=True,
    )
