import pandas as pd
from typing import Dict, Any, Callable

def validate_cross_column_rule(df: pd.DataFrame, rule_name: str, rule_func: Callable[[pd.DataFrame], pd.Series]) -> Dict[str, Any]:
    """
    Validates a business rule requiring cross-column logic.
    rule_func should return a boolean Series where True indicates a VIOLATION.
    
    Example rule_func: lambda d: d['discount'] > d['price']
    """
    violations_mask = rule_func(df)
    
    # Handle NaNs gracefully by treating them as non-violations (or adjust based on logic)
    violations_mask = violations_mask.fillna(False)
    violation_count = violations_mask.sum()
    
    return {
        "rule_name": rule_name,
        "is_valid": violation_count == 0,
        "violation_count": int(violation_count),
        "violation_percentage": round((violation_count / len(df)) * 100, 2) if len(df) > 0 else 0
    }
