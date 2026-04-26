# Module Guide: `automation/dataset_intelligence_engine.py`

## Stable User-Facing APIs

- `DatasetIntelligenceEngine`
- `DatasetIntelligenceEngine.scan`

## `DatasetIntelligenceEngine`

- `Purpose`: Orchestration wrapper that combines pipeline output with legacy-style diagnostics.
- `When to use`: Need single comprehensive dataset scan report.
- `Why to use`: Provides both modern pipeline artifacts and backward-compatible sections.
- `Where in workflow`: Top-level automation entry point.
- `Inputs/outputs`: Class initialized with optional `target_col`.
- `Example usage`:
```python
from automation.dataset_intelligence_engine import DatasetIntelligenceEngine
engine = DatasetIntelligenceEngine(target_col="target")
```
- `Common pitfalls`: `target_col` leakage checks are numeric-correlation based.

## `DatasetIntelligenceEngine.scan(df, type_overrides=None)`

- `Purpose`: Runs full preparation and returns structured report dictionary.
- `When to use`: Automated audits, notebook diagnostics, or report generation.
- `Why to use`: Consolidates summary, missing, outliers, duplicates, health score, recommendations, and full pipeline.
- `Where in workflow`: Main analysis/automation stage.
- `Inputs/outputs`: `DataFrame, Optional[Dict[str, str]] -> Dict[str, Any]`.
- `Example usage`:
```python
report = engine.scan(df, type_overrides={"signup_date": "datetime"})
report["Pipeline"]["cleaned_df"]
```
- `Common pitfalls`: Report contains both compatibility and canonical sections; choose one standard for downstream code.

