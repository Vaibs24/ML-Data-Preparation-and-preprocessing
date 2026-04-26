# Module Guide: `automation/data_drift_detector.py`

## Stable User-Facing APIs

- `DataDriftDetector`
- `DataDriftDetector.generate_report`

## `DataDriftDetector`

- `Purpose`: Wrapper for schema and numerical distribution drift reporting.
- `When to use`: Compare train vs inference batches.
- `Why to use`: Lightweight text diagnostics for operational drift checks.
- `Where in workflow`: Monitoring/validation stage.
- `Inputs/outputs`: Class initialized with `p_value_threshold`.
- `Example usage`:
```python
from automation.data_drift_detector import DataDriftDetector
detector = DataDriftDetector(p_value_threshold=0.01)
```
- `Common pitfalls`: Threshold tuning affects sensitivity and false positives.

## `DataDriftDetector.generate_report(train_df, test_df)`

- `Purpose`: Returns multi-section text report for schema and distribution drift.
- `When to use`: Before scoring new data or during periodic monitoring.
- `Why to use`: Quick pass/fail-style operational visibility.
- `Where in workflow`: Monitoring/reporting layer.
- `Inputs/outputs`: `DataFrame, DataFrame -> str`.
- `Example usage`:
```python
report_text = detector.generate_report(train_df, test_df)
print(report_text)
```
- `Common pitfalls`: Distribution drift checks only numeric columns common to both datasets.

