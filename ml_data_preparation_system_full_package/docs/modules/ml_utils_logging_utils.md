# Module Guide: `ml_utils/logging_utils.py`

## Stable User-Facing APIs

- `DataPrepLogger`
- `prep_logger`

## `DataPrepLogger`

- `Purpose`: Tracks and logs pipeline transformations, drops, and imputations.
- `When to use`: Any workflow requiring transformation audit trail.
- `Why to use`: Reproducibility and debugging visibility.
- `Where in workflow`: Cross-cutting utility used by most modules.
- `Inputs/outputs`: Logger class storing history entries in memory.
- `Example usage`:
```python
from ml_utils.logging_utils import DataPrepLogger

logger = DataPrepLogger("custom")
logger.log_transformation("amount", "normalize", "trim + lower")
history = logger.get_history()
```
- `Common pitfalls`: History is in-memory and resets on `reset()` or new process.

## `DataPrepLogger._record(action_type, details)`

- `Purpose`: Internal method to append standardized history entries.
- `When to use`: Internally by public logging methods.
- `Why to use`: Centralizes history structure.
- `Where in workflow`: Internal helper.
- `Inputs/outputs`: `str, Dict[str, Any] -> None`.
- `Example usage`:
```python
# Internal call path via log_transformation()
```
- `Common pitfalls`: Not intended for direct external use.

## `DataPrepLogger.log_rows_dropped(reason, count, total_before)`

- `Purpose`: Logs row-drop actions and stores structured history.
- `When to use`: Any row filtering/removal step.
- `Why to use`: Preserves count-based traceability.
- `Where in workflow`: Cleaning steps that remove rows.
- `Inputs/outputs`: `str, int, int -> None`.
- `Example usage`:
```python
prep_logger.log_rows_dropped("duplicate removal", 18, 1000)
```
- `Common pitfalls`: `total_before` must match context for accurate remaining-row message.

## `DataPrepLogger.log_columns_dropped(columns, reason)`

- `Purpose`: Logs dropped column lists and reason.
- `When to use`: Feature removal actions.
- `Why to use`: Preserves schema-change trace.
- `Where in workflow`: Structural cleaning.
- `Inputs/outputs`: `List[str], str -> None`.
- `Example usage`:
```python
prep_logger.log_columns_dropped(["temp_col"], "too sparse")
```
- `Common pitfalls`: Supply explicit reason for future debugging clarity.

## `DataPrepLogger.log_imputation(column, method, fill_value=None)`

- `Purpose`: Logs imputation strategy per column.
- `When to use`: During missing-value treatment.
- `Why to use`: Captures imputation policy and values.
- `Where in workflow`: Imputation stage.
- `Inputs/outputs`: `str, str, Any -> None`.
- `Example usage`:
```python
prep_logger.log_imputation("age", "median", 34.0)
```
- `Common pitfalls`: `fill_value` stored as string representation.

## `DataPrepLogger.log_transformation(column, method, description='')`

- `Purpose`: Logs generic transformations.
- `When to use`: Any non-drop/non-imputation transform.
- `Why to use`: Unified audit trail for cleaning operations.
- `Where in workflow`: Used across most modules.
- `Inputs/outputs`: `str, str, str -> None`.
- `Example usage`:
```python
prep_logger.log_transformation("city", "lowercase", "normalized case")
```
- `Common pitfalls`: Keep method names consistent to simplify downstream analysis.

## `DataPrepLogger.reset()`

- `Purpose`: Clears history and resets session start time.
- `When to use`: Start of new pipeline run.
- `Why to use`: Avoid mixing audit logs across runs.
- `Where in workflow`: Called by `run_data_preparation`.
- `Inputs/outputs`: `None -> None`.
- `Example usage`:
```python
prep_logger.reset()
```
- `Common pitfalls`: Clears previous history permanently for current session.

## `DataPrepLogger.get_history()`

- `Purpose`: Returns copy of transformation history.
- `When to use`: Programmatic inspection/export.
- `Why to use`: Enables audit and debugging.
- `Where in workflow`: Reporting stage.
- `Inputs/outputs`: `None -> List[Dict[str, Any]]`.
- `Example usage`:
```python
history = prep_logger.get_history()
```
- `Common pitfalls`: History order is chronological append order.

## `DataPrepLogger.get_summary_report()`

- `Purpose`: Returns JSON string summary of history with timing.
- `When to use`: Human-readable report dumps.
- `Why to use`: Quick summarized audit output.
- `Where in workflow`: Reporting/export stage.
- `Inputs/outputs`: `None -> str`.
- `Example usage`:
```python
report_text = prep_logger.get_summary_report()
```
- `Common pitfalls`: Output is JSON string, not parsed dict.

## `prep_logger`

- `Purpose`: Global default `DataPrepLogger` instance.
- `When to use`: Standard logging in module functions.
- `Why to use`: Shared history across pipeline operations.
- `Where in workflow`: Global singleton utility.
- `Inputs/outputs`: Instance of `DataPrepLogger`.
- `Example usage`:
```python
from ml_utils.logging_utils import prep_logger
prep_logger.get_history()
```
- `Common pitfalls`: Global state can accumulate across unrelated notebook cells if not reset.

