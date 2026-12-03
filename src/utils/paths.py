"""Path management utilities using pathlib without hardcoded machine paths."""

from pathlib import Path


def get_project_root() -> Path:
    """Return the root directory of the project resolved dynamically."""
    return Path(__file__).resolve().parents[2]


def resolve_project_path(relative_path: str | Path) -> Path:
    """Resolve a path relative to the project root."""
    candidate = Path(relative_path)
    if candidate.is_absolute():
        return candidate
    return (get_project_root() / candidate).resolve()
