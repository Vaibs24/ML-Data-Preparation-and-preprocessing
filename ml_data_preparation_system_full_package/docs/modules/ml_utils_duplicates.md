# Module Guide: `ml_utils/duplicates.py`

## Stable User-Facing APIs

- `duplicate_report`
- `drop_duplicates`

## `duplicate_report(df, subset=None)`

- `Purpose`: Computes duplicate-row diagnostics.
- `When to use`: Data quality audit and dedup strategy planning.
- `Why to use`: Quantifies impact before dropping rows.
- `Where in workflow`: Structural cleaning diagnostics.
- `Inputs/outputs`: `DataFrame, Optional[List[str]] -> Dict`.
- `Example usage`:
```python
report = duplicate_report(df, subset=["customer_id", "order_date"])
```
- `Common pitfalls`: `rows_involved_in_duplicates` counts all duplicate members, not only rows to drop.

## `drop_duplicates(df, subset=None, keep='first')`

- `Purpose`: Drops duplicate rows and logs row-drop metrics.
- `When to use`: After duplicate policy decision.
- `Why to use`: Removes repeated records safely with traceability.
- `Where in workflow`: Structural cleaning action stage.
- `Inputs/outputs`: `DataFrame, Optional[List[str]], str -> DataFrame`.
- `Example usage`:
```python
df2 = drop_duplicates(df, subset=["customer_id", "order_date"], keep="first")
```
- `Common pitfalls`: `keep` semantics follow pandas; choose `first`, `last`, or `False` intentionally.

