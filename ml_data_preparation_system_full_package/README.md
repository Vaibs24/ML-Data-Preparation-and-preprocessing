# ML Data Preparation System Full Package

Production-ready, ad-hoc-focused Python package for fast data cleaning, profiling, diagnostics, feature prep, and dataset intelligence.

## Overview

`ml_data_preparation_system_full_package` is designed to be a one-stop toolkit for day-to-day data preparation:

- Keep every utility function individually accessible.
- Preserve flexible, notebook-first ad-hoc workflows.
- Provide high-level convenience entry points when you want speed.
- Maintain backward compatibility with existing `ml_utils` and `automation` usage.

## Key Features

- Safe ingestion and schema normalization (`ingest_dataset`)
- Semantic type inference + manual overrides (`infer_column_types`, `resolve_type_overrides`)
- Raw cleaning with type-aware conversion (`clean_raw_data`)
- Missing-value diagnostics + imputation (`missing.py`)
- Outlier detection and treatment (`outliers.py`)
- Duplicate and validation checks (`duplicates.py`, `validation.py`)
- Category normalization and encoding (`categories.py`, `encoding.py`)
- Feature engineering, scaling, and date features (`feature_engineering.py`, `scaling.py`, `dates.py`)
- Data quality and health scoring (`quality.py`, `data_preparation.py`)
- Drift and leakage diagnostics (`drift.py`, `leakage.py`)
- Automation wrappers and report formatting (`automation/`)
- New convenience facade (`ml_data_prep`) for quick ad-hoc operations

## Package Layout

```text
ml_data_preparation_system_full_package/
  automation/            # engine/report wrappers
  ml_utils/              # granular functional utilities
  ml_data_prep/          # new convenience facade for ad-hoc usage
  docs/                  # full module-level documentation
  notebooks/             # interactive usage
  scripts/               # data generation helpers
  pyproject.toml         # modern packaging metadata
  requirements.txt
  README.md
```

## Installation

```bash
pip install -r requirements.txt
pip install -e .
```

## Quick Start

```python
import pandas as pd
from ml_utils import run_data_preparation

df = pd.read_csv("data/raw/Campaign_Mar_4_2026.csv")
result = run_data_preparation(df, return_intermediate=True)

print(result["health_score"])
print(result["recommendation_report"].head())
```

## Quick Start (New Convenience Facade)

```python
import pandas as pd
from ml_data_prep import quick_clean_report, CleaningConfig

df = pd.read_csv("data/raw/Campaign_Mar_4_2026.csv")
cfg = CleaningConfig(
    type_overrides={"signup_date": "datetime"},
    return_intermediate=True,
    enable_health_report_text=True,
)
output = quick_clean_report(df, config=cfg)

print(output["health_score"])
print(output["health_report_text"])
```

## Advanced Usage

### Manual Step-by-Step Ad-Hoc Cleaning

```python
from ml_utils import (
    ingest_dataset,
    infer_column_types,
    resolve_type_overrides,
    clean_raw_data,
    profile_dataset,
    generate_cleaning_recommendations,
    dataset_health_score,
)

ingested = ingest_dataset(df)
type_report = infer_column_types(ingested.standardized_df)
resolved = resolve_type_overrides(type_report, {"order_date": "datetime", "customer_id": "id"})
cleaned = clean_raw_data(ingested.standardized_df, resolved)
profile = profile_dataset(cleaned)
recommendations = generate_cleaning_recommendations(cleaned, resolved, profile)
health = dataset_health_score(cleaned, resolved, profile)
```

### Engine-Style Dataset Intelligence

```python
from automation.dataset_intelligence_engine import DatasetIntelligenceEngine
from automation.data_health_report import generate_health_report_text

engine = DatasetIntelligenceEngine(target_col="target")
report = engine.scan(df)
print(generate_health_report_text(report))
```

## Ad-Hoc Usage Snippets

### Missing Values

```python
from ml_utils import missing
missing_report = missing.get_missing_report(df)
df = missing.impute_simple(df, ["age"], strategy="median")
```

### Outliers

```python
from ml_utils import outliers
masks = outliers.detect_iqr_outliers(df, columns=["amount"])
df = outliers.treat_outliers_capping(df, ["amount"], method="iqr", multiplier=1.5)
```

### Drift Check

```python
from automation.data_drift_detector import DataDriftDetector
detector = DataDriftDetector(p_value_threshold=0.05)
print(detector.generate_report(train_df, test_df))
```

## Backward Compatibility

- Existing imports continue to work:
  - `from ml_utils import ...`
  - `from automation.dataset_intelligence_engine import DatasetIntelligenceEngine`
- New facade is additive:
  - `from ml_data_prep import ...`

See docs for migration details: `docs/migration_guide.md`.

## Documentation

- Main index: `docs/index.md`
- Module-level docs: `docs/modules/`
- Notebook mapping: `docs/notebook_workflow_guide.md`

