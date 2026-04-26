# Module Guide: `ml_utils/categories.py`

## Stable User-Facing APIs

- `normalize_text`
- `map_synonyms`
- `suggest_fuzzy_category_matches`
- `auto_map_categories_by_confidence`
- `group_rare_categories`

## `normalize_text(df, columns=None, case='lower', strip=True)`

- `Purpose`: Standardizes text casing and whitespace.
- `When to use`: Inconsistent categorical labels from raw sources.
- `Why to use`: Prevents false category splitting.
- `Where in workflow`: Semantic cleaning before encoding/grouping.
- `Inputs/outputs`: `DataFrame, Optional[List[str]], str, bool -> DataFrame`.
- `Example usage`:
```python
df2 = normalize_text(df, columns=["city", "segment"], case="title", strip=True)
```
- `Common pitfalls`: Works best on string-like columns; ensure dtype compatibility.

## `map_synonyms(df, column, mapping_dict)`

- `Purpose`: Maps variant labels to canonical values.
- `When to use`: Values like `male`, `m`, `M`, `man` need unification.
- `Why to use`: Improves consistency for aggregation and modeling.
- `Where in workflow`: Semantic normalization.
- `Inputs/outputs`: `DataFrame, str, Dict[str, List[str]] -> DataFrame`.
- `Example usage`:
```python
df2 = map_synonyms(df, "gender", {"male": ["m", "man"], "female": ["f", "woman"]})
```
- `Common pitfalls`: Mapping is direct replace; unmatched variations remain unchanged.

## `group_rare_categories(df, columns=None, threshold=0.01, replacement='Other')`

- `Purpose`: Buckets infrequent category values into one label.
- `When to use`: High-cardinality categoricals before encoding.
- `Why to use`: Reduces sparse categories and overfitting risk.
- `Where in workflow`: Feature preparation before encoding.
- `Inputs/outputs`: `DataFrame, Optional[List[str]], float, str -> DataFrame`.
- `Example usage`:
```python
df2 = group_rare_categories(df, columns=["product_type"], threshold=0.02, replacement="Other")
```
- `Common pitfalls`: Threshold is relative frequency; very small datasets may over-group.

## `suggest_fuzzy_category_matches(df, column, canonical_values, review_threshold=80.0, auto_threshold=92.0, min_token_length=3)`

- `Purpose`: Generate confidence-based fuzzy suggestions without modifying the dataset.
- `When to use`: You have typo-like variants (`puna`, `puny`, `pun`) and want safe recommendations first.
- `Why to use`: Avoid risky blind replacements while still surfacing actionable mappings.
- `Where in workflow`: After text normalization and before final mapping.
- `Inputs/outputs`: `DataFrame, str, List[str], float, float, int -> DataFrame`.
- `Example usage`:
```python
suggestions = suggest_fuzzy_category_matches(
    df,
    column="city",
    canonical_values=["Pune", "Mumbai", "Hyderabad"],
    review_threshold=80.0,
    auto_threshold=92.0,
)
```
- `Common pitfalls`: If canonical list is incomplete, suggestions can point to wrong city names.

## `auto_map_categories_by_confidence(df, column, canonical_values, review_threshold=80.0, auto_threshold=92.0, min_token_length=3, keep_original=True, original_suffix='_original')`

- `Purpose`: Apply automatic fuzzy category mapping only above a confidence threshold and return review table.
- `When to use`: You want speed + safety with thresholds and review logging.
- `Why to use`: High-confidence variants are fixed automatically; medium-confidence values stay reviewable.
- `Where in workflow`: Semantic normalization, usually after `normalize_text`.
- `Inputs/outputs`: `DataFrame, str, List[str], float, float, int, bool, str -> Tuple[DataFrame, DataFrame]`.
- `Example usage`:
```python
df_norm = normalize_text(df, columns=["city"], case="lower", strip=True)
df_clean, review = auto_map_categories_by_confidence(
    df_norm,
    column="city",
    canonical_values=["Pune", "Mumbai", "Hyderabad"],
    review_threshold=80.0,
    auto_threshold=92.0,
    keep_original=True,
)
```
- `Common pitfalls`: Setting thresholds too low can introduce incorrect auto-mappings.
