# Module Guide: `ml_utils/data_preparation.py`

## Stable User-Facing APIs

- `IngestionResult`
- `ingest_dataset`
- `clean_raw_data`
- `profile_dataset`
- `generate_cleaning_recommendations`
- `dataset_health_score`
- `run_data_preparation`

## Internal Helpers

- `_make_unique_column_names`
- `_standardize_column_name`
- `_global_strip`
- `_replace_missing_patterns`
- `_normalize_text_columns`
- `_convert_numeric_like`
- `_convert_boolean_like`
- `_convert_datetime_like`

## `IngestionResult`

- `Purpose`: Container for ingestion outputs.
- `When to use`: Whenever you need both original and standardized forms.
- `Why to use`: Prevents accidental raw-data loss and carries metadata.
- `Where in workflow`: First step after loading a DataFrame.
- `Inputs/outputs`: Stores `raw_df`, `standardized_df`, `metadata`.
- `Example usage`:
```python
result = ingest_dataset(df)
result.raw_df, result.standardized_df, result.metadata
```
- `Common pitfalls`: Treating `raw_df` as cleaned data.

## `_make_unique_column_names(columns)`

- `Purpose`: Ensures duplicate column names become unique with suffixes.
- `When to use`: During schema normalization.
- `Why to use`: Duplicate names break downstream column-level processing.
- `Where in workflow`: Internal during ingestion.
- `Inputs/outputs`: `List[str] -> List[str]`.
- `Example usage`:
```python
_make_unique_column_names(["a", "a", "b"])  # ["a", "a_1", "b"]
```
- `Common pitfalls`: Assuming order-independent behavior.

## `_standardize_column_name(name)`

- `Purpose`: Normalizes any column label into lowercase snake-case.
- `When to use`: Raw files with spaces/symbols/inconsistent names.
- `Why to use`: Standard names reduce transformation errors.
- `Where in workflow`: Internal during ingestion.
- `Inputs/outputs`: `Any -> str`.
- `Example usage`:
```python
_standardize_column_name("Order Date (UTC)")  # "order_date_utc"
```
- `Common pitfalls`: Distinct original names may normalize to same token, requiring unique suffixing later.

## `_global_strip(df)`

- `Purpose`: Trims surrounding whitespace from all columns after casting to string.
- `When to use`: Inputs with padded fields.
- `Why to use`: Prevents false category/type differences.
- `Where in workflow`: Internal pre-clean step.
- `Inputs/outputs`: `DataFrame -> DataFrame`.
- `Example usage`:
```python
df2 = _global_strip(df.astype("string"))
```
- `Common pitfalls`: Converts values to string representation before stripping.

## `_replace_missing_patterns(df)`

- `Purpose`: Converts tokens like `NA`, `?`, `unknown`, `null` into `pd.NA`.
- `When to use`: String-first normalization phase.
- `Why to use`: Standard missing representation is required for imputation and profiling.
- `Where in workflow`: Internal cleaning core.
- `Inputs/outputs`: `DataFrame -> DataFrame`.
- `Example usage`:
```python
clean = _replace_missing_patterns(df)
```
- `Common pitfalls`: Domain-valid string values like `"unknown"` will be treated as missing.

## `_normalize_text_columns(df, type_map)`

- `Purpose`: Lowercases columns inferred as `categorical` or `id`.
- `When to use`: Before encoding or cardinality checks.
- `Why to use`: Normalizes inconsistent text casing.
- `Where in workflow`: Internal type-aware cleaning.
- `Inputs/outputs`: `DataFrame, Dict[str, str] -> DataFrame`.
- `Example usage`:
```python
norm = _normalize_text_columns(df, {"city": "categorical"})
```
- `Common pitfalls`: IDs become lowercase strings, which may matter for case-sensitive systems.

## `_convert_numeric_like(series)`

- `Purpose`: Converts numeric-looking strings to nullable float with currency/comma/percent handling.
- `When to use`: Type-inferred numeric columns stored as text.
- `Why to use`: Supports mixed raw forms such as `"1,200"`, `"$99"`, `"45%"`.
- `Where in workflow`: Internal inside `clean_raw_data`.
- `Inputs/outputs`: `Series -> Series(Float64)`.
- `Example usage`:
```python
s = _convert_numeric_like(pd.Series(["1,000", "$20", "5%"]))
```
- `Common pitfalls`: Percent values are converted to fractions (`5% -> 0.05`).

## `_convert_boolean_like(series)`

- `Purpose`: Maps common textual flags (`yes/no`, `1/0`, `t/f`) to nullable boolean.
- `When to use`: Type-inferred boolean columns.
- `Why to use`: Avoids manual mapping and inconsistent boolean encoding.
- `Where in workflow`: Internal inside `clean_raw_data`.
- `Inputs/outputs`: `Series -> Series(boolean)`.
- `Example usage`:
```python
_convert_boolean_like(pd.Series(["yes", "no", "1", "0"]))
```
- `Common pitfalls`: Unexpected tokens become missing values.

