import re
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from ml_utils.logging_utils import prep_logger

BOOLEAN_TRUE_VALUES = {"true", "false", "yes", "no", "y", "n", "1", "0", "t", "f"}
MISSING_TOKENS = {"", "na", "n/a", "null", "none", "unknown", "?"}
ID_KEYWORDS = ("id", "uuid", "key", "code", "identifier")
DATETIME_PATTERNS = {
    "dd-mm-yyyy": ("%d-%m-%Y", re.compile(r"^\d{2}-\d{2}-\d{4}$")),
    "yyyy-mm-dd": ("%Y-%m-%d", re.compile(r"^\d{4}-\d{2}-\d{2}$")),
    "mm/dd/yyyy": ("%m/%d/%Y", re.compile(r"^\d{2}/\d{2}/\d{4}$")),
    "dd/mm/yyyy": ("%d/%m/%Y", re.compile(r"^\d{2}/\d{2}/\d{4}$")),
    "yyyy/mm/dd": ("%Y/%m/%d", re.compile(r"^\d{4}/\d{2}/\d{2}$")),
    "dd-mm-yy": ("%d-%m-%y", re.compile(r"^\d{2}-\d{2}-\d{2}$")),
    "yyyy-mm-dd hh:mm:ss": ("%Y-%m-%d %H:%M:%S", re.compile(r"^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}$")),
}


def _sample_non_null(series: pd.Series, sample_size: int = 2000) -> pd.Series:
    """Sample non-null values with deterministic seed for large columns.

    Args:
        series: Input Series.
        sample_size: Maximum number of sampled rows.

    Returns:
        Non-null sampled Series.
    """
    non_null = series.dropna()
    if len(non_null) <= sample_size:
        return non_null
    return non_null.sample(sample_size, random_state=42)


def _normalize_text(series: pd.Series) -> pd.Series:
    """Normalize text and replace known missing tokens.

    Args:
        series: Input Series.

    Returns:
        Normalized string Series.
    """
    normalized = series.astype("string").str.strip().str.lower()
    return normalized.replace(list(MISSING_TOKENS), pd.NA)


def _clean_numeric_candidate(series: pd.Series) -> pd.Series:
    """Prepare numeric-like strings for robust numeric parsing.

    Args:
        series: Input Series.

    Returns:
        Cleaned string Series with formatting tokens removed.
    """
    cleaned = series.astype("string").str.strip()
    cleaned = cleaned.str.replace(",", "", regex=False)
    cleaned = cleaned.str.replace("$", "", regex=False)
    cleaned = cleaned.str.replace("%", "", regex=False)
    cleaned = cleaned.str.replace(r"[£€₹]", "", regex=True)
    cleaned = cleaned.replace(list(MISSING_TOKENS), pd.NA)
    return cleaned


def _detect_boolean(series: pd.Series) -> Tuple[float, List[str]]:
    """Score whether series appears boolean-like.

    Args:
        series: Input Series.

    Returns:
        Tuple of confidence score and representative value patterns.
    """
    normalized = _normalize_text(series).dropna()
    if normalized.empty:
        return 0.0, []
    unique_values = set(normalized.unique().tolist())
    if unique_values and unique_values.issubset(BOOLEAN_TRUE_VALUES) and len(unique_values) <= 6:
        return 0.99, sorted(unique_values)
    ratio = normalized.isin(BOOLEAN_TRUE_VALUES).mean()
    return float(ratio), sorted(list(unique_values))[:5]


def _detect_numeric(series: pd.Series) -> float:
    """Score numeric parseability of a series.

    Args:
        series: Input Series.

    Returns:
        Ratio of values that parse successfully as numeric.
    """
    cleaned = _clean_numeric_candidate(series).dropna()
    if cleaned.empty:
        return 0.0
    converted = pd.to_numeric(cleaned, errors="coerce")
    return float(converted.notna().mean())


def _detect_datetime_patterns(series: pd.Series) -> Tuple[float, List[str]]:
    """Score datetime-likeness and detect matching date patterns.

    Args:
        series: Input Series.

    Returns:
        Tuple of confidence score and detected datetime pattern labels.
    """
    sampled = _sample_non_null(series)
    normalized = sampled.astype("string").str.strip()
    if normalized.empty:
        return 0.0, []

    matched_patterns: Dict[str, int] = {}
    for pattern_name, (_, regex) in DATETIME_PATTERNS.items():
        matched_patterns[pattern_name] = int(normalized.str.match(regex).sum())

    detected_patterns = [name for name, count in matched_patterns.items() if count > 0]
    if detected_patterns:
        coverage = sum(matched_patterns[name] for name in detected_patterns) / len(normalized)
        return float(min(1.0, coverage)), detected_patterns

    parsed = pd.to_datetime(normalized, errors="coerce", format="mixed")
    return float(parsed.notna().mean()), ["mixed_inferred"] if parsed.notna().any() else []


