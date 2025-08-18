#!/usr/bin/env python3
"""
Template Analyzer - Based on the logic from tmp_rovodev_updated_fixed_content_analyzer.py
"""

import json
from datetime import datetime
from pathlib import Path
import pandas as pd
import sqlite3
import openpyxl  # Added import for openpyxl

from src.config.constants import DB_PATH as DEFAULT_DB_PATH, TEMPLATES_DIR as DEFAULT_TEMPLATES_DIR


class TemplateAnalyzer:
    """Analyzes and defines the structure of report templates."""

    def __init__(self, db_path: str = DEFAULT_DB_PATH, templates_path: str = DEFAULT_TEMPLATES_DIR):
        """
        Initializes the TemplateAnalyzer.

        Args:
            db_path (str): The path to the SQLite database.
            templates_path (str): The path to the directory where templates will be saved.
        """
        self.db_path = db_path
        self.templates_path = Path(templates_path)
        self.templates = {}
        self.contract_changes = self._load_contract_changes()

        self.templates_path.mkdir(parents=True, exist_ok=True)
        self._load_existing_templates()  # <<< THE FIX

    def _load_existing_templates(self):
        """Loads all existing .json templates from the templates directory."""
        for f in self.templates_path.glob("*.json"):
            try:
                with open(f, 'r', encoding='utf-8') as template_file:
                    data = json.load(template_file)
                    report_type = data.get('report_type')
                    if report_type:
                        self.templates[report_type] = data
            except (IOError, json.JSONDecodeError) as e:
                print(f"Error loading template {f}: {e}")

    def _load_contract_changes(self) -> list[tuple[str, int]]:
        """Loads contract changes from the database."""
        if not Path(self.db_path).exists():
            print(f"Database file not found at {self.db_path}")
            return []
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT change_date, amount FROM contract_changes ORDER BY change_date")
            return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return []
        finally:
            if 'conn' in locals() and conn:
                conn.close()

    def get_contract_amount(self, report_date_str: str) -> int:
        """Gets the contract amount for a given report date after converting ROC date strings."""

        def _roc_to_date(date_str):
            """Converts ROC (e.g., '113/03/27') or Gregorian (e.g., '2024-01-15') date string to a date object."""
            try:
                # Try parsing Gregorian format first
                if '-' in date_str:
                    parts = date_str.split('-')
                    year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
                # Else, parse ROC format
                else:
                    parts = date_str.split('/')
                    roc_year = int(parts[0])
                    month = int(parts[1])
                    day = int(parts[2])
                    year = roc_year + 1911

                return datetime(year, month, day).date()
            except (ValueError, IndexError, TypeError) as e:
                print(f"Error converting date string '{date_str}': {e}")
                return None

        report_date = _roc_to_date(report_date_str)
        if not report_date:
            return 0

        sorted_changes = sorted(self.contract_changes, key=lambda x: _roc_to_date(x[0]) or datetime.min.date())

        for change_date_str, amount in reversed(sorted_changes):
            change_date = _roc_to_date(change_date_str)
            if change_date and report_date >= change_date:
                return amount
        return 0

    def learn_from_directory(self, directory_path: str):
        """Learns templates from a directory of excel files."""
        p = Path(directory_path)
        all_excel_files = list(p.glob('**/*.xlsx')) + list(p.glob('**/*.xls'))
        excel_files = [f for f in all_excel_files if not f.name.startswith('~$')]

        print(f"Scanning {len(excel_files)} excel files in {directory_path}...")

        learned_structures = {}
        for file in excel_files:
            try:
                structure = self._analyze_structure(file)
                if not structure:
                    print(f"Skipping file due to failed structure analysis: {file.name}")
                    continue

                report_type = self._determine_report_type(file, structure)
                if report_type == '未知':
                    print(f"Skipping unknown report type for file: {file.name}")
                    continue

                if report_type not in learned_structures:
                    learned_structures[report_type] = []
                learned_structures[report_type].append(structure)
                print(f"Analyzed {report_type} from {file.name}")

            except Exception as e:
                print(f"Error analyzing file {file}: {e}")

        self._generate_templates(learned_structures)
        print(f"Learned templates for: {list(self.templates.keys())}")

    def _determine_report_type(self, file_path: Path, structure: dict) -> str:
        """Determines the report type from the file path, prioritizing content-based identification."""
        content_type = self._identify_by_content(file_path, structure)
        if content_type != '未知':
            return content_type
        return '未知'  # Simplified to rely on content

    def _identify_by_content(self, file_path: Path, structure: dict) -> str:
        """Identifies report type based on content."""
        try:
            first_sheet_name = next(iter(structure))
            content_text = pd.read_excel(file_path, sheet_name=first_sheet_name, nrows=100).to_string()
            a1_content = structure[first_sheet_name].get('a1_content')

            scores = {
                '監造日報': 0, '監造週報': 0, '監造月報': 0,
                '營造日報': 0, '營造週報': 0, '營造月報': 0
            }

            if a1_content:
                if "公共工程監造日報表" in str(a1_content):
                    scores['監造日報'] += 100
                elif "建築物施工日誌" in str(a1_content):
                    scores['營造日報'] += 100

            # Simplified scoring for brevity
            if '監造' in content_text: scores['監造日報'] += 1
            if '營造' in content_text: scores['營造日報'] += 1

            best_match = max(scores, key=scores.get)
            return best_match if scores[best_match] > 0 else '未知'

        except Exception as e:
            print(f"Error during content-based identification for {file_path.name}: {e}")
            return '未知'

    def _analyze_structure(self, file_path: Path) -> dict:
        """Analyzes the structure of an excel file."""
        structures = {}
        try:
            workbook = openpyxl.load_workbook(file_path, data_only=True)
            for sheet_name in workbook.sheetnames:
                df = pd.read_excel(file_path, sheet_name=sheet_name, header=None)
                structures[sheet_name] = {
                    'rows': df.shape[0],
                    'cols': df.shape[1],
                    'a1_content': df.iloc[0, 0] if not df.empty else None
                }
        except Exception as e:
            print(f"Error analyzing structure for {file_path.name}: {e}")
        return structures

    def _generate_templates(self, learned_structures: dict):
        """Generates and saves the final templates from the analysis results."""
        for report_type, structures in learned_structures.items():
            first_structure = structures[0]
            first_sheet_name = next(iter(first_structure))
            sheet_structure = first_structure[first_sheet_name]

            template_data = {
                'report_type': report_type,
                'structure': {
                    'total_rows': sheet_structure['rows'],
                    'total_cols': sheet_structure['cols']
                },
                'fixed_content': {
                    'report_title': {'row': 1, 'col': 1, 'value': sheet_structure.get('a1_content')}
                },
                'dynamic_fields': {}
            }
            self.templates[report_type] = template_data
            template_file_path = self.templates_path / f"{report_type}.json"
            try:
                with open(template_file_path, 'w', encoding='utf-8') as f:
                    json.dump(template_data, f, ensure_ascii=False, indent=4)
            except IOError as e:
                print(f"Error saving template {template_file_path}: {e}")

    def get_template_specification(self, report_type: str) -> dict:
        """Returns the specification for a given report type."""
        return self.templates.get(report_type, self._get_default_spec())

    def _get_default_spec(self) -> dict:
        """Returns a default template specification."""
        return {
            'report_type': '未知',
            'structure': {},
            'fixed_content': {},
            'dynamic_fields': {}
        }
