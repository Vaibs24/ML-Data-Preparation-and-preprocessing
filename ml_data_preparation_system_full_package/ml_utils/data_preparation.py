import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

from ml_utils.logging_utils import prep_logger
from ml_utils.type_inference import (
    DATETIME_PATTERNS,
    display_type_inference_report,
    get_inferred_type_map,
    infer_column_types,
    resolve_type_overrides,
)

MISSING_PATTERNS = ["NA", "N/A", "?", "-", "unknown", "", "null"]
NUMERIC_TYPE_LABELS = {"numeric"}
STRING_TYPE_LABELS = {"categorical", "id"}


@dataclass
class IngestionResult:
    raw_df: pd.DataFrame
    standardized_df: pd.DataFrame
    metadata: Dict[str, Any]


def _make_unique_column_names(columns: List[str]) -> List[str]:
    """Make duplicate column labels unique while preserving order.

    Args:
        columns: Proposed column names.

    Returns:
        Unique column names with numeric suffixes for collisions.
    """
    seen: Dict[str, int] = {}
    unique_columns: List[str] = []
    for column in columns:
        count = seen.get(column, 0)
        if count == 0:
            unique_columns.append(column)
        else:
            unique_columns.append(f"{column}_{count}")
        seen[column] = count + 1
    return unique_columns


def _standardize_column_name(name: Any) -> str:
    """Convert arbitrary column label to normalized snake-case token.

    Args:
        name: Original column label.

    Returns:
        Sanitized lowercase column name.
    """
    standardized = str(name).strip().lower()
    standardized = re.sub(r"[^a-z0-9]+", "_", standardized)
    standardized = re.sub(r"_+", "_", standardized).strip("_")
    return standardized or "unnamed_column"


def _global_strip(df: pd.DataFrame) -> pd.DataFrame:
    """Trim whitespace for all values after string casting.

    Args:
        df: DataFrame to normalize.

    Returns:
        DataFrame copy with stripped string values.
    """
    stripped = df.copy()
    string_columns = stripped.columns
    for column in string_columns:
        stripped[column] = stripped[column].astype("string").str.strip()
    return stripped


def _replace_missing_patterns(df: pd.DataFrame) -> pd.DataFrame:
    """Replace predefined missing tokens with ``pd.NA``.

    Args:
        df: Input DataFrame.

    Returns:
        DataFrame copy with normalized missing values.
    """
    cleaned = df.copy()
    replacements = {pattern: pd.NA for pattern in MISSING_PATTERNS}
    for column in cleaned.columns:
        normalized = cleaned[column].astype("string").str.strip()
        cleaned[column] = normalized.replace(replacements)
    prep_logger.log_transformation("All columns", "Missing normalization", f"Normalized {MISSING_PATTERNS} to NaN")
    return cleaned


def _normalize_text_columns(df: pd.DataFrame, type_map: Dict[str, str]) -> pd.DataFrame:
    """Lowercase text-like columns according to inferred semantic types.

    Args:
        df: Input DataFrame.
        type_map: Semantic type map keyed by column name.

    Returns:
        DataFrame copy with normalized text columns.
    """
    normalized = df.copy()
    for column, inferred_type in type_map.items():
        if inferred_type in STRING_TYPE_LABELS:
            normalized[column] = normalized[column].astype("string").str.lower()
            prep_logger.log_transformation(column, "Text normalization", "Lowercased string values")
    return normalized


def _convert_numeric_like(series: pd.Series) -> pd.Series:
    """Convert numeric-like strings to nullable floating-point values.

    Args:
        series: Input Series with potential numeric formatting artifacts.

    Returns:
        Nullable ``Float64`` Series.
    """
    cleaned = series.astype("string").str.strip()
    is_percent = cleaned.str.contains("%", regex=False, na=False)
    cleaned = cleaned.str.replace(",", "", regex=False)
    cleaned = cleaned.str.replace("$", "", regex=False)
    cleaned = cleaned.str.replace(r"[£€₹]", "", regex=True)
    cleaned = cleaned.str.replace("%", "", regex=False)
    cleaned = cleaned.replace(MISSING_PATTERNS, pd.NA)
    numeric = pd.to_numeric(cleaned, errors="coerce").astype("Float64")
    if is_percent.any():
        percent_mask = is_percent & numeric.notna()
        numeric.loc[percent_mask] = (numeric.loc[percent_mask] / 100.0).astype("Float64")
    return numeric


