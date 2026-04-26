# Module Guide: `ml_utils/missing.py`

## Stable User-Facing APIs

- `get_missing_report`
- `get_row_missing_density`
- `add_missing_indicators`
- `impute_simple`
- `impute_knn`
- `impute_iterative`
- `drop_high_missing_columns`
- `missing_summary`

## `get_missing_report(df)`

- `Purpose`: Returns missing count and percentage by column.
- `When to use`: Initial null audit and before imputation strategy.
- `Why to use`: Quantifies missingness severity.
- `Where in workflow`: Diagnostics phase.
- `Inputs/outputs`: `DataFrame -> DataFrame`.
- `Example usage`:
```python
report = get_missing_report(df)
```
- `Common pitfalls`: Only columns with missing values are returned.

## `get_row_missing_density(df)`

- `Purpose`: Summarizes row-level missing density statistics.
- `When to use`: Decide whether rows should be dropped/quarantined.
- `Why to use`: Column stats alone can hide row-wise concentration.
- `Where in workflow`: Diagnostics phase.
- `Inputs/outputs`: `DataFrame -> Dict`.
- `Example usage`:
```python
density = get_row_missing_density(df)
```
- `Common pitfalls`: Threshold is fixed at 20% of column count.

## `add_missing_indicators(df, columns=None)`

- `Purpose`: Adds binary `_is_missing` feature columns.
- `When to use`: When missingness itself is predictive.
- `Why to use`: Preserve missing-value signal after imputation.
- `Where in workflow`: Before imputation/modeling.
- `Inputs/outputs`: `DataFrame, Optional[List[str]] -> DataFrame`.
- `Example usage`:
```python
df2 = add_missing_indicators(df, columns=["income", "city"])
```
- `Common pitfalls`: Adds extra columns that can inflate feature count quickly.

## `impute_simple(df, columns, strategy='mean', fill_value=None)`

- `Purpose`: Applies mean/median/mode/constant imputation.
- `When to use`: Fast baseline imputation.
- `Why to use`: Transparent and computationally cheap.
- `Where in workflow`: Cleaning phase.
- `Inputs/outputs`: `DataFrame, List[str], str, Any -> DataFrame`.
- `Example usage`:
```python
df2 = impute_simple(df, ["age"], strategy="median")
```
- `Common pitfalls`: Mean/median only apply to numeric dtypes.

## `impute_knn(df, columns, n_neighbors=5)`

- `Purpose`: Multivariate KNN imputation on numeric columns.
- `When to use`: Moderate missingness with correlated numeric predictors.
- `Why to use`: Uses neighborhood context beyond single-column stats.
- `Where in workflow`: Advanced imputation phase.
- `Inputs/outputs`: `DataFrame, List[str], int -> DataFrame`.
- `Example usage`:
```python
df2 = impute_knn(df, ["income", "spend"], n_neighbors=7)
```
- `Common pitfalls`: Imputer fits all numeric columns, not only target list.

## `impute_iterative(df, columns, max_iter=10)`

- `Purpose`: MICE-style iterative multivariate imputation.
- `When to use`: Complex numeric relationships and non-trivial missingness.
- `Why to use`: Captures feature interactions during imputation.
- `Where in workflow`: Advanced imputation phase.
- `Inputs/outputs`: `DataFrame, List[str], int -> DataFrame`.
- `Example usage`:
```python
df2 = impute_iterative(df, ["income", "balance"], max_iter=15)
```
- `Common pitfalls`: More computationally expensive than simple/KNN methods.

## `drop_high_missing_columns(df, threshold=0.5)`

- `Purpose`: Drops columns whose missing ratio exceeds threshold.
- `When to use`: Features are mostly empty and weakly salvageable.
- `Why to use`: Simplifies schema and improves data quality.
- `Where in workflow`: Early structural cleaning.
- `Inputs/outputs`: `DataFrame, float -> DataFrame`.
- `Example usage`:
```python
df2 = drop_high_missing_columns(df, threshold=0.6)
```
- `Common pitfalls`: Strict `>` threshold means exactly 50% missing is retained when threshold is `0.5`.

## `missing_summary(df)`

- `Purpose`: Prints human-readable missing report.
- `When to use`: Notebook quick checks.
- `Why to use`: Fast interactive debugging.
- `Where in workflow`: Ad-hoc diagnostics.
- `Inputs/outputs`: `DataFrame -> DataFrame`.
- `Example usage`:
```python
missing_summary(df)
```
- `Common pitfalls`: Prints output directly, which is less suitable for production logs.

