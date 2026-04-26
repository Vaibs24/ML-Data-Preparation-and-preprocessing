"""Categorical normalization utilities for ad-hoc cleaning workflows."""

from __future__ import annotations

from difflib import SequenceMatcher
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

from ml_utils.logging_utils import prep_logger


def _normalize_for_match(value: Any) -> str:
    """Normalize a raw value to a matching token."""
    return str(value).strip().lower()


def _best_canonical_match(value: str, canonical_map: Dict[str, str]) -> Tuple[str, float]:
    """Find best canonical match and confidence score in [0, 100]."""
    best_canonical = ""
    best_score = 0.0
    for canonical_norm, canonical_value in canonical_map.items():
        score = SequenceMatcher(None, value, canonical_norm).ratio() * 100.0
        if score > best_score:
            best_score = score
            best_canonical = canonical_value
    return best_canonical, round(best_score, 2)


def normalize_text(df: pd.DataFrame, columns: Optional[List[str]] = None, case: str = 'lower', strip: bool = True) -> pd.DataFrame:
    """Normalize string columns using case and whitespace rules.

    Args:
        df: Input DataFrame.
        columns: Optional list of columns to normalize. If omitted, all
            object/string columns are used.
        case: One of ``lower``, ``upper``, or ``title``.
        strip: Whether to trim leading/trailing whitespace.

    Returns:
        A DataFrame copy with normalized text values.
    """
    df_out = df.copy()
    cols = columns if columns else df_out.select_dtypes(include=['object', 'string']).columns
    
    for col in cols:
        if strip:
            df_out[col] = df_out[col].str.strip()
            
        if case == 'lower':
            df_out[col] = df_out[col].str.lower()
        elif case == 'upper':
            df_out[col] = df_out[col].str.upper()
        elif case == 'title':
            df_out[col] = df_out[col].str.title()
            
        prep_logger.log_transformation(col, "Text Normalization", f"case={case}, strip={strip}")
        
    return df_out


def map_synonyms(df: pd.DataFrame, column: str, mapping_dict: Dict[str, List[str]]) -> pd.DataFrame:
    """Map known synonym labels to canonical values.

    Args:
        df: Input DataFrame.
        column: Categorical column to normalize.
        mapping_dict: Dictionary in the format
            ``{\"target_value\": [\"synonym1\", \"synonym2\"]}``.

    Returns:
        A DataFrame copy with mapped categorical values.
    """
    df_out = df.copy()
    
    reverse_map = {}
    for target, synonyms in mapping_dict.items():
        for syn in synonyms:
            reverse_map[syn] = target
            
    # Replace anything in reverse_map with its target
    df_out[column] = df_out[column].replace(reverse_map)
    prep_logger.log_transformation(column, "Synonym Mapping", f"Mapped to targets: {list(mapping_dict.keys())}")
    
    return df_out


def suggest_fuzzy_category_matches(
    df: pd.DataFrame,
    column: str,
    canonical_values: List[str],
    review_threshold: float = 80.0,
    auto_threshold: float = 92.0,
    min_token_length: int = 3,
) -> pd.DataFrame:
    """Generate confidence-based fuzzy suggestions for category normalization.

    This function does not mutate the input DataFrame. It returns a review table
    that can be used to inspect typo-like variants such as ``puna`` or ``puny``
    and their best canonical match.

    Args:
        df: Input DataFrame.
        column: Target categorical column.
        canonical_values: Accepted canonical labels (for example
            ``[\"Pune\", \"Mumbai\", \"Hyderabad\"]``).
        review_threshold: Minimum confidence to include in suggestion output.
        auto_threshold: Confidence at or above which an item is marked
            ``auto_map`` in the suggestion table.
        min_token_length: Minimum normalized token length to evaluate fuzzily.

    Returns:
        DataFrame with columns:
        ``source_value``, ``suggested_value``, ``confidence``, ``decision``.
    """
    if auto_threshold < review_threshold:
        raise ValueError("auto_threshold must be greater than or equal to review_threshold")

    if column not in df.columns:
        raise KeyError(f"Column not found: {column}")

    canonical_map = {_normalize_for_match(v): v for v in canonical_values}
    suggestions: List[Dict[str, Any]] = []

    for raw_value in df[column].dropna().astype("string").unique().tolist():
        norm_value = _normalize_for_match(raw_value)

        if not norm_value or len(norm_value) < min_token_length:
            continue

        if norm_value in canonical_map:
            confidence = 100.0
            suggested = canonical_map[norm_value]
        else:
            suggested, confidence = _best_canonical_match(norm_value, canonical_map)

        if confidence < review_threshold:
            continue

        decision = "auto_map" if confidence >= auto_threshold else "review"
        suggestions.append(
            {
                "source_value": str(raw_value),
                "suggested_value": suggested,
                "confidence": float(confidence),
                "decision": decision,
            }
        )

    result = pd.DataFrame(suggestions)
    if not result.empty:
        result = result.sort_values(by=["decision", "confidence", "source_value"], ascending=[True, False, True]).reset_index(drop=True)

    prep_logger.log_transformation(
        column,
        "Fuzzy category suggestions",
        f"Generated {len(result)} suggestions (review>={review_threshold}, auto>={auto_threshold})",
    )
    return result