def _convert_boolean_like(series: pd.Series) -> pd.Series:
    """Map common boolean-like tokens to nullable boolean dtype.

    Args:
        series: Input Series.

    Returns:
        Nullable boolean Series.
    """
    normalized = series.astype("string").str.strip().str.lower()
    mapping = {
        "true": True,
        "false": False,
        "yes": True,
        "no": False,
        "y": True,
        "n": False,
        "1": True,
        "0": False,
        "t": True,
        "f": False,
    }
    converted = normalized.map(mapping)
    return converted.astype("boolean")


def _convert_datetime_like(series: pd.Series, detected_patterns: Optional[List[str]] = None) -> pd.Series:
    """Parse datetime-like strings with pattern hints and mixed fallback.

    Args:
        series: Input Series.
        detected_patterns: Optional detected datetime pattern labels.

    Returns:
        Datetime64 Series with ``NaT`` for unparsable values.
    """
    normalized = series.astype("string").str.strip()
    result = pd.Series(pd.NaT, index=series.index, dtype="datetime64[ns]")
    detected_patterns = detected_patterns or []

    for pattern in detected_patterns:
        if pattern in DATETIME_PATTERNS:
            date_format = DATETIME_PATTERNS[pattern][0]
            parsed = pd.to_datetime(normalized, format=date_format, errors="coerce")
            result = result.fillna(parsed)

    fallback = pd.to_datetime(normalized, errors="coerce", format="mixed")
    result = result.fillna(fallback)
    return result


def ingest_dataset(df: pd.DataFrame) -> IngestionResult:
    """
    Safely ingests a dataset while preserving a raw copy and standardizing structure.
    """
    raw_df = df.copy(deep=True)
    standardized_df = raw_df.copy(deep=True).astype("string")
    standardized_df = _global_strip(standardized_df)

    original_columns = list(standardized_df.columns)
    standardized_columns = _make_unique_column_names([_standardize_column_name(col) for col in original_columns])
    standardized_df.columns = standardized_columns

    for old_name, new_name in zip(original_columns, standardized_columns):
        if old_name != new_name:
            prep_logger.log_transformation(str(old_name), "Column standardization", f"Renamed to {new_name}")

    metadata = {
        "rows": int(len(standardized_df)),
        "columns": int(len(standardized_df.columns)),
        "column_mapping": dict(zip(original_columns, standardized_columns)),
    }
    prep_logger.log_transformation("Dataset", "Safe ingestion", "Copied raw data, cast all columns to string, stripped whitespace")
    return IngestionResult(raw_df=raw_df, standardized_df=standardized_df, metadata=metadata)


