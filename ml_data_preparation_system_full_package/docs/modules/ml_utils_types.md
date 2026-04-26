# Module Guide: `ml_utils/types.py`

## Stable User-Facing APIs

- `infer_and_convert_types`
- `parse_datetimes`
- `normalize_booleans`
- `optimize_memory`

## `infer_and_convert_types(df)`

- `Purpose`: Applies `pandas.convert_dtypes()` and logs dtype changes.
- `When to use`: After basic cleanup to get nullable modern dtypes.
- `Why to use`: Better dtype fidelity and null handling.
- `Where in workflow`: Early type normalization.
- `Inputs/outputs`: `DataFrame -> DataFrame`.
- `Example usage`:
```python
df2 = infer_and_convert_types(df)
```
- `Common pitfalls`: Conversion is heuristic and may differ from semantic expectations.

## `parse_datetimes(df, columns=None)`

- `Purpose`: Parses selected or inferred date/time columns to datetime.
- `When to use`: Raw text dates need conversion.
- `Why to use`: Enables temporal math and feature extraction.
- `Where in workflow`: Type conversion before date features.
- `Inputs/outputs`: `DataFrame, Optional[List[str]] -> DataFrame`.
- `Example usage`:
```python
df2 = parse_datetimes(df, columns=["order_date"])
```
- `Common pitfalls`: Auto-detected columns rely on `date`/`time` in column names.

## `normalize_booleans(df, columns, true_vals=[...], false_vals=[...])`

- `Purpose`: Converts text flags to boolean values.
- `When to use`: Boolean-like columns stored as strings.
- `Why to use`: Standardizes True/False representation.
- `Where in workflow`: Type conversion before modeling.
- `Inputs/outputs`: `DataFrame, List[str], List[str], List[str] -> DataFrame`.
- `Example usage`:
```python
df2 = normalize_booleans(df, columns=["is_active"], true_vals=["yes", "y"], false_vals=["no", "n"])
```
- `Common pitfalls`: Casts final column to `bool`, which can coerce unexpected values.

## `optimize_memory(df)`

- `Purpose`: Downcasts numeric columns to smaller numeric types when safe.
- `When to use`: Large datasets or memory-constrained environments.
- `Why to use`: Lower memory usage and faster processing.
- `Where in workflow`: Post-clean optimization.
- `Inputs/outputs`: `DataFrame -> DataFrame`.
- `Example usage`:
```python
df2 = optimize_memory(df)
```
- `Common pitfalls`: Float downcast to `float32` may reduce precision for sensitive finance/science use-cases.

