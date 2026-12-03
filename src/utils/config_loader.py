"""YAML configuration loading and validation utilities."""

from pathlib import Path
from typing import Any

import yaml

from src.utils.paths import resolve_project_path

DEFAULT_CONFIG_FILES = {
    "project": "configs/project_config.yaml",
    "experiment": "configs/experiment_config.yaml",
    "model": "configs/model_config.yaml",
}


def load_yaml_config(config_path: str | Path) -> dict[str, Any]:
    """Load a YAML configuration file and return its dictionary content."""
    resolved_path = resolve_project_path(config_path)
    if not resolved_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {resolved_path}")

    with resolved_path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)

    if not isinstance(data, dict):
        raise ValueError(f"Configuration file must deserialize to a mapping: {resolved_path}")
    return data


def load_all_configs() -> dict[str, dict[str, Any]]:
    """Load all central configuration files defined for the project."""
    return {
        name: load_yaml_config(path)
        for name, path in DEFAULT_CONFIG_FILES.items()
    }
