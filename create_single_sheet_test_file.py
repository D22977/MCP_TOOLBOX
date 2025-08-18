import pandas as pd
from pathlib import Path

# Define paths relative to repository
source_path = Path('output/corrected_six_reports/整月_營造日報表（整月）_20250811_102603.xlsx')
destination_path = Path('excel_report_converter/tests/test_data/single_construction_daily.xlsx')

try:
    # Read the first sheet from the source file
    df = pd.read_excel(source_path, sheet_name=0, header=None)
    
    # Ensure destination directory exists
    destination_path.parent.mkdir(parents=True, exist_ok=True)

    # Save this single sheet to a new Excel file
    df.to_excel(destination_path, index=False, header=None)
    
    print(f"Successfully created single-sheet test file at {destination_path}")

except Exception as e:
    print(f"Error creating test file: {e}")
