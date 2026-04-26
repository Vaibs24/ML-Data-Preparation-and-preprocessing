# Migration Guide: Legacy vs Current Outputs

This guide helps you move from older automation expectations to current structured pipeline outputs.

## Main Change

- The modern core output is from `run_data_preparation`, with canonical keys:
`cleaned_df`, `profile_report`, `recommendation_report`, `health_score`, `type_inference_report`, `transformation_log`.
- `DatasetIntelligenceEngine.scan` wraps modern output and adds compatibility sections.

## Health Score Key Mapping

| Legacy-style key | Current canonical key | Notes |
|---|---|---|
| `Total_Score_100` | `score` | Same numeric value. |
| `Level` | `quality` | Same categorical label (`Poor`, `Fair`, `Good`, `Excellent`). |
| `Dimensions` | `components` | Same per-dimension percentages. |

`ml_utils.quality.dataset_health_score` returns both old and new keys for compatibility.

## Engine Report Structure

`DatasetIntelligenceEngine.scan(df)` returns:

- Legacy-friendly sections: `Summary`, `Column_Types`, `Missing`, `Outliers`, `Duplicates`, `Health_Score`, `Recommendations`.
- Modern structured output under: `Pipeline`.

Use `report["Pipeline"]` as the long-term stable source for programmatic integration.

## Data Health Report Compatibility

`generate_health_report_text` expects:

- `Health_Score` with legacy-friendly keys (`Total_Score_100`, `Level`) or equivalent values.
- `Summary` keys: `num_rows`, `num_columns`, `memory_usage_mb`.
- `Missing.columns` list of dictionaries containing `missing_percentage`.

If you pass only raw `run_data_preparation` output, build a compatibility dictionary first.

## Recommended Migration Pattern

1. Keep old downstream scripts consuming engine output for now.
2. Introduce adapters that map legacy keys to canonical keys.
3. Move new code to canonical pipeline keys only.
4. Keep compatibility layer only for historical notebooks/reports.

## Example Compatibility Adapter

```python
def health_legacy_from_pipeline(pipeline_health):
    return {
        "Total_Score_100": pipeline_health["score"],
        "Level": pipeline_health["quality"],
        "Dimensions": pipeline_health["components"],
    }
```

## Known Mismatch Risks

- `data_health_report.py` reads `Health_Score` from engine output; passing incompatible dictionaries prints `N/A`.
- Some wrappers return richer fields than legacy text format uses; this is expected, not an error.
- Type/report objects are DataFrame-heavy; serialize carefully before JSON export.

