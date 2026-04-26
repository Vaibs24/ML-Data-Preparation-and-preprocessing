import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple

from ml_utils.data_preparation import profile_dataset as _profile_dataset

def get_dataset_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Returns a comprehensive summary of the dataset.
    """
    mem_usage = df.memory_usage(deep=True).sum() / (1024 ** 2) # in MB
    duplicates = int(df.duplicated().sum())
    
    return {
        "num_rows": len(df),
        "num_columns": len(df.columns),
        "memory_usage_mb": round(mem_usage, 2),
        "duplicate_rows": duplicates,
        "duplicate_percentage": round((duplicates / len(df)) * 100, 2) if len(df) > 0 else 0
    }

def get_column_types(df: pd.DataFrame) -> Dict[str, int]:
    """
    Returns a count of variables by their data type class.
    """
    type_counts = df.dtypes.astype(str).value_counts().to_dict()
    simplified_types = {
        "numeric": 0,
        "categorical/object": 0,
        "datetime": 0,
        "boolean": 0,
        "other": 0
    }
    
    for dtype, count in type_counts.items():
        if "int" in dtype or "float" in dtype:
            simplified_types["numeric"] += count
        elif "object" in dtype or "category" in dtype or "string" in dtype:
            simplified_types["categorical/object"] += count
        elif "datetime" in dtype:
            simplified_types["datetime"] += count
        elif "bool" in dtype:
            simplified_types["boolean"] += count
        else:
            simplified_types["other"] += count
            
    return simplified_types

def detect_high_cardinality(df: pd.DataFrame, unique_threshold: int = 50, ratio_threshold: float = 0.5) -> List[Dict[str, Any]]:
    """
    Detects categorical/object columns with high cardinality.
    Returns a list of dictionaries detailing the column and its unique values count.
    """
    high_card_cols = []
    categorical_cols = df.select_dtypes(include=['object', 'category', 'string']).columns
    
    for col in categorical_cols:
        unique_cnt = df[col].nunique(dropna=True)
        unique_ratio = unique_cnt / len(df) if len(df) > 0 else 0
        
        if unique_cnt > unique_threshold and unique_ratio > ratio_threshold:
            high_card_cols.append({
                "column": col,
                "unique_values": unique_cnt,
                "unique_ratio": round(unique_ratio, 2),
                "recommendation": "Consider frequency/target encoding or dropping if acting as ID."
            })
            
    return high_card_cols

def memory_optimization_suggestions(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Analyzes numeric and object columns to suggest downcasting or category conversions.
    """
    suggestions = []
    
    # Check numeric downcasting
    for col in df.select_dtypes(include=['int', 'float']).columns:
        col_min = df[col].min()
        col_max = df[col].max()
        dtype = str(df[col].dtype)
        
        if "int" in dtype:
            if col_min >= np.iinfo(np.int8).min and col_max <= np.iinfo(np.int8).max and dtype != "int8":
                suggestions.append({"column": col, "current_type": dtype, "suggested_type": "int8", "reason": "Value range fits in int8"})
            elif col_min >= np.iinfo(np.int16).min and col_max <= np.iinfo(np.int16).max and dtype != "int16" and dtype != "int8":
                suggestions.append({"column": col, "current_type": dtype, "suggested_type": "int16", "reason": "Value range fits in int16"})
            elif col_min >= np.iinfo(np.int32).min and col_max <= np.iinfo(np.int32).max and dtype not in ["int32", "int16", "int8"]:
                suggestions.append({"column": col, "current_type": dtype, "suggested_type": "int32", "reason": "Value range fits in int32"})
                
        elif "float" in dtype:
            if dtype == "float64":
                suggestions.append({"column": col, "current_type": dtype, "suggested_type": "float32", "reason": "64-bit float can usually be downcast to 32-bit without losing significant business precision"})

    # Check object -> category conversion
    for col in df.select_dtypes(include=['object', 'string']).columns:
        if df[col].nunique() / len(df) < 0.5: # If unique values are less than 50% of the data
            suggestions.append({
                "column": col, 
                "current_type": str(df[col].dtype), 
                "suggested_type": "category", 
                "reason": "Low cardinality string/object column. 'category' type saves memory and boosts performance."
            })
            
    return suggestions

def dataset_overview(df: pd.DataFrame) -> None:
    """
    Utility function that prints a formatted overview for notebook usage.
    """
    summary = get_dataset_summary(df)
    print("====================================")
    print("       DATASET PROFILING OVERVIEW    ")
    print("====================================")
    print(f"Number of Rows    : {summary['num_rows']}")
    print(f"Number of Columns : {summary['num_columns']}")
    print(f"Memory Usage      : {summary['memory_usage_mb']} MB")
    print(f"Duplicate Rows    : {summary['duplicate_rows']} ({summary['duplicate_percentage']}%)")
    
    print("\\n--- Column Types ---")
    ctype = get_column_types(df)
    for k, v in ctype.items():
        if v > 0:
            print(f"{k.capitalize():<18}: {v}")
            
    high_card = detect_high_cardinality(df)
    if high_card:
        print("\\n--- High Cardinality Columns ---")
        for item in high_card:
            print(f"'{item['column']}' -> {item['unique_values']} unique values ({item['unique_ratio']*100:.1f}%)")


def profile_dataset(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compatibility wrapper for the structured profiling engine.
    """
    return _profile_dataset(df)
