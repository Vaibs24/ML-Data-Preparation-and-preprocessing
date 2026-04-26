"""Feature scaling helpers for ad-hoc model preparation."""

from __future__ import annotations

from typing import List, Optional, Tuple, Union

import pandas as pd
from sklearn.preprocessing import RobustScaler, StandardScaler

from ml_utils.logging_utils import prep_logger


def standard_scale(
    train_df: pd.DataFrame,
    columns: List[str],
    test_df: Optional[pd.DataFrame] = None,
) -> Union[pd.DataFrame, Tuple[pd.DataFrame, pd.DataFrame]]:
    """Scale selected features to zero mean and unit variance.

    Args:
        train_df: Training DataFrame used to fit the scaler.
        columns: Numeric columns to scale.
        test_df: Optional test DataFrame transformed with train-fitted scaler.

    Returns:
        If ``test_df`` is provided, returns ``(train_scaled, test_scaled)``.
        Otherwise returns only ``train_scaled``.
    """
    train_out = train_df.copy()
    scaler = StandardScaler()
    
    train_out[columns] = scaler.fit_transform(train_out[columns])
    prep_logger.log_transformation("Multiple", "Standard Scaling", f"Scaled cols: {columns}")
    
    if test_df is not None:
        test_out = test_df.copy()
        test_out[columns] = scaler.transform(test_out[columns])
        return train_out, test_out
        
    return train_out


def robust_scale(
    train_df: pd.DataFrame,
    columns: List[str],
    test_df: Optional[pd.DataFrame] = None,
) -> Union[pd.DataFrame, Tuple[pd.DataFrame, pd.DataFrame]]:
    """Scale selected features with median and IQR statistics.

    Args:
        train_df: Training DataFrame used to fit the scaler.
        columns: Numeric columns to scale.
        test_df: Optional test DataFrame transformed with train-fitted scaler.

    Returns:
        If ``test_df`` is provided, returns ``(train_scaled, test_scaled)``.
        Otherwise returns only ``train_scaled``.
    """
    train_out = train_df.copy()
    scaler = RobustScaler()
    
    train_out[columns] = scaler.fit_transform(train_out[columns])
    prep_logger.log_transformation("Multiple", "Robust Scaling", f"Scaled cols: {columns}")
    
    if test_df is not None:
        test_out = test_df.copy()
        test_out[columns] = scaler.transform(test_out[columns])
        return train_out, test_out
        
    return train_out
