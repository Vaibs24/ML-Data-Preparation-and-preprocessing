"""Configuration helpers for repeatable ad-hoc cleaning runs."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Optional


@dataclass(frozen=True)
class CleaningConfig:
    """User-configurable options for ad-hoc cleaning helpers.

    Attributes:
        type_overrides: Semantic type overrides keyed by column name.
        return_intermediate: Whether to include raw/ingested objects in output.
        target_column: Optional target column for leakage checks in engine scan.
        enable_health_report_text: Whether to render text health report in helper.
    """

    type_overrides: Dict[str, str] = field(default_factory=dict)
    return_intermediate: bool = True
    target_column: Optional[str] = None
    enable_health_report_text: bool = True


def load_cleaning_config(path: str) -> CleaningConfig:
    """Load a ``CleaningConfig`` from YAML.

    Args:
        path: Path to YAML config file.

    Returns:
        Parsed ``CleaningConfig`` instance.

    Raises:
        FileNotFoundError: If config path does not exist.
        RuntimeError: If PyYAML is not installed.
    """
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    try:
        import yaml  # type: ignore
    except Exception as exc:
        raise RuntimeError(
            "PyYAML is required to load YAML config files. Install with `pip install pyyaml`."
        ) from exc

    with config_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    return CleaningConfig(
        type_overrides={str(k): str(v) for k, v in (data.get("type_overrides") or {}).items()},
        return_intermediate=bool(data.get("return_intermediate", True)),
        target_column=data.get("target_column"),
        enable_health_report_text=bool(data.get("enable_health_report_text", True)),
    )

