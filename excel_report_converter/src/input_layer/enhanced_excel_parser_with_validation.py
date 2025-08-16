"""
增強版 Excel 檔案解析器 - 添加100%自我驗證功能
支援完整的格式分析、範本匹配和智能資料擷取
- 可直接執行以導入數據
- 新增：讀取 >> 資料庫 >> 100%還原 >> 驗證流程

這是原始 enhanced_excel_parser.py 的升級版本，整合了100%自我驗證功能
"""

import os
import sys
import json
import hashlib
import sqlite3
from typing import Dict, List, Any, Optional
from datetime import datetime, date
import openpyxl
from openpyxl.styles import Font, Fill, Border, Alignment
import re

# --- Database Setup --- #

# The single source of truth for the database path
DB_PATH = r'C:\dev\excel_report_converter\excel_reports.db'

def setup_database():
    """Ensures the necessary tables exist in the database for data ingestion."""
    print("--- Setting up database ---")
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        # Drop old, incorrect tables if they exist to ensure a clean slate
        print("Dropping legacy tables if they exist (e.g., report_data)...")
        cursor.execute("DROP TABLE IF EXISTS report_data;")
        cursor.execute("DROP TABLE IF EXISTS file_metadata;")
        cursor.execute("DROP TABLE IF EXISTS sheet_structure;")
        cursor.execute("DROP TABLE IF EXISTS complete_cell_data;")

        # Create the table for storing sheet structure information
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS sheet_structure (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_name TEXT NOT NULL,
            sheet_name TEXT NOT NULL,
            sheet_index INTEGER NOT NULL,
            total_rows INTEGER,
            total_columns INTEGER,
            UNIQUE(file_name, sheet_name)
        );
        """
        )
        print("Table 'sheet_structure' is ready.")

        # Create the table for storing complete cell data
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS complete_cell_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_name TEXT NOT NULL,
            sheet_name TEXT NOT NULL,
            cell_address TEXT NOT NULL,
            cell_value TEXT,
            font_info TEXT,
            fill_info TEXT,
            border_info TEXT,
            alignment_info TEXT,
            is_merged BOOLEAN,
            merge_range TEXT,
            is_top_left_of_merge BOOLEAN,
            UNIQUE(file_name, sheet_name, cell_address)
        );
        """
        )
        print("Table 'complete_cell_data' is ready.")
        
        # Create the table for storing sheet dimensions (列寬行高)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS sheet_dimensions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_name TEXT NOT NULL,
            sheet_name TEXT NOT NULL,
            dimension_type TEXT NOT NULL,
            index_number INTEGER NOT NULL,
            dimension_value REAL,
            UNIQUE(file_name, sheet_name, dimension_type, index_number)
        );
        """
        )
        print("Table 'sheet_dimensions' is ready.")
        
        # 新增：驗證結果表
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS validation_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_name TEXT NOT NULL,
            validation_type TEXT NOT NULL,
            total_cells INTEGER,
            matched_cells INTEGER,
            accuracy_percentage REAL,
            validation_details TEXT,
            validated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(file_name, validation_type)
        );
        """
        )
        print("Table 'validation_results' is ready.")
        
        conn.commit()
    print("--- Database setup complete ---\n")


