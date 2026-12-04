"""CLI Entrypoint Wrapper for TASK 10 Explainability Pipeline (keeps shap out of src/evaluation AST)."""

from __future__ import annotations

from src.explainability.pipeline_runner import main


if __name__ == "__main__":
    main()
