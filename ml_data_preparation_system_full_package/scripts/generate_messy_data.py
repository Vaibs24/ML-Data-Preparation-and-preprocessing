import sys
import os
import pandas as pd
import numpy as np

# Adjust path so ml_utils is found
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from automation.dataset_intelligence_engine import DatasetIntelligenceEngine
from automation.data_health_report import generate_health_report_text

def create_messy_data():
    np.random.seed(42)
    data = {
        'id': range(1, 101),
        'age': np.random.normal(35, 10, 100),
        'income': np.random.lognormal(10, 1, 100),
        'category': np.random.choice(['A', 'B', 'C', 'rare_cat'], 100, p=[0.4, 0.4, 0.18, 0.02]),
        'join_date': pd.date_range(start='1/1/2020', periods=100),
        'is_active': np.random.choice(['Yes', 'No', 'yes', 'no', '1', '0'], 100)
    }
    df = pd.DataFrame(data)
    
    # Inject missing values
    df.loc[np.random.choice(df.index, 15, replace=False), 'age'] = np.nan
    df.loc[np.random.choice(df.index, 55, replace=False), 'income'] = np.nan  # High missing > 50%
    
    # Inject outliers
    df.loc[5, 'age'] = 150
    df.loc[10, 'age'] = -20
    
    # Inject duplicates
    df = pd.concat([df, df.iloc[:5]], ignore_index=True)
    
    return df

if __name__ == "__main__":
    print("Generating messy dataset...")
    df = create_messy_data()
    
    print("Initializing Intelligence Engine...")
    engine = DatasetIntelligenceEngine(target_col='income')
    
    print("Scanning...")
    report = engine.scan(df)
    
    print("\\n" + "="*50)
    print("Report Output:")
    print(generate_health_report_text(report))
