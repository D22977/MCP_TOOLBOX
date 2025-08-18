#!/usr/bin/env python3
"""
Unit tests for ConstructionToSupervisionConverter.
"""

import unittest
import sys
import os
import tempfile
import shutil
import sqlite3
import json
from pathlib import Path
import pandas as pd
import openpyxl
import subprocess

from src.analysis.template_analyzer import TemplateAnalyzer
from src.conversion.construction_to_supervision_converter import ConstructionToSupervisionConverter
from src.config.constants import TEST_DATA_DIR, CALENDAR_MCP_SERVER_PATH

class TestConstructionToSupervisionConverter(unittest.TestCase):
    """Tests for ConstructionToSupervisionConverter."""

    def setUp(self):
        """Set up a fully self-contained test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.templates_dir = Path(self.temp_dir) / "templates"
        self.source_dir = Path(self.temp_dir) / "source_data"
        self.output_dir = Path(self.temp_dir) / "output"
        self.db_path = Path(self.temp_dir) / "test_reports.db"

        for d in [self.templates_dir, self.source_dir, self.output_dir]:
            d.mkdir()

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("CREATE TABLE contract_changes (change_date TEXT, amount INTEGER)")
            self.expected_contract_amount = 250000000
            cursor.execute("INSERT INTO contract_changes VALUES (?, ?)", ('113/01/01', self.expected_contract_amount))
            conn.commit()
        finally:
            if conn:
                conn.close()

        self.dummy_supervision_template = {
            "report_type": "監造日報",
            "structure": {"total_rows": 50, "total_cols": 10},
            "fixed_content": {
                "report_title": {"row": 1, "col": 1},
                "project_name": {"row": 3, "col": 2}
            },
            "dynamic_fields": {
                "report_date": {"row": 2, "col": 8},
                "weather": {"row": 4, "col": 3},
                "contract_amount": {"row": 5, "col": 3}
            }
        }
        dummy_construction_template = {"report_type": "營造日報"}

        with open(self.templates_dir / "監造日報.json", 'w', encoding='utf-8') as f:
            json.dump(self.dummy_supervision_template, f)
        with open(self.templates_dir / "營造日報.json", 'w', encoding='utf-8') as f:
            json.dump(dummy_construction_template, f)

        self.source_report_path = os.path.join(TEST_DATA_DIR, 'single_construction_daily.xlsx')

    def tearDown(self):
        """Clean up the temporary directory."""
        shutil.rmtree(self.temp_dir)

    def _get_num_days_in_month(self, year, month):
        """Helper to get number of days in month using calendar-mcp tool."""
        request_payload = {
            "jsonrpc": "2.0",
            "method": "get_days_in_month",
            "params": {"year": year, "month": month},
            "id": 1
        }
        try:
            process = subprocess.run(
                ["python", "-X", "utf8", CALENDAR_MCP_SERVER_PATH],
                input=json.dumps(request_payload).encode('utf-8'),
                capture_output=True,
                check=True
            )
            response = json.loads(process.stdout.decode('utf-8'))
            return response['result']['days']
        except Exception as e:
            self.fail(f"Failed to get number of days from calendar-mcp: {e}")

    def _validate_converted_file_content(self, output_path, expected_date_str):
        """Helper to validate content of a converted file."""
        self.assertTrue(Path(output_path).exists(), f"Output file {output_path} was not created.")

        source_df = pd.read_excel(self.source_report_path, header=None)
        expected_project_name = source_df.iloc[3, 1]  # B4
        expected_weather = None  # Expected None for NaN values

        wb = openpyxl.load_workbook(output_path)
        ws = wb.active

        project_name_coords = self.dummy_supervision_template['fixed_content']['project_name']
        date_coords = self.dummy_supervision_template['dynamic_fields']['report_date']
        weather_coords = self.dummy_supervision_template['dynamic_fields']['weather']
        amount_coords = self.dummy_supervision_template['dynamic_fields']['contract_amount']

        actual_project_name = ws.cell(row=project_name_coords['row'], column=project_name_coords['col']).value
        actual_date = ws.cell(row=date_coords['row'], column=date_coords['col']).value
        actual_weather = ws.cell(row=weather_coords['row'], column=weather_coords['col']).value
        actual_amount = ws.cell(row=amount_coords['row'], column=amount_coords['col']).value

        self.assertEqual(actual_project_name, expected_project_name)
        self.assertEqual(actual_date, expected_date_str)
        self.assertEqual(actual_weather, expected_weather)
        self.assertEqual(actual_amount, self.expected_contract_amount)

    def test_convert_validates_content(self):
        """Test that the conversion process creates an output file with correct content using openpyxl."""
        analyzer = TemplateAnalyzer(db_path=str(self.db_path), templates_path=str(self.templates_dir))
        converter = ConstructionToSupervisionConverter(template_analyzer=analyzer, output_dir=str(self.output_dir))

        test_date_str = "2024-01-15"
        source_file_with_date = self.source_dir / f"{test_date_str}_report.xlsx"
        shutil.copy(self.source_report_path, source_file_with_date)

        result = converter.convert(str(source_file_with_date))

        output_path = result.get('output_path')
        self.assertIsNotNone(output_path, f"Conversion failed, error: {result.get('error')}")
        
        self._validate_converted_file_content(output_path, test_date_str)

    def _run_monthly_batch_test(self, test_year, test_month):
        num_days = self._get_num_days_in_month(test_year, test_month)

        # Prepare a batch of source files for all days of the month
        for day in range(1, num_days + 1):
            date_str = f"{test_year:04d}-{test_month:02d}-{day:02d}"
            shutil.copy(self.source_report_path, self.source_dir / f"{date_str}_construction_report.xlsx")

        analyzer = TemplateAnalyzer(db_path=str(self.db_path), templates_path=str(self.templates_dir))
        converter = ConstructionToSupervisionConverter(template_analyzer=analyzer, output_dir=str(self.output_dir))

        results = converter.convert_monthly(self.source_dir, test_year, test_month)

        self.assertEqual(len(results), num_days, "Incorrect number of files were converted.")
        
        # Validate content for first, middle, and last successful conversions
        # Assuming all files are found and converted for simplicity in this comprehensive test
        # (Error handling for missing files is already in convert_monthly)
        
        # First day
        first_day_date_str = f"{test_year:04d}-{test_month:02d}-01"
        self._validate_converted_file_content(results[0]['output_path'], first_day_date_str)

        # Middle day (approx)
        middle_day = num_days // 2
        middle_day_date_str = f"{test_year:04d}-{test_month:02d}-{middle_day:02d}"
        self._validate_converted_file_content(results[middle_day - 1]['output_path'], middle_day_date_str)

        # Last day
        last_day_date_str = f"{test_year:04d}-{test_month:02d}-{num_days:02d}"
        self._validate_converted_file_content(results[num_days - 1]['output_path'], last_day_date_str)

    def test_convert_monthly_feb_leap(self):
        """Test monthly batch conversion for a leap year February (29 days)."""
        self._run_monthly_batch_test(2024, 2)  # 2024 is a leap year

    def test_convert_monthly_feb_non_leap(self):
        """Test monthly batch conversion for a non-leap year February (28 days)."""
        self._run_monthly_batch_test(2023, 2)  # 2023 is not a leap year

    def test_convert_monthly_jan(self):
        """Test monthly batch conversion for January (31 days)."""
        self._run_monthly_batch_test(2024, 1)  # January has 31 days

if __name__ == '__main__':
    unittest.main(argv=sys.argv + ['-v'], exit=False)
