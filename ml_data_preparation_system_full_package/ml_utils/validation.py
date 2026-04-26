import pandas as pd
from typing import Dict, Any, List

def check_schema(df: pd.DataFrame, expected_columns: List[str]) -> Dict[str, Any]:
    """
    Validates if the dataframe contains the exact expected schema.
    """
    actual_cols = set(df.columns)
    expected_set = set(expected_columns)
    
    missing_cols = list(expected_set - actual_cols)
    unexpected_cols = list(actual_cols - expected_set)
    
    return {
        "is_valid": len(missing_cols) == 0 and len(unexpected_cols) == 0,
        "missing_columns": missing_cols,
        "unexpected_columns": unexpected_cols
    }

def check_primary_key(df: pd.DataFrame, columns: List[str]) -> Dict[str, Any]:
    """
    Validates that a column or combination of columns uniquely identifies every row.
    """
    is_unique = not df.duplicated(subset=columns).any()
    duplicates_count = df.duplicated(subset=columns).sum()
    
    return {
        "is_valid_pk": bool(is_unique),
        "primary_key_columns": columns,
        "duplicate_keys_found": int(duplicates_count)
    }

def validate_numeric_range(df: pd.DataFrame, column: str, min_val: float = None, max_val: float = None) -> Dict[str, Any]:
    """
    Validates that numeric values fall within a specific boundary.
    """
    violations = 0
    if min_val is not None:
        violations += (df[column] < min_val).sum()
    if max_val is not None:
        violations += (df[column] > max_val).sum()
        
    return {
        "column": column,
        "is_valid": violations == 0,
        "violations_count": int(violations)
    }
