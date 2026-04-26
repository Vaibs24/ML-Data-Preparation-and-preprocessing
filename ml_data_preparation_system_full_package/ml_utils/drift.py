import pandas as pd
from typing import Dict, Any, List
from scipy.stats import ks_2samp

def detect_schema_drift(train_df: pd.DataFrame, test_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Detects dropped columns, new columns, or datatype changes between train and test sets.
    """
    train_cols = set(train_df.columns)
    test_cols = set(test_df.columns)
    
    missing_in_test = list(train_cols - test_cols)
    new_in_test = list(test_cols - train_cols)
    
    type_mismatches = []
    common_cols = train_cols.intersection(test_cols)
    for col in common_cols:
        if train_df[col].dtype != test_df[col].dtype:
            type_mismatches.append({
                "column": col,
                "train_type": str(train_df[col].dtype),
                "test_type": str(test_df[col].dtype)
            })
            
    is_drifted = len(missing_in_test) > 0 or len(new_in_test) > 0 or len(type_mismatches) > 0
    
    return {
        "schema_drift_detected": is_drifted,
        "missing_in_test": missing_in_test,
        "new_in_test": new_in_test,
        "type_mismatches": type_mismatches
    }

def detect_distributional_drift(train_df: pd.DataFrame, test_df: pd.DataFrame, columns: List[str] = None, p_value_threshold: float = 0.05) -> Dict[str, Any]:
    """
    Detects numerical drift using the Kolmogorov-Smirnov test (ks_2samp).
    Returns columns that have significantly drifted distributions.
    """
    cols = columns if columns else train_df.select_dtypes(include=['number']).columns
    common_cols = [c for c in cols if c in test_df.columns]
    
    drifted_columns = []
    for col in common_cols:
         train_data = train_df[col].dropna()
         test_data = test_df[col].dropna()
         
         if len(train_data) > 0 and len(test_data) > 0:
              stat, p_value = ks_2samp(train_data, test_data)
              if p_value < p_value_threshold:
                   drifted_columns.append({
                        "column": col,
                        "p_value": round(p_value, 5),
                        "ks_statistic": round(stat, 4),
                        "drifted": True
                   })
                   
    return {
         "drift_detected": len(drifted_columns) > 0,
         "drifted_columns_count": len(drifted_columns),
         "details": drifted_columns
    }
