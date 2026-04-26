# Module Guide: `ml_utils/type_inference.py`

## Stable User-Facing APIs

- `infer_column_types`
- `display_type_inference_report`
- `resolve_type_overrides`
- `get_inferred_type_map`
- Constants: `DATETIME_PATTERNS`

## Internal Helpers

- `_sample_non_null`
- `_normalize_text`
- `_clean_numeric_candidate`
- `_detect_boolean`
- `_detect_numeric`
- `_detect_datetime_patterns`
- `_detect_id`
- `_build_column_record`

## `_sample_non_null(series, sample_size=2000)`

- `Purpose`: Caps non-null sample size for faster inference.
- `When to use`: Large columns where full scan is expensive.
- `Why to use`: Improves speed while keeping representative signal.
- `Where in workflow`: Internal before pattern detection.
- `Inputs/outputs`: `Series, int -> Series`.
- `Example usage`:
```python
sample = _sample_non_null(df["event_time"], sample_size=2000)
```
- `Common pitfalls`: Rare patterns beyond sample may be missed.

## `_normalize_text(series)`

- `Purpose`: Lowercases and trims text, converting known missing tokens to `pd.NA`.
- `When to use`: Before boolean/date/token checks.
- `Why to use`: Avoids case and spacing noise.
- `Where in workflow`: Internal preprocessing helper.
- `Inputs/outputs`: `Series -> Series`.
- `Example usage`:
```python
norm = _normalize_text(df["status"])
```
- `Common pitfalls`: Domain terms matching missing tokens get nullified.

## `_clean_numeric_candidate(series)`

- `Purpose`: Removes commas/currency/percent signs for numeric parsing candidates.
- `When to use`: Before numeric score calculation.
- `Why to use`: Handles real-world formatted numeric strings.
- `Where in workflow`: Internal numeric detection.
- `Inputs/outputs`: `Series -> Series`.
- `Example usage`:
```python
clean = _clean_numeric_candidate(df["amount"])
```
- `Common pitfalls`: Converts `%` symbols away; interpretation is format-only at this stage.

## `_detect_boolean(series)`

- `Purpose`: Scores whether a column behaves like boolean text.
- `When to use`: During semantic type scoring.
- `Why to use`: Distinguishes flags from categoricals.
- `Where in workflow`: Internal scoring step.
- `Inputs/outputs`: `Series -> Tuple[float, List[str]]`.
- `Example usage`:
```python
score, patterns = _detect_boolean(df["is_active"])
```
- `Common pitfalls`: Mixed values can reduce confidence, producing categorical fallback.

## `_detect_numeric(series)`

- `Purpose`: Returns parse-success ratio for numeric conversion.
- `When to use`: During semantic type scoring.
- `Why to use`: Quantifies numeric-likeness robustly.
- `Where in workflow`: Internal scoring step.
- `Inputs/outputs`: `Series -> float`.
- `Example usage`:
```python
numeric_score = _detect_numeric(df["price"])
```
- `Common pitfalls`: High score does not guarantee business meaning is numeric.

## `_detect_datetime_patterns(series)`

- `Purpose`: Detects known datetime regex patterns and fallback parseability.
- `When to use`: During semantic type scoring for temporal fields.
- `Why to use`: Captures both strict and mixed date formats.
- `Where in workflow`: Internal scoring step.
- `Inputs/outputs`: `Series -> Tuple[float, List[str]]`.
- `Example usage`:
```python
dt_score, detected = _detect_datetime_patterns(df["date_col"])
```
- `Common pitfalls`: Ambiguous `dd/mm` vs `mm/dd` strings can still parse with mixed inference.

## `_detect_id(series, column_name)`

- `Purpose`: Scores whether a column is identifier-like using uniqueness + keyword heuristics.
- `When to use`: During semantic type scoring.
- `Why to use`: Separates IDs from numeric/categorical features.
- `Where in workflow`: Internal scoring step.
- `Inputs/outputs`: `Series, str -> float`.
- `Example usage`:
```python
id_score = _detect_id(df["customer_code"], "customer_code")
```
- `Common pitfalls`: Short but unique tokens may be suppressed unless keywords indicate ID semantics.

## `_build_column_record(column_name, inferred_type, confidence, detected_patterns, series)`

- `Purpose`: Builds standardized report row dictionary.
- `When to use`: When constructing inference DataFrame.
- `Why to use`: Keeps report schema consistent.
- `Where in workflow`: Internal assembly helper.
- `Inputs/outputs`: Multiple inputs -> `Dict[str, Any]`.
- `Example usage`:
```python
row = _build_column_record("price", "numeric", 0.97, ["numeric_like"], df["price"])
```
- `Common pitfalls`: Sample values are first non-null values, not randomized.

## `infer_column_types(df)`

- `Purpose`: Produces semantic type report with confidence and pattern hints.
- `When to use`: Immediately after ingestion or string casting.
- `Why to use`: Enables type-aware cleaning and human review.
- `Where in workflow`: Core inference phase.
- `Inputs/outputs`: `DataFrame -> DataFrame`.
- `Example usage`:
```python
type_report = infer_column_types(ingested_df)
```
- `Common pitfalls`: Low-confidence columns should be reviewed before enforced conversion.

## `display_type_inference_report(report)`

- `Purpose`: Returns notebook-friendly subset of type report fields.
- `When to use`: Human validation step.
- `Why to use`: Reduces noise while reviewing inference outcomes.
- `Where in workflow`: Between inference and override decisions.
- `Inputs/outputs`: `DataFrame -> DataFrame`.
- `Example usage`:
```python
display_type_inference_report(type_report)
```
- `Common pitfalls`: Hidden fields still exist in full report; do not discard source report if needed later.

## `resolve_type_overrides(report, overrides=None)`

- `Purpose`: Applies user-specified type corrections immutably.
- `When to use`: Whenever inferred types conflict with domain truth.
- `Why to use`: Locks critical columns to correct type and marks override provenance.
- `Where in workflow`: Right after review, before cleaning.
- `Inputs/outputs`: `DataFrame, Optional[Dict[str, str]] -> DataFrame`.
- `Example usage`:
```python
resolved = resolve_type_overrides(type_report, {"customer_id": "id", "order_date": "datetime"})
```
- `Common pitfalls`: Override keys must match `column_name` exactly after ingestion standardization.

## `get_inferred_type_map(report)`

- `Purpose`: Converts report table into `{column_name: inferred_type}` mapping.
- `When to use`: To pass type map into converters/cleaning logic.
- `Why to use`: Lightweight handoff format for per-column decisions.
- `Where in workflow`: Internal and user utility after type resolution.
- `Inputs/outputs`: `DataFrame -> Dict[str, str]`.
- `Example usage`:
```python
type_map = get_inferred_type_map(resolved)
```
- `Common pitfalls`: Empty report returns empty map silently.

