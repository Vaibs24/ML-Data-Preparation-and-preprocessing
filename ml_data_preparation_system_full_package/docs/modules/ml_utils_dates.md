# Module Guide: `ml_utils/dates.py`

## Stable User-Facing APIs

- `extract_date_features`
- `calculate_time_since`

## `extract_date_features(df, columns, drop_original=False)`

- `Purpose`: Creates derived calendar features from datetime columns.
- `When to use`: Temporal feature engineering for models or analytics.
- `Why to use`: Exposes seasonality/week-pattern signals.
- `Where in workflow`: Feature engineering after datetime parsing.
- `Inputs/outputs`: `DataFrame, List[str], bool -> DataFrame`.
- `Example usage`:
```python
df2 = extract_date_features(df, ["order_date"], drop_original=False)
```
- `Common pitfalls`: Non-parseable values become `NaT`, reducing derived feature completeness.

## `calculate_time_since(df, col, reference_date=None, unit='D', new_col_name=None)`

- `Purpose`: Computes elapsed time from date column to reference date.
- `When to use`: Recency features (`days_since_last_purchase`, etc.).
- `Why to use`: Recency often has strong predictive power.
- `Where in workflow`: Feature engineering after datetime parsing.
- `Inputs/outputs`: `DataFrame, str, Optional[Timestamp], str, Optional[str] -> DataFrame`.
- `Example usage`:
```python
df2 = calculate_time_since(df, "last_seen_at", unit="D", new_col_name="days_since_seen")
```
- `Common pitfalls`: Default reference date is max date in the column, not current system date.

