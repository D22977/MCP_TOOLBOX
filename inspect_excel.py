import pandas as pd
from pathlib import Path

# Use repository test data path instead of absolute path
file_path = Path('excel_report_converter/tests/test_data/single_construction_daily.xlsx')

try:
    df = pd.read_excel(file_path, header=None)
    print("--- Inspecting specific cells ---")
    
    # Project Name cell
    project_name_val = df.iloc[3, 1]
    print(f"Value at iloc[3, 1] (B4): {project_name_val}")
    print(f"Type: {type(project_name_val)}")

    # Weather placeholder cell
    weather_val = df.iloc[2, 7]
    print(f"Value at iloc[2, 7] (H3): {weather_val}")
    print(f"Type: {type(weather_val)}")

except Exception as e:
    print(f"Error reading file: {e}")
