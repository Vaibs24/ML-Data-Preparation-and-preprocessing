# Decision Frameworks for Data Handling

## 1. Outlier Decision Matrix
| Outlier Type | Algorithm Recommendation | Treatment |
|---|---|---|
| Single Variable Normal | Z-Score (`threshold=3`) | Drop / Winsorize |
| Single Variable Skewed | IQR (`multiplier=1.5`) | Winsorize (clip) |
| Multi-variable Local | Local Outlier Factor (`LOF`) | Flag for Review |
| Multi-variable Global | Isolation Forest | Drop Row |

## 2. Missing Value Imputation Decision Matrix
| Missing % | Feature Type | Method Recommendation |
|---|---|---|
| > 50% | Any | Drop Feature |
| > 5% - 50% | Numeric | KNN Imputer or Iterative Imputer |
| > 5% - 50% | Categorical | KNN Imputer (if encoded) or "Unknown" fill |
| < 5% | Numeric | Median Imputation |
| < 5% | Categorical | Mode Imputation |

## 3. High Cardinality Categorical Matrix
If a categorical feature contains more than 100 unique categories and isn't an ID:
- **For Tree Models (XGBoost, Random Forest)**: Frequency Encoder or Target Encoder.
- **For Linear Models (Logistic, SVM)**: One-Hot Encoding after bucketing bottom 5% into "Other".

## Detailed References
- Full API and module guides: [index.md](index.md)
- Encoding-focused module details: [modules/ml_utils_encoding.md](modules/ml_utils_encoding.md)
- Outlier and missing-value operational modules: [modules/ml_utils_outliers.md](modules/ml_utils_outliers.md), [modules/ml_utils_missing.md](modules/ml_utils_missing.md)
