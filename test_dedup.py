import pandas as pd
import numpy as np
import io
from utils import aggregate_data, to_excel_download, to_csv_download, unique_concat

def test_logic():
    print("Testing Deduplication Logic...")
    
    # Create dummy data
    data = {
        'ID': [1, 1, 2, 2, 3],
        'Name': ['Alice', 'Alice', 'Bob', 'Bob', 'Charlie'],
        'Value': [10, 20, 'Text', 40, 50],
        'Tags': ['Tag1', 'Tag2', 'Tag1', 'Tag1', 'Tag3']
    }
    df = pd.DataFrame(data)
    
    print("Original Data:")
    print(df)
    
    # 1. Test Aggregation
    # ID: Group
    # Name: Keep First (should 'Alice' for ID 1, 'Bob' for ID 2)
    # Value: Sum (should ignore 'Text')
    # Tags: Concatenate
    
    group_cols = ['ID']
    rules = {
        'Name': 'Keep First', 
        'Value': 'Sum',
        'Tags': 'Concatenate'
    }
    
    # Update data to include a blank ID case
    # ID=NaN, Name='Dave', Value=60, Tags='Tag4'
    # ID=NaN, Name='Eve', Value=70, Tags='Tag5'
    # Expectation: Grouped into ONE row with ID=NaN, Value=130, Name='Dave' (Keep First), Tags='Tag4; Tag5'
    new_rows = pd.DataFrame({
        'ID': [np.nan, np.nan],
        'Name': ['Dave', 'Eve'],
        'Value': [60, 70],
        'Tags': ['Tag4', 'Tag5']
    })
    df = pd.concat([df, new_rows], ignore_index=True)
    print("Modified Data with NaNs:")
    print(df)
    
    res = aggregate_data(df, group_cols, rules)
    
    print("\nAggregated Data:")
    print(res)
    
    # Checks
    # ID 1: Value=30 (10+20), Tags='Tag1; Tag2'
    # ID 2: Value=40 (Text ignored + 40), Tags='Tag1' (Unique only!)
    
    row1 = res[res['ID'] == 1].iloc[0]
    assert row1['Value'] == 30, f"Expected 30, got {row1['Value']}"
    assert row1['Tags'] == "Tag1; Tag2", f"Expected 'Tag1; Tag2', got {row1['Tags']}"
    assert row1['Name'] == "Alice", f"Expected 'Alice', got {row1['Name']}"
    
    row2 = res[res['ID'] == 2].iloc[0]
    assert row2['Value'] == 40, f"Expected 40, got {row2['Value']}"
    assert row2['Tags'] == "Tag1", f"Expected 'Tag1', got {row2['Tags']}" 
    assert row2['Name'] == "Bob", f"Expected 'Bob', got {row2['Name']}"
    
    # Check NaN group
    # ID is NaN, so we filter by isnul
    nan_row = res[res['ID'].isna()].iloc[0]
    assert nan_row['Value'] == 130, f"Expected 130, got {nan_row['Value']}"
    # Tags should be concatenated
    assert nan_row['Tags'] == "Tag4; Tag5", f"Expected 'Tag4; Tag5', got {nan_row['Tags']}"
    # Name Keep First -> 'Dave' (since Dave appeared before Eve in concatenation)
    assert nan_row['Name'] == "Dave", f"Expected 'Dave', got {nan_row['Name']}"

    
    print("Logic Verification Passed!")
    
    # 2. Test Export
    print("\nTesting Export...")
    excel_bytes = to_excel_download(res)
    assert len(excel_bytes) > 0
    print("Excel generation successful.")
    
    csv_bytes = to_csv_download(res)
    assert b"Tag1; Tag2" in csv_bytes
    print("CSV generation successful.")

if __name__ == "__main__":
    test_logic()
