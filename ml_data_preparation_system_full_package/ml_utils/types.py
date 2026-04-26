import pandas as pd
import numpy as np
from typing import Dict, Any, List
from ml_utils.logging_utils import prep_logger

def infer_and_convert_types(df: pd.DataFrame) -> pd.DataFrame:
    """
    Uses pandas convert_dtypes() to infer better types (e.g. StringDtype, nullable ints).
    """
    df_out = df.convert_dtypes()
    changed = []
    for col in df.columns:
         if df[col].dtype != df_out[col].dtype:
              changed.append(f"{col} ({df[col].dtype}->{df_out[col].dtype})")
    
    if changed:
         prep_logger.log_transformation("Multiple", "Inferred datatypes", ", ".join(changed))
    return df_out

def parse_datetimes(df: pd.DataFrame, columns: List[str] = None) -> pd.DataFrame:
    """
    Attempts to parse columns into datetime objects. If no columns are passed, 
    tries to guess based on 'date' or 'time' in the column name.
    """
    df_out = df.copy()
    cols = columns if columns else [c for c in df_out.columns if 'date' in c.lower() or 'time' in c.lower()]
    
    for col in cols:
        try:
            df_out[col] = pd.to_datetime(df_out[col], errors='coerce')
            prep_logger.log_transformation(col, "Parsed to datetime")
        except Exception as e:
            prep_logger.log_transformation(col, "Datetime parse failed", str(e))
            
    return df_out

def normalize_booleans(df: pd.DataFrame, columns: List[str], true_vals: List[str] = ['yes', 'true', '1', 'y'], false_vals: List[str] = ['no', 'false', '0', 'n']) -> pd.DataFrame:
    """
    Converts text representations of booleans into actual True/False.
    """
    df_out = df.copy()
    
    true_vals = [str(t).lower() for t in true_vals]
    false_vals = [str(f).lower() for f in false_vals]
    
    for col in columns:
        if df_out[col].dtype == object or df_out[col].dtype == pd.StringDtype:
            # lower mapping
            lower_series = df_out[col].astype(str).str.lower()
            df_out.loc[lower_series.isin(true_vals), col] = True
            df_out.loc[lower_series.isin(false_vals), col] = False
            df_out[col] = df_out[col].astype(bool)
            prep_logger.log_transformation(col, "Normalized to boolean")
            
    return df_out

def optimize_memory(df: pd.DataFrame) -> pd.DataFrame:
    """
    Downcasts numeric types to their smallest possible representation to save memory.
    """
    df_out = df.copy()
    start_mem = df.memory_usage(deep=True).sum() / 1024**2
    
    for col in df_out.select_dtypes(include=['int', 'float']).columns:
        col_type = df_out[col].dtype
        c_min = df_out[col].min()
        c_max = df_out[col].max()
        
        if str(col_type)[:3] == 'int':
            if c_min > np.iinfo(np.int8).min and c_max < np.iinfo(np.int8).max:
                df_out[col] = df_out[col].astype(np.int8)
            elif c_min > np.iinfo(np.int16).min and c_max < np.iinfo(np.int16).max:
                df_out[col] = df_out[col].astype(np.int16)
            elif c_min > np.iinfo(np.int32).min and c_max < np.iinfo(np.int32).max:
                df_out[col] = df_out[col].astype(np.int32)
        else:
            if c_min > np.finfo(np.float32).min and c_max < np.finfo(np.float32).max:
                df_out[col] = df_out[col].astype(np.float32)
                
    end_mem = df_out.memory_usage(deep=True).sum() / 1024**2
    prep_logger.log_transformation("All numeric", "Memory Optimization", f"Reduced from {start_mem:.2f}MB to {end_mem:.2f}MB")
    
    return df_out