def auto_map_categories_by_confidence(
    df: pd.DataFrame,
    column: str,
    canonical_values: List[str],
    review_threshold: float = 80.0,
    auto_threshold: float = 92.0,
    min_token_length: int = 3,
    keep_original: bool = True,
    original_suffix: str = "_original",
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Auto-map fuzzy category variants using confidence thresholds.

    Behavior:
    - ``confidence >= auto_threshold``: automatically map to canonical value.
    - ``review_threshold <= confidence < auto_threshold``: no auto mapping,
      but included in review suggestions.
    - ``confidence < review_threshold``: ignored.

    Args:
        df: Input DataFrame.
        column: Target categorical column.
        canonical_values: Canonical category labels.
        review_threshold: Minimum confidence to include in review suggestions.
        auto_threshold: Confidence threshold for automatic mapping.
        min_token_length: Minimum normalized token length to evaluate fuzzily.
        keep_original: If ``True``, keeps original column as
            ``<column><original_suffix>`` before auto mapping.
        original_suffix: Suffix used when ``keep_original=True``.

    Returns:
        Tuple ``(cleaned_df, suggestions_df)``.
    """
    suggestions_df = suggest_fuzzy_category_matches(
        df=df,
        column=column,
        canonical_values=canonical_values,
        review_threshold=review_threshold,
        auto_threshold=auto_threshold,
        min_token_length=min_token_length,
    )

    df_out = df.copy()
    if keep_original:
        df_out[f"{column}{original_suffix}"] = df_out[column]

    auto_rows = suggestions_df[suggestions_df["decision"] == "auto_map"] if not suggestions_df.empty else suggestions_df
    auto_map = dict(zip(auto_rows["source_value"], auto_rows["suggested_value"])) if auto_rows is not None and not auto_rows.empty else {}

    if auto_map:
        df_out[column] = df_out[column].replace(auto_map)

    prep_logger.log_transformation(
        column,
        "Fuzzy category auto-mapping",
        f"Auto-mapped {len(auto_map)} unique values (review>={review_threshold}, auto>={auto_threshold})",
    )

    return df_out, suggestions_df


def group_rare_categories(df: pd.DataFrame, columns: Optional[List[str]] = None, threshold: float = 0.01, replacement: str = 'Other') -> pd.DataFrame:
    """Group low-frequency categories into a replacement label.

    Args:
        df: Input DataFrame.
        columns: Optional categorical columns to process. If omitted, all
            object/category/string columns are used.
        threshold: Relative frequency threshold. Labels below this are grouped.
        replacement: Replacement label for rare categories.

    Returns:
        DataFrame copy with grouped categories.
    """
    df_out = df.copy()
    cols = columns if columns else df_out.select_dtypes(include=['object', 'category', 'string']).columns
    
    for col in cols:
        freqs = df_out[col].value_counts(normalize=True)
        rare_labels = freqs[freqs < threshold].index
        
        if len(rare_labels) > 0:
            df_out[col] = df_out[col].replace(rare_labels, replacement)
            prep_logger.log_transformation(col, "Grouped Rare Categories", f"Threshold {threshold*100}%. Grouped {len(rare_labels)} labels into '{replacement}'")
            
    return df_out
