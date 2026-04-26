import pandas as pd
from typing import Dict, Any, List
from ml_utils.logging_utils import prep_logger

def duplicate_report(df: pd.DataFrame, subset: List[str] = None) -> Dict[str, Any]:
    """
    Reports the number of exact duplicate rows or duplicates based on a subset of columns.
    """
    total_rows = len(df)
    duplicates_mask = df.duplicated(subset=subset, keep=False) # mark all duplicates
    total_duplicates = duplicates_mask.sum()
    unique_duplicated_rows = df.duplicated(subset=subset, keep='first').sum() # rows to drop
    
    return {
        "total_rows": total_rows,
        "rows_involved_in_duplicates": int(total_duplicates),
        "exact_duplicates_to_drop": int(unique_duplicated_rows),
        "duplicate_percentage": round((unique_duplicated_rows / total_rows) * 100, 2) if total_rows > 0 else 0
    }

def drop_duplicates(df: pd.DataFrame, subset: List[str] = None, keep: str = 'first') -> pd.DataFrame:
    """
    Drops duplicate rows and logs the action.
    """
    df_out = df.copy()
    duplicates_to_drop = df_out.duplicated(subset=subset, keep=keep).sum()
    
    if duplicates_to_drop > 0:
        df_out = df_out.drop_duplicates(subset=subset, keep=keep)
        prep_logger.log_rows_dropped(f"Duplicate rows (subset={subset})", duplicates_to_drop, len(df))
        
    return df_out
