import pandas as pd
import numpy as np
from typing import List
from ml_utils.logging_utils import prep_logger

def create_interaction(df: pd.DataFrame, col1: str, col2: str, operation: str = '*') -> pd.DataFrame:
    """
    Creates a new feature by combining two existing numeric columns.
    Operations allowed: '+', '-', '*', '/'
    """
    df_out = df.copy()
    new_col_name = f"{col1}_{operation}_{col2}"
    
    if operation == '+':
        df_out[new_col_name] = df_out[col1] + df_out[col2]
    elif operation == '-':
        df_out[new_col_name] = df_out[col1] - df_out[col2]
    elif operation == '*':
        df_out[new_col_name] = df_out[col1] * df_out[col2]
    elif operation == '/':
        # Replace 0 with NaN or small number to avoid division by zero
        safe_col2 = df_out[col2].replace(0, np.nan)
        df_out[new_col_name] = df_out[col1] / safe_col2
        
    prep_logger.log_transformation(new_col_name, "Interaction Feature", f"{col1} {operation} {col2}")
    return df_out

def log_transform(df: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
    """
    Applies log1p (log(1+x)) transformation to numeric columns to fix right-skew.
    """
    df_out = df.copy()
    for col in columns:
        # We use log1p to safely handle zeros, but must ensure no negative values
        if df_out[col].min() < 0:
            df_out[f"{col}_log"] = np.log1p(df_out[col] - df_out[col].min())
        else:
            df_out[f"{col}_log"] = np.log1p(df_out[col])
            
        prep_logger.log_transformation(col, "Log Transformation", "log1p applied to correct skew")
        
    return df_out

def bin_numeric(df: pd.DataFrame, column: str, bins: int, labels: List[str] = None) -> pd.DataFrame:
    """
    Discretizes a continuous variable into categorical bins (Quantile bining to ensure equal sized groups).
    """
    df_out = df.copy()
    new_col = f"{column}_binned"
    df_out[new_col] = pd.qcut(df_out[column], q=bins, labels=labels, duplicates='drop')
    prep_logger.log_transformation(column, "Binning", f"Binned into {bins} quantiles")
    
    return df_out
