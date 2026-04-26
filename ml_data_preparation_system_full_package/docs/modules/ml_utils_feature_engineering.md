# Module Guide: `ml_utils/feature_engineering.py`

## Stable User-Facing APIs

- `create_interaction`
- `log_transform`
- `bin_numeric`

## `create_interaction(df, col1, col2, operation='*')`

- `Purpose`: Creates arithmetic interaction feature from two numeric columns.
- `When to use`: Need composite signals (`price * quantity`, ratio-like forms).
- `Why to use`: Captures relationships not visible in independent features.
- `Where in workflow`: Feature engineering stage.
- `Inputs/outputs`: `DataFrame, str, str, str -> DataFrame`.
- `Example usage`:
```python
df2 = create_interaction(df, "price", "quantity", operation="*")
```
- `Common pitfalls`: Division operation replaces zero denominators with `NaN`.

## `log_transform(df, columns)`

- `Purpose`: Applies `log1p` transform to reduce right skew.
- `When to use`: Highly skewed positive-like numeric features.
- `Why to use`: Improves linearity and model stability.
- `Where in workflow`: Numeric feature transformation.
- `Inputs/outputs`: `DataFrame, List[str] -> DataFrame`.
- `Example usage`:
```python
df2 = log_transform(df, ["income", "transaction_count"])
```
- `Common pitfalls`: Negative values are shifted by column minimum before log transform.

## `bin_numeric(df, column, bins, labels=None)`

- `Purpose`: Quantile-bins numeric column into discrete categories.
- `When to use`: Need ordinal buckets or robust nonlinear feature representation.
- `Why to use`: Reduces noise and can improve interpretability.
- `Where in workflow`: Feature engineering for tree/scorecard-style workflows.
- `Inputs/outputs`: `DataFrame, str, int, Optional[List[str]] -> DataFrame`.
- `Example usage`:
```python
df2 = bin_numeric(df, "age", bins=5)
```
- `Common pitfalls`: Repeated values can force fewer bins when `duplicates='drop'`.