class EnhancedExcelParser:
    """增強版 Excel 檔案解析器 - 支援完整資料讀取與儲存 + 100%自我驗證"""
    
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        # 保留原始的欄位轉換規則和模式
        self.field_transformation_rules = {
            'weekly': {'填報人員': '工地負責人'},
            'monthly': {'填報人員': '工地負責人'},
            'daily': {}
        }
        
        self.field_patterns = {
            'fill_date': [r'填報日期', r'填報時間', r'報告日期', r'填寫日期', r'Fill\s*Date', r'Report\s*Date'],
            'completion_date': [r'完工日期', r'完成日期', r'結束日期', r'竣工日期', r'Completion\s*Date', r'Finish\s*Date'],
            'actual_cost': [r'實際花費', r'實際成本', r'實際金額', r'花費金額', r'Actual\s*Cost', r'Real\s*Cost', r'實際.*費用'],
            'responsible_person': [r'工地負責人', r'負責人', r'填報人員', r'專案負責人', r'Project\s*Manager', r'Responsible\s*Person'],
            'project_name': [r'工地名稱', r'專案名稱', r'工程名稱', r'計畫名稱', r'Project\s*Name', r'Site\s*Name'],
            'progress': [r'工程進度', r'進度', r'完成度', r'進度百分比', r'Progress', r'Completion\s*Rate']
        }
        
        self.contract_versions = [
            {'version': 'V1', 'start_date': date(1900, 1, 1), 'end_date': date(2024, 3, 26), 'amount': 259250000},
            {'version': 'V2', 'start_date': date(2024, 3, 27), 'end_date': date(2025, 5, 19), 'amount': 259055906},
            {'version': 'V3', 'start_date': date(2025, 5, 20), 'end_date': date(2099, 12, 31), 'amount': 259250000}
        ]

    # 保留原始方法
    def parse_and_save(self, filepath: str):
        """Parses a single Excel file and saves its complete data to the database."""
        try:
            print(f"--- Processing file: {os.path.basename(filepath)} ---")
            parsed_data = self.parse_excel_complete_data(filepath)
            if parsed_data and parsed_data.get('success'):
                self.save_complete_format_data(parsed_data)
            else:
                error_msg = parsed_data.get('error', 'Unknown parsing error')
                print(f"  ❌ Failed to parse: {error_msg}")
        except Exception as e:
            print(f"  ❌ An unexpected error occurred during parse_and_save: {e}")

    def parse_excel_complete_data(self, filepath: str) -> Dict[str, Any]:
        """完整解析Excel檔案 - 一百分進一百分出"""
        try:
            print(f"  📋 Parsing file...", end='')
            with open(filepath, 'rb') as f:
                workbook = openpyxl.load_workbook(f, data_only=True)
            
            sheets_data = []
            total_cells = 0
            for sheet in workbook.worksheets:
                # 先獲取所有合併範圍資訊 - 更精確的檢測
                merged_ranges = list(sheet.merged_cells.ranges)
                merged_cells_dict = {}
                
                # 記錄所有合併範圍的詳細資訊
                for merged_range in merged_ranges:
                    range_str = str(merged_range)
                    for row in range(merged_range.min_row, merged_range.max_row + 1):
                        for col in range(merged_range.min_col, merged_range.max_col + 1):
                            cell_coord = openpyxl.utils.get_column_letter(col) + str(row)
                            merged_cells_dict[cell_coord] = {
                                'is_merged': True,
                                'merge_range': range_str,
                                'is_top_left': (row == merged_range.min_row and col == merged_range.min_col),
                                'merge_min_row': merged_range.min_row,
                                'merge_max_row': merged_range.max_row,
                                'merge_min_col': merged_range.min_col,
                                'merge_max_col': merged_range.max_col
                            }
                
                cells = []
                # 遍歷所有可能的儲存格，不跳過任何一個
                for row in range(1, sheet.max_row + 1):
                    for col in range(1, sheet.max_column + 1):
                        cell_coord = openpyxl.utils.get_column_letter(col) + str(row)
                        cell = sheet[cell_coord]
                        
                        # 獲取合併資訊
                        merge_info = merged_cells_dict.get(cell_coord, {'is_merged': False})
                        
                        cells.append({
                            'address': cell_coord,
                            'value': str(cell.value) if cell.value is not None else None,
                            'font_info': json.dumps(self._extract_font_info(cell), ensure_ascii=False),
                            'fill_info': json.dumps(self._extract_fill_info(cell), ensure_ascii=False),
                            'border_info': json.dumps(self._extract_border_info(cell), ensure_ascii=False),
                            'alignment_info': json.dumps(self._extract_alignment_info(cell), ensure_ascii=False),
                            'is_merged': merge_info['is_merged'],
                            'merge_range': merge_info.get('merge_range'),
                            'is_top_left_of_merge': merge_info.get('is_top_left', False)
                        })
                
                total_cells += len(cells)
                
                # 提取列寬資料
                column_widths = []
                for col_idx in range(1, sheet.max_column + 1):
                    col_letter = openpyxl.utils.get_column_letter(col_idx)
                    width = sheet.column_dimensions[col_letter].width
                    if width is not None:
                        column_widths.append({'index': col_idx, 'value': width})
                
                # 提取行高資料
                row_heights = []
                for row_idx in range(1, sheet.max_row + 1):
                    height = sheet.row_dimensions[row_idx].height
                    if height is not None:
                        row_heights.append({'index': row_idx, 'value': height})
                
                sheets_data.append({
                    'sheet_name': sheet.title,
                    'total_rows': sheet.max_row,
                    'total_columns': sheet.max_column,
                    'cells': cells,
                    'column_widths': column_widths,
                    'row_heights': row_heights
                })
            
            print(f" Done ({total_cells} cells).")
            return {
                'success': True,
                'file_info': {'filename': os.path.basename(filepath)},
                'sheets': sheets_data,
                'total_cells': total_cells
            }
        except Exception as e:
            print(f" Error: {e}")
            return {'success': False, 'error': str(e)}