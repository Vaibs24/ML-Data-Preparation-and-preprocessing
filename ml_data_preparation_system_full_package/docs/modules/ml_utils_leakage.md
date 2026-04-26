# Module Guide: `ml_utils/leakage.py`

## Stable User-Facing APIs

- `detect_target_leakage`
- `detect_entity_overlap`
- `detect_temporal_leakage_risk`

## `detect_target_leakage(df, target_col, correlation_threshold=0.90)`

- `Purpose`: Flags highly correlated numeric features with target.
- `When to use`: Supervised model feature screening.
- `Why to use`: Early detection of suspicious proxy/label leakage.
- `Where in workflow`: Validation before model training.
- `Inputs/outputs`: `DataFrame, str, float -> List[Dict]`.
- `Example usage`:
```python
leaks = detect_target_leakage(df, "churn", correlation_threshold=0.9)
```
- `Common pitfalls`: Works only for numeric target correlation checks.

## `detect_entity_overlap(train_df, test_df, entity_id_col)`

- `Purpose`: Measures overlap of entity IDs between train and test sets.
- `When to use`: Generalization checks for unseen-entity evaluation.
- `Why to use`: Prevents optimistic performance from shared entities.
- `Where in workflow`: Dataset split validation.
- `Inputs/outputs`: `DataFrame, DataFrame, str -> Dict`.
- `Example usage`:
```python
overlap = detect_entity_overlap(train_df, test_df, "customer_id")
```
- `Common pitfalls`: Assumes `entity_id_col` exists in both DataFrames.

## `detect_temporal_leakage_risk(df, datetime_col, feature_cols)`

- `Purpose`: Returns warning scaffold for temporal leakage review.
- `When to use`: Time-dependent prediction problems.
- `Why to use`: Prompts explicit feature timestamp validation.
- `Where in workflow`: Model-readiness validation.
- `Inputs/outputs`: `DataFrame, str, List[str] -> Dict`.
- `Example usage`:
```python
risk = detect_temporal_leakage_risk(df, "event_time", ["future_flag", "updated_balance"])
```
- `Common pitfalls`: This is advisory text, not automated leakage proof.

