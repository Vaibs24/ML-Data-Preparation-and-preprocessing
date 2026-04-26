# Module Guide: `automation/data_health_report.py`

## Stable User-Facing APIs

- `generate_health_report_text`

## `generate_health_report_text(report_data)`

- `Purpose`: Formats dataset intelligence dictionary into readable text report.
- `When to use`: Console/report export for non-technical stakeholders.
- `Why to use`: Converts nested diagnostics into digestible summary.
- `Where in workflow`: Reporting layer after `DatasetIntelligenceEngine.scan`.
- `Inputs/outputs`: `Dict[str, Any] -> str`.
- `Example usage`:
```python
from automation.data_health_report import generate_health_report_text

report = engine.scan(df)
text = generate_health_report_text(report)
print(text)
```
- `Common pitfalls`: Expects legacy-friendly keys in `Health_Score` (`Total_Score_100`, `Level`).
- `Common pitfalls`: If wrong structure is passed, output may show `N/A` instead of failing.

