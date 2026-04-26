# Module Guide: `ml_utils/scaling.py`

## Stable User-Facing APIs

- `standard_scale`
- `robust_scale`

## `standard_scale(train_df, columns, test_df=None)`

- `Purpose`: Applies standard scaling (zero mean, unit variance).
- `When to use`: Models sensitive to feature scale (linear models, SVM, KNN).
- `Why to use`: Stabilizes optimization and coefficient comparability.
- `Where in workflow`: Post-feature-engineering numeric transform.
- `Inputs/outputs`: `DataFrame, List[str], Optional[DataFrame] -> DataFrame or Tuple[DataFrame, DataFrame]`.
- `Example usage`:
```python
train_scaled, test_scaled = standard_scale(train_df, ["x1", "x2"], test_df=test_df)
```
- `Common pitfalls`: Return type changes if `test_df` is omitted.

## `robust_scale(train_df, columns, test_df=None)`

- `Purpose`: Scales with median and IQR to reduce outlier influence.
- `When to use`: Heavy-tailed numeric features or residual outliers.
- `Why to use`: More stable than standard scaling under extreme values.
- `Where in workflow`: Post-feature-engineering numeric transform.
- `Inputs/outputs`: `DataFrame, List[str], Optional[DataFrame] -> DataFrame or Tuple[DataFrame, DataFrame]`.
- `Example usage`:
```python
train_scaled = robust_scale(train_df, ["income", "balance"])
```
- `Common pitfalls`: Fit always occurs on `train_df`; do not pass combined train+test data.

