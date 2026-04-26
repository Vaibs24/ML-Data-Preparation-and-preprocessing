# Module Guide: `ml_utils/business_rules.py`

## Stable User-Facing APIs

- `validate_cross_column_rule`

## `validate_cross_column_rule(df, rule_name, rule_func)`

- `Purpose`: Validates custom multi-column business rules.
- `When to use`: Constraints depend on relationships across fields.
- `Why to use`: Converts domain logic into repeatable validation checks.
- `Where in workflow`: Validation phase after base cleaning.
- `Inputs/outputs`: `DataFrame, str, Callable[[DataFrame], Series] -> Dict`.
- `Example usage`:
```python
rule = lambda d: d["discount"] > d["price"]
result = validate_cross_column_rule(df, "discount_le_price", rule)
```
- `Common pitfalls`: `rule_func` must return boolean Series aligned with DataFrame index.

