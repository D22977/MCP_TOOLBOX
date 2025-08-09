#!/usr/bin/env python3
"""
Template Analyzer - Based on the logic from tmp_rovodev_updated_fixed_content_analyzer.py
"""

import json
from datetime import datetime
from pathlib import Path
import pandas as pd
import sqlite3
import openpyxl # Added import for openpyxl

class TemplateAnalyzer:
    """Analyzes and defines the structure of report templates."""

    def __init__(self):
        self.templates = {}
        self.contract_changes = self._load_contract_changes()

    def _load_contract_changes(self) -> list[tuple[str, int]]:
        """Loads contract changes from the database."""
        db_path = r'C:\dev\excel_reports.db'
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT change_date, amount FROM contract_changes ORDER BY change_date")
            return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return []
        finally:
            if conn:
                conn.close()

    def get_contract_amount(self, report_date: str) -> int:
        """Gets the contract amount for a given report date."""
        # This is a simplified logic for now. Assumes report_date is in a comparable format.
        for change_date, amount in reversed(self.contract_changes):
            if report_date >= change_date:
                return amount
        return 0

    def learn_from_directory(self, directory_path: str):
        """Learns templates from a directory of excel files."""
        p = Path(directory_path)
        all_excel_files = list(p.glob('**/*.xlsx')) + list(p.glob('**/*.xls'))
        excel_files = [f for f in all_excel_files if not f.name.startswith('~$')]

        print(f"Scanning {len(excel_files)} excel files in {directory_path}...")

        for file in excel_files:
            try:
                # Analyze the structure of the excel file first
                structure = self._analyze_structure(file)
                if not structure: # Handle cases where structure analysis failed
                    print(f"Skipping file due to failed structure analysis: {file.name}")
                    continue

                # Determine report type using the extracted structure (including a1_content)
                report_type = self._determine_report_type(file, structure) # Pass structure
                if report_type == '未知':
                    print(f"Skipping unknown report type for file: {file.name}")
                    continue

                # Store the analysis result
                if report_type not in self.templates:
                    self.templates[report_type] = []
                self.templates[report_type].append(structure)
                print(f"Analyzed {report_type} from {file.name}")

            except Exception as e:
                print(f"Error analyzing file {file}: {e}")

        # Generate the final templates
        self._generate_templates()
        print(f"Learned templates for: {list(self.templates.keys())}")

    def _determine_report_type(self, file_path: Path, structure: dict) -> str:
        """Determines the report type from the file path, prioritizing content-based identification."""
        # First, try content-based identification (more accurate)
        content_type = self._identify_by_content(file_path, structure) # Pass structure
        if content_type != '未知':
            print(f"Detected {content_type} by content for: {file_path.name}")
            return content_type

        # Fallback to path/filename-based identification if content is inconclusive
        path_str = str(file_path).lower()
        
        if "監造日報表" in path_str or "監造日報" in path_str:
            return '監造日報'
        elif "監造週報表" in path_str or "監造週報" in path_str:
            return '監造週報'
        elif "監造月報表" in path_str or "監造月報" in path_str:
            return '監造月報'
        elif "營造日報表" in path_str or "營造日報" in path_str:
            return '營造日報'
        elif "營造週報表" in path_str or "營造週報" in path_str:
            return '營造週報'
        elif "營造月報表" in path_str or "營造月報" in path_str:
            return '營造月報'
        
        file_name_lower = file_path.name.lower()
        if "監造" in file_name_lower:
            if "日報" in file_name_lower:
                return '監造日報'
            elif "週報" in file_name_lower:
                return '監造週報'
            elif "月報" in file_name_lower:
                return '監造月報'
        elif "營造" in file_name_lower:
            if "日報" in file_name_lower:
                return '營造日報'
            elif "週報" in file_name_lower:
                return '營造週報'
            elif "月報" in file_name_lower:
                return '營造月報'
        
        print(f"Could not determine report type for: {file_path.name}")
        return '未知'

    def _identify_by_content(self, file_path: Path, structure: dict) -> str: # Added structure parameter
        """Identifies report type based on content (similar to SupervisionReportProcessorV2)."""
        try:
            # Extract content_text from the structure (already read by _analyze_structure)
            first_sheet_name = next(iter(structure)) # Assuming only one sheet is relevant for content analysis
            content_text = pd.read_excel(file_path, sheet_name=first_sheet_name, nrows=100).to_string()
            a1_content = structure[first_sheet_name].get('a1_content') # Get A1 content from structure

            print(f"--- Analyzing content for: {file_path.name} ---")
            # print(f"Content Text Sample: {content_text[:500]}...") # Print a sample of content_text

            supervision_daily_keywords = [
                '公共工程監造日報表', '監造日報', '本日天氣', '填報日期',
                '監造單位', '監造工程師', '品質管制', '施工查核',
                '工程名稱', '施工地點', '契約金額', '開工日期', '預定完工日期', '實際完工日期',
                '監造紀錄', '重要事項', '檢查項目', '檢查結果', '處理情形', '備註'
            ]
            supervision_weekly_keywords = [
                '公共工程監造週報表', '監造週報', '本週',
                '監造單位', '監造工程師', '品質管制', '施工查核',
                '工程名稱', '施工地點', '契約金額', '開工日期', '預定完工日期', '實際完工日期',
                '監造紀錄', '重要事項', '檢查項目', '檢查結果', '處理情形', '備註'
            ]
            supervision_monthly_keywords = [
                '公共工程監造月報表', '監造月報', '本月',
                '監造單位', '監造工程師', '品質管制', '施工查核',
                '工程名稱', '施工地點', '契約金額', '開工日期', '預定完工日期', '實際完工日期',
                '監造紀錄', '重要事項', '檢查項目', '檢查結果', '處理情形', '備註'
            ]

            construction_daily_keywords = [
                '建築物施工日誌', '施工日誌', '本日天氣', '填報日期',
                '承攬廠商名稱', '依施工計畫書執行', '營造廠', '累計工期', '剩餘工期',
                '工程名稱', '施工地點', '契約金額', '開工日期', '預定完工日期', '實際完工日期',
                '施工項目', '數量', '單位', '完成面', '檢查', '不合格', '改善', '備註'
            ]
            construction_weekly_keywords = [
                '建築物施工週報表', '施工週報', '本週',
                '承攬廠商名稱', '依施工計畫書執行', '營造廠', '累計工期', '剩餘工期',
                '工程名稱', '施工地點', '契約金額', '開工日期', '預定完工日期', '實際完工日期',
                '施工紀錄', '重要事項', '檢查項目', '檢查結果', '處理情形', '備註'
            ]
            construction_monthly_keywords = [
                '建築物施工月報表', '施工月報', '本月',
                '承攬廠商名稱', '依施工計畫書執行', '營造廠', '累計工期', '剩餘工期',
                '工程名稱', '施工地點', '契約金額', '開工日期', '預定完工日期', '實際完工日期',
                '施工紀錄', '重要事項', '檢查項目', '檢查結果', '處理情形', '備註'
            ]

            # Initialize scores for each specific report type
            scores = {
                '監造日報': 0,
                '監造週報': 0,
                '監造月報': 0,
                '營造日報': 0,
                '營造週報': 0,
                '營造月報': 0
            }

            # --- A1 Cell Content Based Scoring (Highest Priority) ---
            if a1_content:
                if "公共工程監造日報表" in str(a1_content):
                    scores['監造日報'] += 100 # High score for direct match
                elif "建築物施工日誌" in str(a1_content):
                    scores['營造日報'] += 100 # High score for direct match
                # Add more A1 content checks for weekly/monthly if needed

            # Score based on keywords
            for keyword in supervision_daily_keywords:
                if keyword in content_text:
                    scores['監造日報'] += 10 if keyword.startswith('公共工程監造') else 1
            for keyword in supervision_weekly_keywords:
                if keyword in content_text:
                    scores['監造週報'] += 10 if keyword.startswith('公共工程監造') else 1
            for keyword in supervision_monthly_keywords:
                if keyword in content_text:
                    scores['監造月報'] += 10 if keyword.startswith('公共工程監造') else 1

            for keyword in construction_daily_keywords:
                if keyword in content_text:
                    scores['營造日報'] += 10 if keyword.startswith('建築物施工') else 1
            for keyword in construction_weekly_keywords:
                if keyword in content_text:
                    scores['營造週報'] += 10 if keyword.startswith('建築物施工') else 1
            for keyword in construction_monthly_keywords:
                if keyword in content_text:
                    scores['營造月報'] += 10 if keyword.startswith('建築物施工') else 1

            # Add base score if '監造' or '營造' is present in content
            if '監造' in content_text:
                scores['監造日報'] += 1
                scores['監造週報'] += 1
                scores['監造月報'] += 1
            if '營造' in content_text:
                scores['營造日報'] += 1
                scores['營造週報'] += 1
                scores['營造月報'] += 1

            # --- Structural Scoring (for Daily Reports) ---
            current_rows = structure[first_sheet_name].get('rows', 0)
            typical_daily_rows = {
                '監造日報': 34, # Typical rows for Supervision Daily Report
                '營造日報': 55  # Typical rows for Construction Daily Report
            }

            for report_type, expected_rows in typical_daily_rows.items():
                if abs(current_rows - expected_rows) <= 5: # Within 5 rows
                    scores[report_type] += 5 # Add a significant bonus for structural match
                elif abs(current_rows - expected_rows) <= 10: # Within 10 rows
                    scores[report_type] += 2 # Smaller bonus

            print(f"Scores for {file_path.name}: {scores}")

            # Determine the best match
            best_match = '未知'
            max_score = 0

            for report_type, score in scores.items():
                if score > max_score:
                    max_score = score
                    best_match = report_type
                elif score == max_score and score > 0: # Handle ties, prefer daily if tied
                    if '日報' in report_type and '日報' not in best_match: # Prefer daily if tied
                        best_match = report_type
                    elif '週報' in report_type and '週報' not in best_match and '日報' not in best_match: # Prefer weekly if tied and no daily
                        best_match = report_type

            print(f"Best match for {file_path.name}: {best_match} (Score: {max_score})")
            return best_match

        except Exception as e:
            print(f"Error during content-based identification for {file_path.name}: {e}")
            return '未知'

    def _analyze_structure(self, file_path: Path) -> dict:
        """Analyzes the structure of an excel file, including A1 cell content."""
        import openpyxl
        structures = {}
        try:
            workbook = openpyxl.load_workbook(file_path, data_only=True) # data_only=True to get cell values, not formulas
            for sheet_name in workbook.sheetnames:
                # Read the entire sheet into a pandas DataFrame
                df = pd.read_excel(file_path, sheet_name=sheet_name, header=None) # Read without header

                # Extract content from specific cells using .iloc (0-indexed)
                a1_content = df.iloc[0, 0] if not df.empty and df.shape[0] > 0 and df.shape[1] > 0 else None
                b3_content = df.iloc[2, 1] if not df.empty and df.shape[0] > 2 and df.shape[1] > 1 else None
                h2_content = df.iloc[1, 7] if not df.empty and df.shape[0] > 1 and df.shape[1] > 7 else None
                d4_content = df.iloc[3, 3] if not df.empty and df.shape[0] > 3 and df.shape[1] > 3 else None
                c5_content = df.iloc[4, 2] if not df.empty and df.shape[0] > 4 and df.shape[1] > 2 else None

                structures[sheet_name] = {
                    'rows': df.shape[0],
                    'cols': df.shape[1],
                    'non_empty_cells': df.count().sum(),
                    'a1_content': a1_content,
                    'b3_content': b3_content,
                    'h2_content': h2_content,
                    'd4_content': d4_content,
                    'c5_content': c5_content
                }
        except Exception as e:
            print(f"Error analyzing structure for {file_path.name}: {e}")
        return structures

    def _generate_templates(self):
        """Generates the final templates from the analysis results."""
        for report_type, structures in self.templates.items():
            # For simplicity, we'll take the structure from the first analyzed file of each type
            # In a real-world scenario, this might involve more sophisticated aggregation or user input
            first_structure = structures[0]
            first_sheet_name = next(iter(first_structure))
            sheet_structure = first_structure[first_sheet_name]

            # Extract fixed content based on common locations
            # These are assumptions based on typical report layouts
            fixed_content = {
                'report_title': {'row': 1, 'col': 1, 'value': sheet_structure.get('a1_content')},
                'project_name': {'row': 3, 'col': 2, 'value': sheet_structure.get('b3_content')}
            }

            dynamic_fields = {
                'report_date': {'row': 2, 'col': 8, 'value': sheet_structure.get('h2_content')},
                'weather': {'row': 4, 'col': 3, 'value': sheet_structure.get('d4_content')},
                'contract_amount': {'row': 5, 'col': 3, 'value': sheet_structure.get('c5_content')}
            }

            self.templates[report_type] = {
                'template_type': report_type,
                'structure': {
                    'total_rows': sheet_structure['rows'],
                    'total_cols': sheet_structure['cols']
                },
                'fixed_content': fixed_content,
                'dynamic_fields': dynamic_fields
            }

    def get_template_specification(self, report_type: str) -> dict:
        """Returns the specification for a given report type."""
        return self.templates.get(report_type, self._get_default_spec())

    def _get_default_spec(self) -> dict:
        """Returns a default template specification."""
        return {
            'template_type': '未知',
            'structure': {
                'total_rows': 0,
                'total_cols': 0,
                'signature': ''
            },
            'fixed_content': {},
            'dynamic_fields': {}
        }