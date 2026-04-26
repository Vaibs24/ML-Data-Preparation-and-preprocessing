# Module Guide: `ml_utils/profiling.py`

## Stable User-Facing APIs

- `get_dataset_summary`
- `get_column_types`
- `detect_high_cardinality`
- `memory_optimization_suggestions`
- `dataset_overview`
- `profile_dataset`

## Internal/Compatibility Note

- `profile_dataset` is a compatibility wrapper over `ml_utils.data_preparation.profile_dataset`.

## `get_dataset_summary(df)`

- `Purpose`: Returns core dataset stats (shape, memory, duplicates).
- `When to use`: First profiling step in any data audit.
- `Why to use`: Rapid high-level health understanding.
- `Where in workflow`: Diagnostics phase.
- `Inputs/outputs`: `DataFrame -> Dict`.
- `Example usage`:
```python
summary = get_dataset_summary(df)
```
- `Common pitfalls`: Duplicate percentage is relative to full row count.

## `get_column_types(df)`

- `Purpose`: Aggregates dtype counts into simplified groups.
- `When to use`: Feature inventory and modeling readiness checks.
- `Why to use`: Translates many pandas dtypes into practical categories.
- `Where in workflow`: Diagnostics phase.
- `Inputs/outputs`: `DataFrame -> Dict[str, int]`.
- `Example usage`:
```python
type_counts = get_column_types(df)
```
- `Common pitfalls`: String/object/category are grouped together.

## `detect_high_cardinality(df, unique_threshold=50, ratio_threshold=0.5)`

- `Purpose`: Finds categorical columns with many unique values.
- `When to use`: Before encoding strategy selection.
- `Why to use`: High-cardinality fields can hurt naive one-hot encoding.
- `Where in workflow`: Diagnostics and feature strategy stage.
- `Inputs/outputs`: `DataFrame, int, float -> List[Dict]`.
- `Example usage`:
```python
high_card = detect_high_cardinality(df, unique_threshold=100, ratio_threshold=0.4)
```
- `Common pitfalls`: Uses both absolute unique count and unique ratio conditions.

## `memory_optimization_suggestions(df)`

- `Purpose`: Suggests dtype downcasts and object-to-category conversions.
- `When to use`: Memory pressure or large DataFrame processing.
- `Why to use`: Lower memory can improve performance and notebook stability.
- `Where in workflow`: Optimization stage after initial cleaning.
- `Inputs/outputs`: `DataFrame -> List[Dict]`.
- `Example usage`:
```python
suggestions = memory_optimization_suggestions(df)
```
- `Common pitfalls`: Suggestions are not applied automatically.

## `dataset_overview(df)`

- `Purpose`: Prints formatted profiling summary.
- `When to use`: Interactive notebook exploration.
- `Why to use`: Fast human-readable status dashboard.
- `Where in workflow`: Ad-hoc diagnostics.
- `Inputs/outputs`: `DataFrame -> None`.
- `Example usage`:
```python
dataset_overview(df)
```
- `Common pitfalls`: Output is print-based, not structured.

## `profile_dataset(df)`

- `Purpose`: Returns standardized profiling dictionary from production profiling engine.
- `When to use`: Need pipeline-consistent profile schema.
- `Why to use`: Unifies compatibility module with modern profile logic.
- `Where in workflow`: Diagnostics stage.
- `Inputs/outputs`: `DataFrame -> Dict[str, Any]`.
- `Example usage`:
```python
profile = profile_dataset(df)
```
- `Common pitfalls`: Shape of this report follows `data_preparation.profile_dataset`, not legacy custom format.

