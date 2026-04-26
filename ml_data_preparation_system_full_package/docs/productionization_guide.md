# Productionization Guide

This document summarizes the production-ready package organization and extension points.

## Refactored Folder Structure

```text
ml_data_preparation_system_full_package/
  automation/
    __init__.py
    dataset_intelligence_engine.py
    data_health_report.py
    data_drift_detector.py
  ml_utils/
    __init__.py
    data_preparation.py
    type_inference.py
    missing.py
    outliers.py
    profiling.py
    categories.py
    dates.py
    types.py
    encoding.py
    scaling.py
    duplicates.py
    validation.py
    feature_engineering.py
    leakage.py
    drift.py
    business_rules.py
    quality.py
    logging_utils.py
  ml_data_prep/
    __init__.py
    ad_hoc.py
    config.py
  configs/
    sample_cleaning_config.yaml
  docs/
    index.md
    modules/*.md
    migration_guide.md
    notebook_workflow_guide.md
    productionization_guide.md
  notebooks/
    interactive_cleaning_playground.ipynb
    master_ad_hoc_cleaning_interface.ipynb
  pyproject.toml
  requirements.txt
  setup.py
  README.md
```

## Key Module Code Samples

### Convenience Facade

```python
from ml_data_prep import quick_clean_report, CleaningConfig

cfg = CleaningConfig(type_overrides={"order_date": "datetime"})
output = quick_clean_report(df, cfg)
```

### Granular API (Fully Flexible)

```python
from ml_utils import ingest_dataset, infer_column_types, clean_raw_data

ingested = ingest_dataset(df)
type_report = infer_column_types(ingested.standardized_df)
cleaned = clean_raw_data(ingested.standardized_df, type_report)
```

### Automation Wrapper

```python
from automation import DatasetIntelligenceEngine

engine = DatasetIntelligenceEngine(target_col="target")
report = engine.scan(df)
```

## Extension Strategy

- Add new transformations inside `ml_utils` as independent functions.
- Re-export stable functions in `ml_utils/__init__.py`.
- Keep orchestration wrappers in `automation` and convenience wrappers in `ml_data_prep`.
- Document all new functions in `docs/modules/`.