def _detect_id(series: pd.Series, column_name: str) -> float:
    """Score identifier-likeness using uniqueness and naming heuristics.

    Args:
        series: Input Series.
        column_name: Series column name for keyword heuristics.

    Returns:
        Identifier confidence score in ``[0, 1]``.
    """
    sampled = _sample_non_null(series)
    if sampled.empty:
        return 0.0
    normalized = sampled.astype("string").str.strip()
    unique_count = normalized.nunique(dropna=True)
    unique_ratio = normalized.nunique(dropna=True) / max(len(normalized), 1)
    if unique_ratio < 0.85:
        return 0.0
    keyword_bonus = 0.15 if any(token in column_name.lower() for token in ID_KEYWORDS) else 0.0
    if unique_count <= 20 and keyword_bonus == 0.0:
        return 0.0
    numeric_ratio = _detect_numeric(normalized)
    repeated_length = normalized.str.len().median()
    if repeated_length and repeated_length <= 3 and keyword_bonus == 0.0:
        return 0.0
    length_bonus = 0.05 if repeated_length and repeated_length >= 6 else 0.0
    return min(1.0, (unique_ratio * 0.8) + keyword_bonus + length_bonus + (0.05 if numeric_ratio < 0.95 else 0.0))


def _build_column_record(
    column_name: str,
    inferred_type: str,
    confidence: float,
    detected_patterns: List[str],
    series: pd.Series,
) -> Dict[str, Any]:
    """Build a standardized row for the type-inference report.

    Args:
        column_name: Column name.
        inferred_type: Suggested semantic type.
        confidence: Confidence score.
        detected_patterns: Detected pattern hints.
        series: Source Series for sample and ratio metadata.

    Returns:
        Dictionary suitable for type report DataFrame construction.
    """
    sample_values = series.dropna().astype("string").head(5).tolist()
    return {
        "column_name": column_name,
        "inferred_type": inferred_type,
        "confidence_score": round(float(confidence), 3),
        "detected_patterns": detected_patterns,
        "sample_values": sample_values,
        "unique_ratio": round(series.nunique(dropna=True) / max(len(series), 1), 3),
        "missing_ratio": round(series.isna().mean(), 3),
    }


def infer_column_types(df: pd.DataFrame) -> pd.DataFrame:
    """
    Infers semantic column types for raw string-first datasets and returns a reviewable table.
    """
    records: List[Dict[str, Any]] = []

    for column in df.columns:
        series = df[column]
        bool_score, bool_patterns = _detect_boolean(series)
        datetime_score, datetime_patterns = _detect_datetime_patterns(series)
        id_score = _detect_id(series, column)
        numeric_score = _detect_numeric(series)

        unique_count = series.nunique(dropna=True)
        non_null_count = series.notna().sum()
        categorical_score = 0.6 if unique_count <= max(50, non_null_count * 0.2) else 0.35

        candidate_scores = {
            "boolean": bool_score,
            "datetime": datetime_score,
            "id": id_score,
            "numeric": numeric_score,
            "categorical": min(0.95, categorical_score),
        }
        inferred_type = max(candidate_scores, key=candidate_scores.get)
        confidence = candidate_scores[inferred_type]

        if inferred_type == "numeric" and id_score >= 0.92 and unique_count == non_null_count:
            inferred_type = "id"
            confidence = id_score

        detected_patterns: List[str] = []
        if inferred_type == "boolean":
            detected_patterns = bool_patterns
        elif inferred_type == "datetime":
            detected_patterns = datetime_patterns
        elif inferred_type == "numeric":
            detected_patterns = ["numeric_like"]
        elif inferred_type == "id":
            detected_patterns = ["high_uniqueness", "identifier_like"]

        record = _build_column_record(column, inferred_type, confidence, detected_patterns, series)
        records.append(record)
        prep_logger.log_transformation(column, "Type inference", f"Suggested {inferred_type} ({confidence:.2f})")

    report = pd.DataFrame(records)
    if not report.empty:
        report = report.sort_values(["confidence_score", "column_name"], ascending=[False, True]).reset_index(drop=True)
    return report


def display_type_inference_report(report: pd.DataFrame) -> pd.DataFrame:
    """
    Returns a notebook-friendly subset of the inference report for user review.
    """
    if report.empty:
        return report
    return report.loc[:, ["column_name", "inferred_type", "confidence_score", "sample_values", "detected_patterns"]]


def resolve_type_overrides(report: pd.DataFrame, overrides: Optional[Dict[str, str]] = None) -> pd.DataFrame:
    """
    Applies user-provided type overrides without mutating the original report.
    """
    if report.empty or not overrides:
        return report.copy()

    resolved = report.copy()
    overrides_normalized = {str(key): str(value).lower() for key, value in overrides.items()}
    mask = resolved["column_name"].isin(overrides_normalized.keys())
    resolved.loc[mask, "inferred_type"] = resolved.loc[mask, "column_name"].map(overrides_normalized)
    resolved.loc[mask, "confidence_score"] = 1.0
    resolved.loc[mask, "detected_patterns"] = resolved.loc[mask, "detected_patterns"].apply(
        lambda patterns: sorted(set(list(patterns) + ["user_override"]))
    )
    return resolved


def get_inferred_type_map(report: pd.DataFrame) -> Dict[str, str]:
    """Convert type report table to ``{column_name: inferred_type}`` map.

    Args:
        report: Type inference report DataFrame.

    Returns:
        Dictionary mapping column names to inferred semantic types.
    """
    if report.empty:
        return {}
    return dict(zip(report["column_name"], report["inferred_type"]))
