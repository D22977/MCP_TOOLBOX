from pathlib import Path

# Resolve the project root for excel_report_converter
# constants.py is located at excel_report_converter/src/config/constants.py
# parents[2] -> excel_report_converter directory
EXCEL_REPORT_CONVERTER_ROOT = Path(__file__).resolve().parents[2]

# Single source of truth for the database path
DB_PATH = str(EXCEL_REPORT_CONVERTER_ROOT / "excel_reports.db")
