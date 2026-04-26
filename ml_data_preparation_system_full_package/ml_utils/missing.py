"""Missing-value diagnostics and imputation utilities."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import pandas as pd
from sklearn.experimental import enable_iterative_imputer  # noqa
from sklearn.impute import IterativeImputer
from sklearn.impute import KNNImputer

from ml_utils.logging_utils import prep_logger


def get_missing_report(df: pd.DataFrame) -> pd.DataFrame:
    """Generate per-column missing count and percentage report.

    Args:
        df: Input DataFrame.

    Returns:
        A DataFrame sorted by missing percentage descending, including only
        columns with at least one missing value.
    """
    missing = df.isnull().sum()
    missing_pct = (missing / len(df)) * 100
    report = pd.DataFrame({
        'missing_count': missing,
        'missing_percentage': missing_pct
    })
    return report[report['missing_count'] > 0].sort_values(by='missing_percentage', ascending=False)


def get_row_missing_density(df: pd.DataFrame) -> Dict[str, Any]:
    """Summarize row-level missingness density.

    Args:
        df: Input DataFrame.

    Returns:
        Dictionary containing complete/incomplete row counts and density stats.
    """
    row_missing_counts = df.isnull().sum(axis=1)
    complete_rows = (row_missing_counts == 0).sum()
    
    return {
        "complete_rows": int(complete_rows),
        "incomplete_rows": int(len(df) - complete_rows),
        "max_missing_in_single_row": int(row_missing_counts.max()),
        "rows_with_more_than_20pct_missing": int((row_missing_counts > (len(df.columns) * 0.2)).sum())
    }


def add_missing_indicators(df: pd.DataFrame, columns: Optional[List[str]] = None) -> pd.DataFrame:
    """Add binary indicator columns for missing values.

    Args:
        df: Input DataFrame.
        columns: Optional subset of columns. If omitted, uses all columns with
            missing values.

    Returns:
        DataFrame copy with added ``<column>_is_missing`` columns.
    """
    df_out = df.copy()
    cols_to_process = columns if columns else [c for c in df.columns if df[c].isnull().any()]
    
    for col in cols_to_process:
        indicator_col = f"{col}_is_missing"
        df_out[indicator_col] = df_out[col].isnull().astype(int)
        prep_logger.log_transformation(col, "Added missing indicator", f"Created column {indicator_col}")
        
    return df_out


def impute_simple(df: pd.DataFrame, columns: List[str], strategy: str = 'mean', fill_value: Any = None) -> pd.DataFrame:
    """Impute missing values with a single-column strategy.

    Args:
        df: Input DataFrame.
        columns: Columns to impute.
        strategy: One of ``mean``, ``median``, ``mode``, or ``constant``.
        fill_value: Value used only when strategy is ``constant``.

    Returns:
        DataFrame copy with selected columns imputed.
    """
    df_out = df.copy()
    for col in columns:
        if strategy == 'constant':
            df_out[col] = df_out[col].fillna(fill_value)
            prep_logger.log_imputation(col, f"constant filler", fill_value)
        elif strategy == 'mean' and pd.api.types.is_numeric_dtype(df_out[col]):
            val = df_out[col].mean()
            df_out[col] = df_out[col].fillna(val)
            prep_logger.log_imputation(col, "mean", round(val, 4))
        elif strategy == 'median' and pd.api.types.is_numeric_dtype(df_out[col]):
            val = df_out[col].median()
            df_out[col] = df_out[col].fillna(val)
            prep_logger.log_imputation(col, "median", round(val, 4))
        elif strategy == 'mode':
            val = df_out[col].mode()[0]
            df_out[col] = df_out[col].fillna(val)
            prep_logger.log_imputation(col, "mode", val)
            
    return df_out


def impute_knn(df: pd.DataFrame, columns: List[str], n_neighbors: int = 5) -> pd.DataFrame:
    """Impute missing numeric values with KNNImputer.

    Args:
        df: Input DataFrame.
        columns: Requested target columns for logging; imputation is fit on all
            numeric columns.
        n_neighbors: Number of neighbors used by KNNImputer.

    Returns:
        DataFrame copy with numeric columns imputed where possible.
    """
    df_out = df.copy()
    # We only fit the imputer on numeric columns to avoid string errors
    numeric_cols = df_out.select_dtypes(include=['number']).columns.tolist()
    
    # Ensure all target columns are numeric
    valid_cols = [c for c in columns if c in numeric_cols]
    if not valid_cols:
        return df_out
        
    imputer = KNNImputer(n_neighbors=n_neighbors)
    df_out[numeric_cols] = imputer.fit_transform(df_out[numeric_cols])
    
    for col in valid_cols:
        prep_logger.log_imputation(col, "KNN", f"neighbors={n_neighbors}")
        
    return df_out


def impute_iterative(df: pd.DataFrame, columns: List[str], max_iter: int = 10) -> pd.DataFrame:
    """Impute missing numeric values using iterative multivariate modeling.

    Args:
        df: Input DataFrame.
        columns: Requested target columns for logging; imputation is fit on all
            numeric columns.
        max_iter: Maximum number of iterative imputation rounds.

    Returns:
        DataFrame copy with numeric columns imputed where possible.
    """
    df_out = df.copy()
    numeric_cols = df_out.select_dtypes(include=['number']).columns.tolist()
    
    valid_cols = [c for c in columns if c in numeric_cols]
    if not valid_cols:
        return df_out
        
    imputer = IterativeImputer(max_iter=max_iter, random_state=42)
    df_out[numeric_cols] = imputer.fit_transform(df_out[numeric_cols])
    
    for col in valid_cols:
        prep_logger.log_imputation(col, "Iterative (MICE)", f"max_iter={max_iter}")
        
    return df_out


def drop_high_missing_columns(df: pd.DataFrame, threshold: float = 0.5) -> pd.DataFrame:
    """Drop columns with missing ratio strictly greater than threshold.

    Args:
        df: Input DataFrame.
        threshold: Missing-value ratio threshold in range [0, 1].

    Returns:
        DataFrame copy with high-missing columns removed.
    """
    df_out = df.copy()
    missing_pct = df_out.isnull().mean()
    cols_to_drop = missing_pct[missing_pct > threshold].index.tolist()
    
    if cols_to_drop:
        df_out = df_out.drop(columns=cols_to_drop)
        prep_logger.log_columns_dropped(cols_to_drop, f"Missing values exceeded {threshold*100}%")
        
    return df_out


def missing_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Print and return missing-value summary.

    Args:
        df: Input DataFrame.

    Returns:
        Missing-value report DataFrame (possibly empty).
    """
    report = get_missing_report(df)
    if report.empty:
        print("No missing values found!")
        return report
    
    print("Columns with missing values:")
    print(report)
    return report

