import pandas as pd
from typing import List
from ml_utils.logging_utils import prep_logger

def extract_date_features(df: pd.DataFrame, columns: List[str], drop_original: bool = False) -> pd.DataFrame:
    """
    Extracts common date features (year, month, day, dayofweek, is_weekend) from datetime columns.
    """
    df_out = df.copy()
    
    for col in columns:
        if not pd.api.types.is_datetime64_any_dtype(df_out[col]):
            # Try parsing first silently
            df_out[col] = pd.to_datetime(df_out[col], errors='coerce')
            
        if pd.api.types.is_datetime64_any_dtype(df_out[col]):
            df_out[f"{col}_year"] = df_out[col].dt.year
            df_out[f"{col}_month"] = df_out[col].dt.month
            df_out[f"{col}_day"] = df_out[col].dt.day
            df_out[f"{col}_dayofweek"] = df_out[col].dt.dayofweek
            df_out[f"{col}_is_weekend"] = df_out[col].dt.dayofweek.isin([5, 6]).astype(int)
            
            prep_logger.log_transformation(col, "Date Feature Extraction", "Extracted year, month, day, dayofweek, is_weekend")
            
            if drop_original:
                df_out = df_out.drop(columns=[col])
                prep_logger.log_columns_dropped([col], "Dropped original datetime column")
                
    return df_out

def calculate_time_since(df: pd.DataFrame, col: str, reference_date: pd.Timestamp = None, unit: str = 'D', new_col_name: str = None) -> pd.DataFrame:
    """
    Calculates the time elapsed since a date column relative to a reference date (defaults to max date in col).
    """
    df_out = df.copy()
    if not pd.api.types.is_datetime64_any_dtype(df_out[col]):
        df_out[col] = pd.to_datetime(df_out[col], errors='coerce')
        
    ref_date = reference_date if reference_date else df_out[col].max()
    diff = ref_date - df_out[col]
    
    name = new_col_name if new_col_name else f"days_since_{col}"
    
    if unit == 'D':
        df_out[name] = diff.dt.days
    elif unit == 'M':
        df_out[name] = diff.dt.days / 30.436875
    elif unit == 'Y':
        df_out[name] = diff.dt.days / 365.25
        
    prep_logger.log_transformation(col, "Time Since Calculation", f"Relative to {ref_date}, unit {unit}")
    return df_out
