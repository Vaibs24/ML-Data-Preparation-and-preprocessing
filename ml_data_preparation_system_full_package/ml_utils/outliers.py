"""Outlier detection and treatment utilities."""

from __future__ import annotations

from typing import Any, Dict, List

import numpy as np
import pandas as pd
import scipy.stats as stats
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor

from ml_utils.logging_utils import prep_logger

def detect_iqr_outliers(df: pd.DataFrame, columns: List[str] = None, multiplier: float = 1.5) -> Dict[str, pd.Series]:
    """
    Detects outliers using the Interquartile Range (IQR) method.
    Returns a dictionary of boolean masks for each numeric column.
    """
    cols = columns if columns else df.select_dtypes(include=['number']).columns
    outliers_masks = {}
    
    for col in cols:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - (multiplier * IQR)
        upper_bound = Q3 + (multiplier * IQR)
        outliers_masks[col] = (df[col] < lower_bound) | (df[col] > upper_bound)
        
    return outliers_masks

def detect_zscore_outliers(df: pd.DataFrame, columns: List[str] = None, threshold: float = 3.0) -> Dict[str, pd.Series]:
    """
    Detects outliers using standard Z-Score.
    """
    cols = columns if columns else df.select_dtypes(include=['number']).columns
    outliers_masks = {}
    
    for col in cols:
        z_scores = np.abs(stats.zscore(df[col].dropna()))
        # Align back with original index
        mask = pd.Series(False, index=df.index)
        mask.loc[df[col].dropna().index] = z_scores > threshold
        outliers_masks[col] = mask
        
    return outliers_masks

def detect_isolation_forest(df: pd.DataFrame, columns: List[str] = None, contamination: str = 'auto') -> pd.Series:
    """
    Detects multivariate outliers using Isolation Forest.
    Returns a single boolean Series indicating row-level anomalies (True means outlier).
    """
    cols = columns if columns else df.select_dtypes(include=['number']).columns
    df_clean = df[cols].dropna() # IF does not support NaNs
    
    if df_clean.empty:
        return pd.Series(False, index=df.index)
        
    iso = IsolationForest(contamination=contamination, random_state=42)
    preds = iso.fit_predict(df_clean)
    
    # -1 means anomaly, we convert to True
    anomaly_mask_clean = preds == -1
    
    final_mask = pd.Series(False, index=df.index)
    final_mask.loc[df_clean.index] = anomaly_mask_clean
    return final_mask

def detect_lof_outliers(df: pd.DataFrame, columns: List[str] = None, n_neighbors: int = 20) -> pd.Series:
    """
    Detects multivariate outliers using Local Outlier Factor (LOF).
    """
    cols = columns if columns else df.select_dtypes(include=['number']).columns
    df_clean = df[cols].dropna()
    
    if df_clean.empty:
        return pd.Series(False, index=df.index)
        
    lof = LocalOutlierFactor(n_neighbors=n_neighbors)
    preds = lof.fit_predict(df_clean)
    
    anomaly_mask_clean = preds == -1
    final_mask = pd.Series(False, index=df.index)
    final_mask.loc[df_clean.index] = anomaly_mask_clean
    return final_mask

def treat_outliers_capping(df: pd.DataFrame, columns: List[str], method: str = 'iqr', **kwargs) -> pd.DataFrame:
    """
    Caps/Winsorizes extreme values to standard statistical thresholds natively.
    """
    df_out = df.copy()
    
    for col in columns:
        if method == 'iqr':
            multiplier = kwargs.get('multiplier', 1.5)
            Q1 = df_out[col].quantile(0.25)
            Q3 = df_out[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - (multiplier * IQR)
            upper_bound = Q3 + (multiplier * IQR)
            
            orig_len = len(df_out[col])
            df_out[col] = df_out[col].clip(lower=lower_bound, upper=upper_bound)
            prep_logger.log_transformation(col, "IQR Capping/Winsorization", f"Clamped between [{lower_bound:.2f}, {upper_bound:.2f}]")
            
        elif method == 'quantile':
            lower_q = kwargs.get('lower_q', 0.01)
            upper_q = kwargs.get('upper_q', 0.99)
            lower_bound = df_out[col].quantile(lower_q)
            upper_bound = df_out[col].quantile(upper_q)
            
            df_out[col] = df_out[col].clip(lower=lower_bound, upper=upper_bound)
            prep_logger.log_transformation(col, "Quantile Capping", f"Clamped at {lower_q*100}% and {upper_q*100}% boundaries")
            
    return df_out

def treat_outliers_dropping(df: pd.DataFrame, combined_mask: pd.Series) -> pd.DataFrame:
    """
    Drops rows identified as outliers by a given boolean mask.
    """
    drop_count = combined_mask.sum()
    if drop_count > 0:
        df_out = df[~combined_mask].copy()
        prep_logger.log_rows_dropped("Outlier Dropping", drop_count, len(df))
        return df_out
    return df

def get_outlier_report(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Builds a summary report for dataset intelligence engine.
    """
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    if not numeric_cols:
         return {"total_potential_anomalies": 0, "details": []}
         
    iqr_masks = detect_iqr_outliers(df, numeric_cols)
    iso_mask = detect_isolation_forest(df, numeric_cols, contamination=0.05)
    
    report = {
        "total_multivariate_anomalies_IForest": int(iso_mask.sum()),
        "columns_with_extreme_skew": []
    }
    
    for col, mask in iqr_masks.items():
        if mask.sum() > (len(df) * 0.05): # Over 5% are outliers = skewed
            report["columns_with_extreme_skew"].append({
                "column": col,
                "outlier_count": int(mask.sum()),
                "outlier_percentage": round((mask.sum() / len(df)) * 100, 2)
            })
            
    return report

def detect_iqr_outliers_legacy(df: pd.DataFrame) -> None:
     """Print a legacy IQR outlier report for notebook compatibility.

     Args:
         df: Input DataFrame.

     Returns:
         ``None``. The function prints output for manual review.
     """
     masks = detect_iqr_outliers(df)
     print("--- IQR Outlier Report ---")
     for col, mask in masks.items():
          count = mask.sum()
          if count > 0:
               print(f"{col}: {count} extreme values.")
