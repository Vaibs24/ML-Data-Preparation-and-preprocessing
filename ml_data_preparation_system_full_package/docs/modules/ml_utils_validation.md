# Module Guide: `ml_utils/validation.py`

## Stable User-Facing APIs

- `check_schema`
- `check_primary_key`
- `validate_numeric_range`

## `check_schema(df, expected_columns)`

- `Purpose`: Validates actual vs expected column set.
- `When to use`: Dataset contract checks in pipelines.
- `Why to use`: Detect missing or unexpected columns early.
- `Where in workflow`: Pre-clean input validation.
- `Inputs/outputs`: `DataFrame, List[str] -> Dict`.
- `Example usage`:
```python
result = check_schema(df, ["id", "amount", "date"])
```
- `Common pitfalls`: Checks set equality only, not column order.

## `check_primary_key(df, columns)`

- `Purpose`: Checks uniqueness of one or more key columns.
- `When to use`: Entity integrity validation.
- `Why to use`: Duplicate keys can break joins and model leakage assumptions.
- `Where in workflow`: Structural validation.
- `Inputs/outputs`: `DataFrame, List[str] -> Dict`.
- `Example usage`:
```python
pk_report = check_primary_key(df, ["customer_id", "order_id"])
```
- `Common pitfalls`: Null handling follows pandas duplicate logic.

## `validate_numeric_range(df, column, min_val=None, max_val=None)`

- `Purpose`: Counts numeric values outside provided bounds.
- `When to use`: Business-rule range enforcement.
- `Why to use`: Detect invalid values like negative age or impossible percentages.
- `Where in workflow`: Validation before modeling/reporting.
- `Inputs/outputs`: `DataFrame, str, Optional[float], Optional[float] -> Dict`.
- `Example usage`:
```python
range_report = validate_numeric_range(df, "age", min_val=0, max_val=120)
```
- `Common pitfalls`: Function assumes numeric-comparable column values.

