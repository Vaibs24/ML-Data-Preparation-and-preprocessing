# ML Data Preparation Documentation Index

This documentation set is the practical reference for every module in `ml_utils` and `automation`.

## Start Here

0. Read [README](../README.md) for package-level setup and usage.
1. Read [Architecture](architecture.md) for system layout.
2. Read [Notebook Workflow Guide](notebook_workflow_guide.md) for end-to-end usage.
3. Use module guides below while implementing or debugging specific cleaning steps.
4. Read [Migration Guide](migration_guide.md) if you are moving from older outputs/keys.
5. Read [Productionization Guide](productionization_guide.md) for structure and extension policy.

## API Stability

- `Stable user-facing APIs`: Functions/classes intended for direct use in notebooks/scripts.
- `Internal helpers`: Private functions (for example names starting with `_`) and compatibility wrappers. These are documented for understanding and debugging, but they are less stable.
- `Convenience facade`: `ml_data_prep` provides quick ad-hoc entry points without removing low-level flexibility.

## Module Guides

### `ml_utils`

- [data_preparation.py](modules/ml_utils_data_preparation.md)
- [type_inference.py](modules/ml_utils_type_inference.md)
- [profiling.py](modules/ml_utils_profiling.md)
- [missing.py](modules/ml_utils_missing.md)
- [outliers.py](modules/ml_utils_outliers.md)
- [duplicates.py](modules/ml_utils_duplicates.md)
- [categories.py](modules/ml_utils_categories.md)
- [types.py](modules/ml_utils_types.md)
- [dates.py](modules/ml_utils_dates.md)
- [feature_engineering.py](modules/ml_utils_feature_engineering.md)
- [encoding.py](modules/ml_utils_encoding.md)
- [scaling.py](modules/ml_utils_scaling.md)
- [validation.py](modules/ml_utils_validation.md)
- [business_rules.py](modules/ml_utils_business_rules.md)
- [leakage.py](modules/ml_utils_leakage.md)
- [drift.py](modules/ml_utils_drift.md)
- [quality.py](modules/ml_utils_quality.md)
- [logging_utils.py](modules/ml_utils_logging_utils.md)

### `automation`

- [dataset_intelligence_engine.py](modules/automation_dataset_intelligence_engine.md)
- [data_health_report.py](modules/automation_data_health_report.md)
- [data_drift_detector.py](modules/automation_data_drift_detector.md)

### Convenience Layer

- [`ml_data_prep` facade](modules/ml_data_prep_facade.md)

## Existing Framework Docs

- [Cleaning Framework](cleaning_framework.md)
- [Decision Frameworks](decision_frameworks.md)
