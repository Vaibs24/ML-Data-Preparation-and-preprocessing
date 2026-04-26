# Notebook Workflow Guide (`interactive_cleaning_playground.ipynb`)

This guide maps notebook steps to module APIs so you can move fast and still stay consistent.

For a complete all-in-one interface, also use `notebooks/master_ad_hoc_cleaning_interface.ipynb`.

## Workflow Map

1. `ingest_dataset` standardizes column names and preserves raw data copy.
2. `infer_column_types` generates type suggestions and confidence.
3. `resolve_type_overrides` applies your manual corrections.
4. `clean_raw_data` performs type-aware normalization and conversion.
5. `profile_dataset` summarizes structure and quality signals.
6. `generate_cleaning_recommendations` creates practical next-step actions.
7. `dataset_health_score` computes health score and quality label.
8. `run_data_preparation` runs all above steps in one call.
9. `DatasetIntelligenceEngine.scan` provides legacy-friendly plus pipeline-rich report output.

## Typical Notebook Pattern

```python
import pandas as pd
from ml_utils import (
    ingest_dataset,
    infer_column_types,
    resolve_type_overrides,
    clean_raw_data,
    run_data_preparation,
)
from automation.dataset_intelligence_engine import DatasetIntelligenceEngine

df = pd.read_csv("data/raw/your_file.csv")

ingested = ingest_dataset(df)
type_report = infer_column_types(ingested.standardized_df)
resolved = resolve_type_overrides(type_report, {"order_date": "datetime"})
cleaned = clean_raw_data(ingested.standardized_df, resolved)

pipeline = run_data_preparation(df, type_overrides={"order_date": "datetime"}, return_intermediate=True)

engine = DatasetIntelligenceEngine(target_col=None)
report = engine.scan(df)
```

## When To Use Which Entry Point

- Use granular calls (`ingest_dataset`, `infer_column_types`, `clean_raw_data`) when you want inspection and manual control.
- Use `run_data_preparation` for quick standardized cleaning.
- Use `DatasetIntelligenceEngine.scan` when you need legacy diagnostic sections (`Summary`, `Missing`, `Outliers`, `Health_Score`) plus full pipeline output.
- Use `ml_data_prep.quick_clean_report` and `ml_data_prep.quick_engine_scan` for fast ad-hoc defaults with config support.

## Common Pitfalls

- Passing unreviewed type inference directly for sensitive columns can misclassify IDs or datetimes.
- `interactive_cleaning_playground copy.ipynb` mirrors the main notebook; treat it as duplicate unless intentionally diverging.
- Engine report and low-level pipeline may expose similar data under different key names. See `migration_guide.md`.
