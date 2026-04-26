# Module Guide: `ml_data_prep` Facade

## Purpose

Provide convenience wrappers for fast ad-hoc workflows while preserving all granular APIs in `ml_utils` and `automation`.

## Exposed Objects

- `CleaningConfig`
- `load_cleaning_config`
- `quick_clean_report`
- `quick_engine_scan`

## Typical Usage

```python
import pandas as pd
from ml_data_prep import CleaningConfig, quick_clean_report

df = pd.read_csv("data/raw/Campaign_Mar_4_2026.csv")
cfg = CleaningConfig(type_overrides={"signup_date": "datetime"})
out = quick_clean_report(df, cfg)
```

## Notes

- This facade is additive and backward-compatible.
- Existing code using `ml_utils` and `automation` remains valid.
- Use `configs/sample_cleaning_config.yaml` with `load_cleaning_config` if you want lightweight config-driven runs.

