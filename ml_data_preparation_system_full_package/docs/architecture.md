# Architecture Overview

The `ml_data_prep` system is designed as a modular, extensible, and production-ready toolkit to streamline ad-hoc analytics and machine learning data preparation workflows.

## System Components

1. **`ml_utils`**: The core library covering all granular manipulations.
   - `profiling.py`: High-level summaries, cardinality, and memory limits.
   - `missing.py`: NaN indicators, statistical and algorithmic (KNN/MICE) imputations.
   - `outliers.py`: Statistical (IQR, Z-Score) and Algorithm (IsolationForest, LOF) detection and treatment.
   - `categories.py` / `types.py` / `dates.py`: Semantic normalization and structural enforcement.
   - `leakage.py` / `drift.py`: Advanced diagnostic algorithms looking across features and train/test splits.
   - `feature_engineering.py` / `encoding.py` / `scaling.py`: Downstream ML utilities.
   - `logging_utils.py`: Centralized singleton logger tracking transformations for pipeline reproducibility.

2. **`automation`**: The orchestration layer.
   - `dataset_intelligence_engine.py`: Scans a `pd.DataFrame` holistically and runs rules from `ml_utils`.
   - `data_health_report.py`: Translates raw dictionary outputs into a human-readable text block.
   - `data_drift_detector.py`: Scans for schema/datatype drift between two datasets.

3. **`notebooks`**: Standardized, executable templates for analysts.
   - `data_cleaning_template.ipynb`: The universal starting point for any raw dataset.
   - `feature_engineering_template.ipynb`: The preparation stage right before passing data to scikit-learn models.

## Design Patterns Supported
- **Functional Mutability**: Methods in `ml_utils` follow functional patterns (returning a new DataFrame explicitly) and leave it to the user to re-bind (e.g. `df = types.optimize_memory(df)`).
- **Diagnostics First**: Operations focus heavily on diagnostic logging to make feature-dropping highly transparent.

## Detailed References
- Use the full module-level documentation index at [index.md](index.md).
- For notebook-first workflow mapping, see [notebook_workflow_guide.md](notebook_workflow_guide.md).
- For compatibility differences between legacy and current outputs, see [migration_guide.md](migration_guide.md).
