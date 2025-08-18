#!/usr/bin/env python3
"""
Unit tests for TemplateAnalyzer.
"""

import unittest
import sys
import os
import tempfile
import shutil
import sqlite3
import json
from pathlib import Path

# Ensure project root is importable using relative path
from src.analysis.template_analyzer import TemplateAnalyzer

class TestTemplateAnalyzer(unittest.TestCase):
    """Tests for TemplateAnalyzer."""

    def setUp(self):
        """Set up the test case by creating a temporary database."""
        # Create a temporary directory to hold the test database
        self.temp_dir = tempfile.mkdtemp()
        self.test_db_path = os.path.join(self.temp_dir, "test_reports.db")

        # Create and populate the contract_changes table
        try:
            conn = sqlite3.connect(self.test_db_path)
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE contract_changes (
                    change_date TEXT PRIMARY KEY,
                    amount INTEGER NOT NULL
                )
            """)
            # Data expected by the original tests
            test_data = [
                ('113/03/27', 259055906),
                ('114/05/20', 259250000)
            ]
            cursor.executemany("INSERT INTO contract_changes VALUES (?, ?)", test_data)
            conn.commit()
        finally:
            if conn:
                conn.close()

        # This analyzer instance is for the original tests
        self.analyzer = TemplateAnalyzer(db_path=self.test_db_path, templates_path=self.temp_dir)

    def tearDown(self):
        """Clean up the temporary directory and database file."""
        shutil.rmtree(self.temp_dir)

    def test_load_contract_changes(self):
        """Test that contract changes are loaded correctly from the test database."""
        self.assertEqual(len(self.analyzer.contract_changes), 2)
        # Check that the changes are sorted by date (which they should be from the query)
        self.assertEqual(self.analyzer.contract_changes[0][0], '113/03/27')
        self.assertEqual(self.analyzer.contract_changes[1][0], '114/05/20')

    def test_get_contract_amount(self):
        """Test that the correct contract amount is returned for a given date."""
        self.assertEqual(self.analyzer.get_contract_amount('113/3/26'), 0)
        self.assertEqual(self.analyzer.get_contract_amount('113/3/27'), 259055906)
        self.assertEqual(self.analyzer.get_contract_amount('114/05/19'), 259055906)
        self.assertEqual(self.analyzer.get_contract_amount('114/05/20'), 259250000)

    def test_learn_supervision_daily_report(self):
        """Test that the analyzer can learn a supervision daily report and creates a file."""
        # Create a temporary directory for the templates
        with tempfile.TemporaryDirectory() as templates_dir:
            # Create a temporary directory for the source report
            with tempfile.TemporaryDirectory() as source_dir:
                # Use an existing test data file from repo
                source_file_path = os.path.join(
                    Path(__file__).resolve().parents[0],
                    'test_data',
                    'single_construction_daily.xlsx'
                )

                # Ensure the source file exists before copying
                self.assertTrue(os.path.exists(source_file_path), f"Source file not found: {source_file_path}")

                shutil.copy(source_file_path, source_dir)

                # Instantiate a new analyzer for this specific test
                analyzer = TemplateAnalyzer(db_path=self.test_db_path, templates_path=templates_dir)

                # Run the learning process
                analyzer.learn_from_directory(source_dir)

                # Check if the template file was created
                expected_template_name = "監造日報.json"
                expected_template_path = os.path.join(templates_dir, expected_template_name)

                self.assertTrue(os.path.exists(expected_template_path),
                                f"Template file '{expected_template_name}' was not created in {templates_dir}.")

                # Check the content of the created template
                with open(expected_template_path, 'r', encoding='utf-8') as f:
                    template_data = json.load(f)
                self.assertEqual(template_data.get("report_type"), "監造日報",
                                 "The report_type in the template is incorrect.")

if __name__ == '__main__':
    # Add -v for verbose output
    unittest.main(argv=sys.argv + ['-v'], exit=False)
