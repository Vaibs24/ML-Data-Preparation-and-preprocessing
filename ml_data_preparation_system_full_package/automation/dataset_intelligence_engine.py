"""High-level automation layer for dataset intelligence scans."""

from __future__ import annotations

from typing import Any, Dict, Optional

import pandas as pd

from ml_utils import (
    infer_column_types,
    run_data_preparation,
)
from ml_utils import profiling, missing, outliers, duplicates, quality, leakage, types

class DatasetIntelligenceEngine:
    """Orchestrate diagnostics, cleaning recommendations, and health scoring."""
    
    def __init__(self, target_col: Optional[str] = None) -> None:
        """Initialize the engine.

        Args:
            target_col: Optional target column used for leakage checks.
        """
        self.target_col = target_col
        
    def scan(self, df: pd.DataFrame, type_overrides: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """Run full dataset scan and return compatibility-rich report.

        Args:
            df: Input DataFrame.
            type_overrides: Optional semantic type overrides keyed by column.

        Returns:
            Dictionary containing summaries, diagnostics, and full pipeline output.
        """
        pipeline_output = run_data_preparation(df, type_overrides=type_overrides, return_intermediate=True)
        cleaned_df = pipeline_output["cleaned_df"]

        report = {
            "Summary": profiling.get_dataset_summary(cleaned_df),
            "Column_Types": profiling.get_column_types(cleaned_df),
            "High_Cardinality": profiling.detect_high_cardinality(cleaned_df),
            "Memory_Optimization": profiling.memory_optimization_suggestions(cleaned_df),
            "Missing": {
                "columns": missing.get_missing_report(cleaned_df).reset_index().to_dict(orient="records"),
                "row_density": missing.get_row_missing_density(cleaned_df),
            },
            "Outliers": outliers.get_outlier_report(cleaned_df),
            "Duplicates": duplicates.duplicate_report(cleaned_df),
            "Health_Score": quality.dataset_health_score(
                cleaned_df,
                type_report=infer_column_types(cleaned_df.astype("string")),
                profile_report=pipeline_output["profile_report"],
            ),
            "Recommendations": pipeline_output["recommendation_report"].to_dict(orient="records"),
            "Pipeline": pipeline_output,
        }

        if self.target_col:
            report["Leakage"] = leakage.detect_target_leakage(cleaned_df, self.target_col)

        return report
