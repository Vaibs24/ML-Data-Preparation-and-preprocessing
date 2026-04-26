"""Top-level convenience facade for ad-hoc ML data preparation workflows.

This package re-exports stable utilities from ``ml_utils`` and ``automation``
without removing legacy import paths.
"""

from ml_data_prep.ad_hoc import quick_clean_report, quick_engine_scan
from ml_data_prep.config import CleaningConfig, load_cleaning_config
from ml_utils import (
    clean_raw_data,
    dataset_health_score,
    display_type_inference_report,
    generate_cleaning_recommendations,
    infer_column_types,
    ingest_dataset,
    profile_dataset,
    resolve_type_overrides,
    run_data_preparation,
)

__all__ = [
    "CleaningConfig",
    "load_cleaning_config",
    "quick_clean_report",
    "quick_engine_scan",
    "ingest_dataset",
    "infer_column_types",
    "display_type_inference_report",
    "resolve_type_overrides",
    "clean_raw_data",
    "profile_dataset",
    "generate_cleaning_recommendations",
    "dataset_health_score",
    "run_data_preparation",
]

