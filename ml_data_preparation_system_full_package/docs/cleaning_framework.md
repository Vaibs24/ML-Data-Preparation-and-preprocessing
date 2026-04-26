# Data Cleaning Framework Workflow

This guide details the standard operating procedure for treating new datasets using the toolkit.

## Phase 1: Diagnostics and Auditing
1. Load dataset via `pandas`.
2. Instantiate `DatasetIntelligenceEngine` and invoke `engine.scan(df)`.
3. Read the Data Quality Score (0-100) generated.
4. Review **Automated Recommendations** outputted by the intelligence engine.

## Phase 2: Structural Data Cleaning
1. Drop exact duplicate rows.
2. If `missing_percentage` > 50%, drop the column.
3. If `missing_percentage` < 5%, employ `SimpleImputer` (median/mode).
4. If `missing_percentage` is > 5% but < 50%, deploy `Iterative` or `KNN` imputers.

## Phase 3: Semantic Data Cleaning
1. Convert strings to lower-case.
2. Downcast `int64` and `float64` columns heavily to optimize RAM if working in limited environments.
3. Convert objects with `< 50` unique items to `category` dtypes.

## Phase 4: Validations
1. Verify Primary Keys are explicitly unique.
2. Check correlation of all numeric features against the Target to ensure Target Leakage is absent (Threshold > 0.90 correlation).

## Detailed References
- Module-level API guides: [index.md](index.md)
- Notebook execution mapping: [notebook_workflow_guide.md](notebook_workflow_guide.md)
- Legacy-to-current output mapping: [migration_guide.md](migration_guide.md)
