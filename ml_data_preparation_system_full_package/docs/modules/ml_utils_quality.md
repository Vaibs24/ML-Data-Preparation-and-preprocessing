# Module Guide: `ml_utils/quality.py`

## Stable User-Facing APIs

- `dataset_health_score`

## Internal/Compatibility Note

- This function wraps `ml_utils.data_preparation.dataset_health_score` and returns both canonical and legacy key names.

## `dataset_health_score(df, type_report=None, profile_report=None)`

- `Purpose`: Provides backward-compatible health score dictionary.
- `When to use`: Legacy reporting tools plus modern pipeline integration.
- `Why to use`: Keeps old consumers alive while exposing canonical keys.
- `Where in workflow`: Final quality scoring stage.
- `Inputs/outputs`: `DataFrame, Optional[DataFrame], Optional[Dict] -> Dict`.
- `Example usage`:
```python
health = dataset_health_score(df, type_report=type_report, profile_report=profile_report)
health["Total_Score_100"], health["score"]
```
- `Common pitfalls`: Both key families are present; standardize downstream usage to one style.