def clean_raw_data(df: pd.DataFrame, type_report: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """
    Cleans and standardizes a raw dataset with safe type-aware conversions.
    """
    cleaned_df = _global_strip(df.astype("string"))
    cleaned_df = _replace_missing_patterns(cleaned_df)

    resolved_report = type_report if type_report is not None else infer_column_types(cleaned_df)
    type_map = get_inferred_type_map(resolved_report)

    cleaned_df = _normalize_text_columns(cleaned_df, type_map)

    if resolved_report is not None and not resolved_report.empty:
        report_by_column = resolved_report.set_index("column_name").to_dict(orient="index")
    else:
        report_by_column = {}

    for column, inferred_type in type_map.items():
        if inferred_type in NUMERIC_TYPE_LABELS:
            cleaned_df[column] = _convert_numeric_like(cleaned_df[column])
            prep_logger.log_transformation(column, "Numeric conversion", "Converted numeric-like strings safely")
        elif inferred_type == "boolean":
            cleaned_df[column] = _convert_boolean_like(cleaned_df[column])
            prep_logger.log_transformation(column, "Boolean conversion", "Normalized boolean-like values")
        elif inferred_type == "datetime":
            detected_patterns = report_by_column.get(column, {}).get("detected_patterns", [])
            cleaned_df[column] = _convert_datetime_like(cleaned_df[column], detected_patterns)
            prep_logger.log_transformation(column, "Datetime standardization", f"Applied patterns: {detected_patterns}")
        else:
            cleaned_df[column] = cleaned_df[column].astype("string")

    return cleaned_df


def profile_dataset(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Produces a lightweight profiling report tuned for ad-hoc analysis and notebook review.
    """
    column_profiles: List[Dict[str, Any]] = []
    row_count = len(df)

    for column in df.columns:
        series = df[column]
        top_values = series.astype("string").value_counts(dropna=True).head(5).to_dict()
        profile = {
            "column_name": column,
            "dtype": str(series.dtype),
            "missing_percent": round(float(series.isna().mean() * 100), 2),
            "unique_count": int(series.nunique(dropna=True)),
            "cardinality": round(float(series.nunique(dropna=True) / max(row_count, 1)), 3),
            "top_values": top_values,
        }
        if pd.api.types.is_numeric_dtype(series):
            numeric_series = series.dropna()
            if len(numeric_series) >= 3:
                profile["skewness"] = round(float(numeric_series.skew()), 3)
        column_profiles.append(profile)

    high_missing_columns = [item["column_name"] for item in column_profiles if item["missing_percent"] >= 40]
    high_cardinality_columns = [item["column_name"] for item in column_profiles if item["cardinality"] >= 0.8]
    constant_columns = [item["column_name"] for item in column_profiles if item["unique_count"] <= 1]
    skewed_numeric_columns = [
        item["column_name"]
        for item in column_profiles
        if "skewness" in item and abs(item["skewness"]) >= 1.0
    ]

    return {
        "dataset_shape": df.shape,
        "memory_usage_mb": round(float(df.memory_usage(deep=True).sum() / (1024 ** 2)), 2),
        "duplicate_rows": int(df.duplicated().sum()),
        "columns": column_profiles,
        "high_missing_columns": high_missing_columns,
        "high_cardinality_columns": high_cardinality_columns,
        "constant_columns": constant_columns,
        "skewed_numeric_columns": skewed_numeric_columns,
    }


def generate_cleaning_recommendations(
    df: pd.DataFrame,
    type_report: Optional[pd.DataFrame] = None,
    profile_report: Optional[Dict[str, Any]] = None,
) -> pd.DataFrame:
    """
    Generates column-level and row-level cleaning recommendations in a structured format.
    """
    if profile_report is None:
        profile_report = profile_dataset(df)
    if type_report is None:
        type_report = infer_column_types(df.astype("string"))

    type_map = get_inferred_type_map(type_report)
    recommendations: List[Dict[str, Any]] = []

    for column_profile in profile_report["columns"]:
        column = column_profile["column_name"]
        missing_pct = column_profile["missing_percent"]
        inferred_type = type_map.get(column, "unknown")
        top_values = [str(value).lower() for value in column_profile["top_values"].keys()]

        if missing_pct >= 80:
            recommendations.append({
                "column": column,
                "issue": f"{missing_pct}% missing",
                "severity": "high",
                "recommendation": "Drop column unless it is business-critical.",
            })
        elif missing_pct >= 25:
            strategy = "KNN imputation" if inferred_type == "numeric" else "mode or domain-driven imputation"
            recommendations.append({
                "column": column,
                "issue": f"{missing_pct}% missing",
                "severity": "medium",
                "recommendation": strategy,
            })

        if column in profile_report["constant_columns"]:
            recommendations.append({
                "column": column,
                "issue": "Constant values only",
                "severity": "medium",
                "recommendation": "Drop column because it carries no analytical signal.",
            })

        if column in profile_report["high_cardinality_columns"] and inferred_type != "id":
            recommendations.append({
                "column": column,
                "issue": "High cardinality",
                "severity": "medium",
                "recommendation": "Consider frequency encoding, grouping rare labels, or keeping as reference only.",
            })

        if inferred_type == "categorical":
            normalized_top = set(top_values[:5])
            if any(value in normalized_top for value in {"male ", "female ", "m", "f"}):
                recommendations.append({
                    "column": column,
                    "issue": "Potential inconsistent category labels",
                    "severity": "medium",
                    "recommendation": "Normalize category vocabulary before modeling.",
                })

        if column in profile_report["skewed_numeric_columns"]:
            recommendations.append({
                "column": column,
                "issue": "Skewed numeric distribution",
                "severity": "low",
                "recommendation": "Review log transform, winsorization, or robust scaling.",
            })

    row_missing_ratio = df.isna().mean(axis=1)
    rows_above_threshold = int((row_missing_ratio > 0.5).sum())
    if rows_above_threshold:
        recommendations.append({
            "column": "__row_level__",
            "issue": f"{rows_above_threshold} rows have >50% missing values",
            "severity": "high",
            "recommendation": "Remove or quarantine these rows before downstream modeling.",
        })

    if not recommendations:
        recommendations.append({
            "column": "__dataset__",
            "issue": "No major quality issues detected",
            "severity": "low",
            "recommendation": "Dataset is ready for ad-hoc analysis.",
        })

    return pd.DataFrame(recommendations)


def dataset_health_score(
    df: pd.DataFrame,
    type_report: Optional[pd.DataFrame] = None,
    profile_report: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Scores the dataset on completeness, duplication, outliers, and type stability.
    """
    if profile_report is None:
        profile_report = profile_dataset(df)
    if type_report is None:
        type_report = infer_column_types(df.astype("string"))

    total_cells = max(df.size, 1)
    missing_rate = df.isna().sum().sum() / total_cells
    duplicate_rate = df.duplicated().mean() if len(df) else 0.0

    numeric_columns = df.select_dtypes(include=["number"]).columns
    outlier_ratio = 0.0
    if len(numeric_columns) > 0 and len(df) > 0:
        ratios = []
        for column in numeric_columns:
            series = df[column].dropna()
            if len(series) < 5:
                continue
            q1 = series.quantile(0.25)
            q3 = series.quantile(0.75)
            iqr = q3 - q1
            if iqr == 0:
                continue
            outliers = ((series < (q1 - 1.5 * iqr)) | (series > (q3 + 1.5 * iqr))).mean()
            ratios.append(float(outliers))
        if ratios:
            outlier_ratio = float(np.mean(ratios))

    low_confidence_ratio = 0.0
    if not type_report.empty:
        low_confidence_ratio = float((type_report["confidence_score"] < 0.65).mean())

    completeness_score = max(0.0, 35.0 * (1 - missing_rate))
    uniqueness_score = max(0.0, 20.0 * (1 - duplicate_rate))
    outlier_score = max(0.0, 20.0 * (1 - min(outlier_ratio, 1.0)))
    type_score = max(0.0, 15.0 * (1 - min(low_confidence_ratio, 1.0)))
    structure_penalty = 0.0
    if profile_report["constant_columns"]:
        structure_penalty += min(5.0, len(profile_report["constant_columns"]) * 1.5)
    if profile_report["high_missing_columns"]:
        structure_penalty += min(5.0, len(profile_report["high_missing_columns"]) * 1.0)
    structure_score = max(0.0, 10.0 - structure_penalty)

    total_score = round(completeness_score + uniqueness_score + outlier_score + type_score + structure_score, 1)
    quality = "Excellent"
    if total_score < 60:
        quality = "Poor"
    elif total_score < 75:
        quality = "Fair"
    elif total_score < 90:
        quality = "Good"

    return {
        "score": float(total_score),
        "quality": quality,
        "components": {
            "missing_rate": float(round(missing_rate * 100, 2)),
            "duplicate_rate": float(round(duplicate_rate * 100, 2)),
            "outlier_rate": float(round(outlier_ratio * 100, 2)),
            "type_issue_rate": float(round(low_confidence_ratio * 100, 2)),
        },
    }


def run_data_preparation(
    df: pd.DataFrame,
    type_overrides: Optional[Dict[str, str]] = None,
    return_intermediate: bool = False,
) -> Dict[str, Any]:
    """
    Runs the full ingestion -> standardization -> profiling -> decision pipeline.
    """
    prep_logger.reset()

    ingestion_result = ingest_dataset(df)
    initial_type_report = infer_column_types(ingestion_result.standardized_df)
    resolved_type_report = resolve_type_overrides(initial_type_report, type_overrides)
    cleaned_df = clean_raw_data(ingestion_result.standardized_df, resolved_type_report)
    profile_report = profile_dataset(cleaned_df)
    recommendation_report = generate_cleaning_recommendations(cleaned_df, resolved_type_report, profile_report)
    health_score = dataset_health_score(cleaned_df, resolved_type_report, profile_report)

    result = {
        "cleaned_df": cleaned_df,
        "profile_report": profile_report,
        "recommendation_report": recommendation_report,
        "health_score": health_score,
        "type_inference_report": display_type_inference_report(resolved_type_report),
        "transformation_log": prep_logger.get_history(),
    }

    if return_intermediate:
        result["raw_df"] = ingestion_result.raw_df
        result["ingested_df"] = ingestion_result.standardized_df
        result["ingestion_metadata"] = ingestion_result.metadata

    return result
