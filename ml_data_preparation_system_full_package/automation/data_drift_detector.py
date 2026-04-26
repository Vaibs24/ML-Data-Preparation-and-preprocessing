"""Automation wrapper for schema and distribution drift reporting."""

from __future__ import annotations

import pandas as pd

from ml_utils import drift

class DataDriftDetector:
    """Analyze schema and numerical drift between train and inference data."""
    
    def __init__(self, p_value_threshold: float = 0.05) -> None:
        """Initialize detector.

        Args:
            p_value_threshold: KS-test significance threshold for drift flagging.
        """
        self.p_value_threshold = p_value_threshold
        
    def generate_report(self, train_df: pd.DataFrame, test_df: pd.DataFrame) -> str:
        """Generate a human-readable drift report.

        Args:
            train_df: Baseline training/reference DataFrame.
            test_df: Current/inference DataFrame to compare.

        Returns:
            Multi-line text report summarizing schema and numeric drift.
        """
        lines = []
        lines.append("="*50)
        lines.append("        DATA DRIFT ANALYSIS REPORT")
        lines.append("="*50)
        
        # Schema Drift
        lines.append("\n[1] SCHEMA DRIFT")
        schema_drift = drift.detect_schema_drift(train_df, test_df)
        if not schema_drift['schema_drift_detected']:
             lines.append("  PASS: No schema drift detected.")
        else:
             lines.append("  FAIL: Schema drift detected!")
             if schema_drift['missing_in_test']:
                  lines.append(f"    - Missing columns in test: {schema_drift['missing_in_test']}")
             if schema_drift['new_in_test']:
                  lines.append(f"    - Unexpected new columns in test: {schema_drift['new_in_test']}")
             if schema_drift['type_mismatches']:
                  lines.append("    - Type mismatches:")
                  for t in schema_drift['type_mismatches']:
                       lines.append(f"       * {t['column']} (Train: {t['train_type']} | Test: {t['test_type']})")
                       
        # Distributional Drift
        lines.append("\n[2] DISTRIBUTIONAL DRIFT (Numerical)")
        dist_drift = drift.detect_distributional_drift(train_df, test_df, p_value_threshold=self.p_value_threshold)
        
        if not dist_drift['drift_detected']:
             lines.append("  PASS: No significant numerical distribution changes.")
        else:
             lines.append(f"  WARNING: {dist_drift['drifted_columns_count']} columns show statistical distributional drift.")
             for d in dist_drift['details']:
                  lines.append(f"    - {d['column']}: KS-Stat = {d['ks_statistic']:.3f}, p-value = {d['p_value']:.4f}")
                  
        lines.append("="*50)
        return "\n".join(lines)
