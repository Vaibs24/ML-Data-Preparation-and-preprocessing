import pandas as pd
import numpy as np
from typing import Dict, Any, List

def detect_target_leakage(df: pd.DataFrame, target_col: str, correlation_threshold: float = 0.90) -> List[Dict[str, Any]]:
    """
    Detects potential target leakage by finding features perfectly or highly correlated with the target variable.
    """
    if target_col not in df.columns:
        return []
        
    num_df = df.select_dtypes(include=['number'])
    if target_col not in num_df.columns:
        # Currently only supports numeric correlation
        return []

    correlations = num_df.corrwith(num_df[target_col]).abs()
    # Drop the target itself
    correlations = correlations.drop(target_col, errors='ignore')

    leaky_cols = []
    for col, corr in correlations.items():
        if corr >= correlation_threshold:
            leaky_cols.append({
                "column": col,
                "correlation": round(corr, 4),
                "risk": "High" if corr > 0.95 else "Medium"
            })
            
    return leaky_cols

def detect_entity_overlap(train_df: pd.DataFrame, test_df: pd.DataFrame, entity_id_col: str) -> Dict[str, Any]:
    """
    Detects if IDs from the training set leak into the test set (bad if predicting on unseen entities).
    """
    train_ids = set(train_df[entity_id_col])
    test_ids = set(test_df[entity_id_col])
    
    overlap = train_ids.intersection(test_ids)
    
    return {
        "train_set_size": len(train_ids),
        "test_set_size": len(test_ids),
        "overlapping_entities": len(overlap),
        "overlap_percentage_in_test": round((len(overlap) / len(test_ids)) * 100, 2) if len(test_ids) > 0 else 0
    }
    
def detect_temporal_leakage_risk(df: pd.DataFrame, datetime_col: str, feature_cols: List[str]) -> Dict[str, Any]:
    """
    Checks if there's predictive ordering.
    A simple warning flag function.
    """
    return {
        "status": "Check recommended",
        "message": f"Ensure that features in {feature_cols} do not contain data visually/algorithmically generated after {datetime_col} for any given row."
    }