## `_convert_datetime_like(series, detected_patterns=None)`

- `Purpose`: Parses datetime using inferred pattern hints then mixed fallback.
- `When to use`: Type-inferred datetime columns with varied formats.
- `Why to use`: Improves parse success while preserving robustness.
- `Where in workflow`: Internal inside `clean_raw_data`.
- `Inputs/outputs`: `Series, Optional[List[str]] -> Series(datetime64[ns])`.
- `Example usage`:
```python
_convert_datetime_like(pd.Series(["2026-01-31"]), ["yyyy-mm-dd"])
```
- `Common pitfalls`: Ambiguous day/month formats may still parse unexpectedly.

## `ingest_dataset(df)`

- `Purpose`: Safe ingestion that copies raw data and standardizes schema.
- `When to use`: At pipeline entry for any raw dataset.
- `Why to use`: Maintains raw snapshot and predictable column names.
- `Where in workflow`: First major pipeline stage.
- `Inputs/outputs`: `DataFrame -> IngestionResult`.
- `Example usage`:
```python
ingested = ingest_dataset(df)
standard_df = ingested.standardized_df
```
- `Common pitfalls`: Expecting type inference in this step; ingestion is mostly structural.

## `clean_raw_data(df, type_report=None)`

- `Purpose`: Performs type-aware cleaning and conversion on string-first dataset.
- `When to use`: After type inference and optional overrides.
- `Why to use`: Aligns numeric, boolean, datetime, and text normalization in one function.
- `Where in workflow`: Core transformation stage.
- `Inputs/outputs`: `DataFrame, Optional[DataFrame] -> DataFrame`.
- `Example usage`:
```python
report = infer_column_types(df.astype("string"))
cleaned = clean_raw_data(df, report)
```
- `Common pitfalls`: Passing unresolved/incorrect type report can force wrong conversions.

## `profile_dataset(df)`

- `Purpose`: Generates compact per-column and dataset-level profile signals.
- `When to use`: After basic cleaning before model prep decisions.
- `Why to use`: Surfaces high missingness, cardinality, constant columns, skewness.
- `Where in workflow`: Diagnostics stage.
- `Inputs/outputs`: `DataFrame -> Dict[str, Any]`.
- `Example usage`:
```python
profile = profile_dataset(cleaned_df)
```
- `Common pitfalls`: Skewness only computed for numeric columns with enough non-null values.

## `generate_cleaning_recommendations(df, type_report=None, profile_report=None)`

- `Purpose`: Creates structured recommendation table by issue severity.
- `When to use`: After profile and type inference.
- `Why to use`: Converts diagnostics into actionable cleaning steps.
- `Where in workflow`: Decision support stage.
- `Inputs/outputs`: `DataFrame, Optional[DataFrame], Optional[Dict] -> DataFrame`.
- `Example usage`:
```python
recs = generate_cleaning_recommendations(cleaned_df, type_report=report, profile_report=profile)
```
- `Common pitfalls`: Recommendations are heuristic and should be reviewed with domain context.

## `dataset_health_score(df, type_report=None, profile_report=None)`

- `Purpose`: Computes weighted score from completeness, uniqueness, outliers, type confidence, structure.
- `When to use`: For dataset quality baselining and trend tracking.
- `Why to use`: Provides single metric plus diagnostic components.
- `Where in workflow`: Final quality check before modeling.
- `Inputs/outputs`: `DataFrame, Optional[DataFrame], Optional[Dict] -> Dict`.
- `Example usage`:
```python
score = dataset_health_score(cleaned_df, type_report=report, profile_report=profile)
```
- `Common pitfalls`: Scores are relative heuristics, not statistical guarantees.

## `run_data_preparation(df, type_overrides=None, return_intermediate=False)`

- `Purpose`: End-to-end orchestration for ingestion, inference, cleaning, profiling, recommendations, health score.
- `When to use`: Quick standardized preparation in one call.
- `Why to use`: Reduces notebook boilerplate and keeps output structure consistent.
- `Where in workflow`: Main one-stop entry point.
- `Inputs/outputs`: `DataFrame, Optional[Dict[str, str]], bool -> Dict[str, Any]`.
- `Example usage`:
```python
out = run_data_preparation(df, type_overrides={"signup_date": "datetime"}, return_intermediate=True)
cleaned_df = out["cleaned_df"]
```
- `Common pitfalls`: Intermediate objects (`raw_df`, `ingested_df`) only appear when `return_intermediate=True`.

