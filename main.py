"""Minimal entry point for TASK 00 environment and configuration verification.

This module strictly verifies project foundation readiness without loading datasets,
running EDA, preprocessing, training models, predicting, or generating metrics.
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

from src.utils.config_loader import load_all_configs
from src.utils.paths import get_project_root, resolve_project_path

REQUIRED_PACKAGES = [
    ("pandas", "pandas"),
    ("numpy", "numpy"),
    ("scipy", "scipy"),
    ("scikit-learn", "sklearn"),
    ("lightgbm", "lightgbm"),
    ("joblib", "joblib"),
    ("matplotlib", "matplotlib"),
    ("seaborn", "seaborn"),
    ("plotly", "plotly"),
    ("shap", "shap"),
    ("streamlit", "streamlit"),
    ("jupyter", "jupyter"),
    ("ipykernel", "ipykernel"),
    ("pyyaml", "yaml"),
    ("pyarrow", "pyarrow"),
    ("openpyxl", "openpyxl"),
    ("pytest", "pytest"),
    ("psutil", "psutil"),
    ("tqdm", "tqdm"),
]

REQUIRED_DIRECTORIES = [
    "data/raw_data",
    "data/interim",
    "data/processed",
    "data/metadata",
    "src/data_ingestion",
    "src/preprocessing",
    "src/eda",
    "src/feature_engineering",
    "src/training",
    "src/evaluation",
    "src/business_analysis",
    "src/explainability",
    "src/inference",
    "src/utils",
    "app/pages",
    "app/components",
    "app/utils",
    "models/baseline",
    "models/trained",
    "models/main_model",
    "artifacts/metrics",
    "artifacts/predictions",
    "artifacts/tuning",
    "artifacts/figures",
    "artifacts/tables",
    "artifacts/error_analysis",
    "artifacts/sensitivity",
    "artifacts/explainability",
    "artifacts/business_insights",
    "configs",
    "notebooks",
    "tests",
    "doc/requirements",
    "doc/task_reports/TASK_00",
    "doc/references",
    "doc/logs",
    "submission",
]


def check_environment() -> dict[str, Any]:
    """Run foundational checks on paths, venv, configs, directories, and imports."""
    project_root = get_project_root()
    in_venv = sys.prefix != sys.base_prefix
    expected_venv = (project_root / ".venv").resolve()
    venv_active_match = Path(sys.prefix).resolve() == expected_venv

    missing_dirs = [
        rel_dir for rel_dir in REQUIRED_DIRECTORIES if not resolve_project_path(rel_dir).is_dir()
    ]

    configs = load_all_configs()
    split_cfg = configs["experiment"]["experiment"]["split"]
    split_sum = round(
        split_cfg["train_ratio"] + split_cfg["validation_ratio"] + split_cfg["test_ratio"],
        6,
    )

    import_results: dict[str, str] = {}
    failed_imports: list[str] = []
    for pkg_name, import_name in REQUIRED_PACKAGES:
        try:
            module = importlib.import_module(import_name)
            import_results[pkg_name] = getattr(module, "__version__", "installed")
        except Exception as exc:  # pragma: no cover - surfaced in report if broken
            import_results[pkg_name] = f"FAILED: {exc}"
            failed_imports.append(pkg_name)

    return {
        "project_root": str(project_root),
        "python_version": sys.version.split()[0],
        "python_executable": sys.executable,
        "in_venv": in_venv,
        "venv_matches_project": venv_active_match,
        "missing_directories": missing_dirs,
        "split_sum": split_sum,
        "import_results": import_results,
        "failed_imports": failed_imports,
        "configs_loaded": list(configs.keys()),
    }


def main() -> int:
    """CLI entry point for verifying project setup in TASK 00."""
    report = check_environment()

    print("=== OLIST PROJECT FOUNDATION CHECK (TASK 00) ===")
    print(f"Project Root     : {report['project_root']}")
    print(f"Python Version   : {report['python_version']}")
    print(f"Executable       : {report['python_executable']}")
    print(f"In VirtualEnv    : {report['in_venv']} (matches .venv: {report['venv_matches_project']})")
    print(f"Configs Loaded   : {', '.join(report['configs_loaded'])}")
    print(f"Split Ratio Sum  : {report['split_sum']}")
    print(f"Missing Dirs     : {len(report['missing_directories'])}")
    print(f"Failed Imports   : {len(report['failed_imports'])}")

    if (
        not report["in_venv"]
        or not report["venv_matches_project"]
        or report["missing_directories"]
        or report["split_sum"] != 1.0
        or report["failed_imports"]
    ):
        if report["missing_directories"]:
            print("Missing directories:", report["missing_directories"])
        if report["failed_imports"]:
            print("Failed imports:", report["failed_imports"])
        return 1

    print("Status           : FOUNDATION READY (TASK 00)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
