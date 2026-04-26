import pandas as pd
from typing import Any, Dict, Optional

from ml_utils.data_preparation import dataset_health_score as _dataset_health_score


def dataset_health_score(
    df: pd.DataFrame,
    type_report: Optional[pd.DataFrame] = None,
    profile_report: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Backward-compatible wrapper around the production health scoring engine.
    """
    report = _dataset_health_score(df, type_report=type_report, profile_report=profile_report)
    return {
        "Total_Score_100": report["score"],
        "Level": report["quality"],
        "Dimensions": report["components"],
        "score": report["score"],
        "quality": report["quality"],
        "components": report["components"],
    }
