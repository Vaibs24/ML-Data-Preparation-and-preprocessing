# Module Guide: `ml_utils/encoding.py`

## Stable User-Facing APIs

- `frequency_encode`
- `target_encode`

## `frequency_encode(df, columns)`

- `Purpose`: Adds frequency-encoded columns based on value proportions.
- `When to use`: High-cardinality categoricals with tree models or baseline encoding.
- `Why to use`: Compact signal without large one-hot expansion.
- `Where in workflow`: Feature engineering before scaling/model fit.
- `Inputs/outputs`: `DataFrame, List[str] -> DataFrame`.
- `Example usage`:
```python
df2 = frequency_encode(df, ["city", "device_type"])
```
- `Common pitfalls`: Encoded values depend on source data distribution and can drift over time.

## `target_encode(train_df, target_col, columns, test_df=None)`

- `Purpose`: Target-encodes categories using `category_encoders.TargetEncoder`.
- `When to use`: Supervised setup with high-cardinality categoricals.
- `Why to use`: Captures target-conditioned category signal compactly.
- `Where in workflow`: Training-time feature preparation.
- `Inputs/outputs`: `DataFrame, str, List[str], Optional[DataFrame] -> DataFrame or Tuple[DataFrame, DataFrame]`.
- `Example usage`:
```python
train_enc, test_enc = target_encode(train_df, "target", ["city"], test_df=test_df)
```
- `Common pitfalls`: Return type changes by input (`test_df` provided vs omitted).
- `Common pitfalls`: Requires `category_encoders` dependency, which is not listed in the current `requirements.txt`.
- `Common pitfalls`: Use only training target to avoid leakage.

