# Module Guide: `ml_utils/outliers.py`

## Stable User-Facing APIs

- `detect_iqr_outliers`
- `detect_zscore_outliers`
- `detect_isolation_forest`
- `detect_lof_outliers`
- `treat_outliers_capping`
- `treat_outliers_dropping`
- `get_outlier_report`
- `detect_iqr_outliers_legacy`

## `detect_iqr_outliers(df, columns=None, multiplier=1.5)`

- `Purpose`: Finds univariate outliers using IQR rule.
- `When to use`: Skewed distributions or robust baseline outlier detection.
- `Why to use`: Distribution-agnostic and easy to interpret.
- `Where in workflow`: Diagnostics before treatment.
- `Inputs/outputs`: `DataFrame, Optional[List[str]], float -> Dict[str, Series[bool]]`.
- `Example usage`:
```python
masks = detect_iqr_outliers(df, columns=["amount"], multiplier=1.5)
```
- `Common pitfalls`: Can over-flag naturally heavy-tailed features.

## `detect_zscore_outliers(df, columns=None, threshold=3.0)`

- `Purpose`: Flags values beyond z-score threshold.
- `When to use`: Approximately normal numeric features.
- `Why to use`: Standard statistical baseline.
- `Where in workflow`: Diagnostics before treatment.
- `Inputs/outputs`: `DataFrame, Optional[List[str]], float -> Dict[str, Series[bool]]`.
- `Example usage`:
```python
masks = detect_zscore_outliers(df, threshold=3.0)
```
- `Common pitfalls`: Sensitive to non-normal/skewed distributions.

## `detect_isolation_forest(df, columns=None, contamination='auto')`

- `Purpose`: Detects multivariate anomalies at row level.
- `When to use`: Multi-feature anomaly detection with nonlinear interactions.
- `Why to use`: Captures global anomaly structure better than univariate rules.
- `Where in workflow`: Advanced diagnostics.
- `Inputs/outputs`: `DataFrame, Optional[List[str]], str|float -> Series[bool]`.
- `Example usage`:
```python
mask = detect_isolation_forest(df, columns=["x1", "x2"], contamination=0.05)
```
- `Common pitfalls`: Rows with NaNs in selected columns are excluded from fit and default to `False` in output mask.

## `detect_lof_outliers(df, columns=None, n_neighbors=20)`

- `Purpose`: Uses Local Outlier Factor for local-density anomalies.
- `When to use`: Local neighborhoods matter more than global shape.
- `Why to use`: Detects local sparse points that global methods may miss.
- `Where in workflow`: Advanced diagnostics.
- `Inputs/outputs`: `DataFrame, Optional[List[str]], int -> Series[bool]`.
- `Example usage`:
```python
mask = detect_lof_outliers(df, n_neighbors=25)
```
- `Common pitfalls`: Requires complete numeric rows for selected columns.

## `treat_outliers_capping(df, columns, method='iqr', **kwargs)`

- `Purpose`: Winsorizes extreme values to statistical bounds.
- `When to use`: Keep row count while controlling extreme influence.
- `Why to use`: Stabilizes downstream models sensitive to extremes.
- `Where in workflow`: Treatment stage.
- `Inputs/outputs`: `DataFrame, List[str], str, kwargs -> DataFrame`.
- `Example usage`:
```python
df2 = treat_outliers_capping(df, ["amount"], method="quantile", lower_q=0.01, upper_q=0.99)
```
- `Common pitfalls`: `method='iqr'` and `method='quantile'` have different parameter names.

## `treat_outliers_dropping(df, combined_mask)`

- `Purpose`: Drops rows flagged by an outlier mask.
- `When to use`: Severe anomalies likely to be data errors.
- `Why to use`: Removes potentially harmful outlier records.
- `Where in workflow`: Treatment stage.
- `Inputs/outputs`: `DataFrame, Series[bool] -> DataFrame`.
- `Example usage`:
```python
df2 = treat_outliers_dropping(df, combined_mask=mask)
```
- `Common pitfalls`: Ensure mask index aligns with DataFrame index.

## `get_outlier_report(df)`

- `Purpose`: Builds compact outlier summary for automation reports.
- `When to use`: Need quick anomalies overview, not raw masks.
- `Why to use`: Produces report-friendly aggregate signals.
- `Where in workflow`: Reporting stage.
- `Inputs/outputs`: `DataFrame -> Dict`.
- `Example usage`:
```python
report = get_outlier_report(df)
```
- `Common pitfalls`: Report key for multivariate anomalies is `total_multivariate_anomalies_IForest`.

## `detect_iqr_outliers_legacy(df)`

- `Purpose`: Prints old-style IQR report for backward notebook compatibility.
- `When to use`: Legacy template notebooks expecting console output.
- `Why to use`: Avoids immediate breakage of older flows.
- `Where in workflow`: Legacy diagnostics only.
- `Inputs/outputs`: `DataFrame -> None`.
- `Example usage`:
```python
detect_iqr_outliers_legacy(df)
```
- `Common pitfalls`: Returns nothing; use `detect_iqr_outliers` for programmatic use.

