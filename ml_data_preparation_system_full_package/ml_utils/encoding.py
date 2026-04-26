"""Encoding utilities for categorical features."""

from __future__ import annotations

from typing import List, Optional, Tuple, Union

import category_encoders as ce
import pandas as pd

from ml_utils.logging_utils import prep_logger


def frequency_encode(df: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
    """Create frequency-encoded columns for categorical variables.

    Args:
        df: Input DataFrame.
        columns: Categorical columns to encode.

    Returns:
        A copied DataFrame containing additional ``<column>_freq`` columns.
    """
    df_out = df.copy()
    for col in columns:
        freq = df_out[col].value_counts(normalize=True)
        new_col = f"{col}_freq"
        df_out[new_col] = df_out[col].map(freq)
        prep_logger.log_transformation(col, "Frequency Encoding", f"Created {new_col} with probability mapping")
        
    return df_out


def target_encode(
    train_df: pd.DataFrame,
    target_col: str,
    columns: List[str],
    test_df: Optional[pd.DataFrame] = None,
) -> Union[pd.DataFrame, Tuple[pd.DataFrame, pd.DataFrame]]:
    """Apply target encoding using training data only.

    Args:
        train_df: Training DataFrame containing features and target.
        target_col: Target column name in ``train_df``.
        columns: Categorical feature columns to encode.
        test_df: Optional test/inference DataFrame to transform with
            train-fitted encoder.

    Returns:
        If ``test_df`` is provided, returns ``(train_encoded, test_encoded)``.
        Otherwise returns only ``train_encoded``.
    """
    train_out = train_df.copy()
    encoder = ce.TargetEncoder(cols=columns, handle_missing='value', handle_unknown='value')
    
    # Fit and transform on train
    train_encoded = encoder.fit_transform(train_out[columns], train_out[target_col])
    for col in columns:
        train_out[f"{col}_target_enc"] = train_encoded[col]
        prep_logger.log_transformation(col, "Target Encoding", f"Mean of {target_col}")
        
    if test_df is not None:
        test_out = test_df.copy()
        test_encoded = encoder.transform(test_out[columns])
        for col in columns:
            test_out[f"{col}_target_enc"] = test_encoded[col]
        return train_out, test_out
        
    return train_out
