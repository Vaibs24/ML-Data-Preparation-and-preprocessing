# Module Guide: `ml_utils/drift.py`

## Stable User-Facing APIs

- `detect_schema_drift`
- `detect_distributional_drift`

## `detect_schema_drift(train_df, test_df)`

- `Purpose`: Detects missing/new columns and dtype mismatches.
- `When to use`: Train-vs-inference dataset contract checks.
- `Why to use`: Catch structural drift before scoring failures.
- `Where in workflow`: Pre-inference monitoring.
- `Inputs/outputs`: `DataFrame, DataFrame -> Dict`.
- `Example usage`:
```python
schema = detect_schema_drift(train_df, test_df)
```
- `Common pitfalls`: Dtype mismatch is strict pandas dtype equality.

## `detect_distributional_drift(train_df, test_df, columns=None, p_value_threshold=0.05)`

- `Purpose`: Uses Kolmogorov-Smirnov test for numeric distribution drift.
- `When to use`: Monitoring numerical feature stability across datasets.
- `Why to use`: Statistical signal for distribution shift.
- `Where in workflow`: Data drift monitoring.
- `Inputs/outputs`: `DataFrame, DataFrame, Optional[List[str]], float -> Dict`.
- `Example usage`:
```python
dist = detect_distributional_drift(train_df, test_df, columns=["age", "income"], p_value_threshold=0.01)
```
- `Common pitfalls`: Only common numeric columns are tested.

