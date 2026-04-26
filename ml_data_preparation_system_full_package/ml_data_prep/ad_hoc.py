"""Ad-hoc convenience entry points built on top of existing modules."""

from __future__ import annotations

from typing import Any, Dict, Optional

import pandas as pd

from automation.data_health_report import generate_health_report_text
from automation.dataset_intelligence_engine import DatasetIntelligenceEngine
from ml_data_prep.config import CleaningConfig
from ml_utils import run_data_preparation


def quick_clean_report(df: pd.DataFrame, config: Optional[CleaningConfig] = None) -> Dict[str, Any]:
    """Run end-to-end cleaning with optional config defaults.

    This helper keeps the existing non-pipeline ad-hoc style while reducing
    repetitive notebook boilerplate.

    Args:
        df: Input DataFrame.
        config: Optional ``CleaningConfig``. If omitted, defaults are used.

    Returns:
        Dictionary from ``run_data_preparation`` and optionally ``health_report_text``.
    """
    cfg = config or CleaningConfig()
    output = run_data_preparation(
        df,
        type_overrides=cfg.type_overrides,
        return_intermediate=cfg.return_intermediate,
    )

    if cfg.enable_health_report_text:
        output["health_report_text"] = generate_health_report_text(
            {
                "Health_Score": {
                    "Total_Score_100": output["health_score"]["score"],
                    "Level": output["health_score"]["quality"],
                },
                "Summary": {
                    "num_rows": int(output["cleaned_df"].shape[0]),
                    "num_columns": int(output["cleaned_df"].shape[1]),
                    "memory_usage_mb": output["profile_report"]["memory_usage_mb"],
                },
                "Missing": {"columns": []},
                "Duplicates": {"exact_duplicates_to_drop": output["profile_report"]["duplicate_rows"]},
                "Recommendations": output["recommendation_report"].to_dict(orient="records"),
            }
        )

    return output


def quick_engine_scan(df: pd.DataFrame, config: Optional[CleaningConfig] = None) -> Dict[str, Any]:
    """Run ``DatasetIntelligenceEngine`` scan with config defaults.

    Args:
        df: Input DataFrame.
        config: Optional ``CleaningConfig``.

    Returns:
        Engine scan dictionary.
    """
    cfg = config or CleaningConfig()
    engine = DatasetIntelligenceEngine(target_col=cfg.target_column)
    return engine.scan(df, type_overrides=cfg.type_overrides)

