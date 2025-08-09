"""
增強版 Excel 檔案解析器
支援完整的格式分析、範本匹配和智能資料擷取
- 可直接執行以導入數據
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
        conn.commit()
    print("--- Database setup complete ---\n")


class EnhancedExcelParser:
    """增強版 Excel 檔案解析器 - 支援完整資料讀取與儲存"""
    
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        # The rest of the __init__ method remains the same as the original file
        # 欄位轉換規則
        self.field_transformation_rules = {
            'weekly': {'填報人員': '工地負責人'},
            'monthly': {'填報人員': '工地負責人'},
            'daily': {}
        }
        
        # 關鍵欄位識別模式
        self.field_patterns = {
            'fill_date': [
                r'填報日期', r'填報時間', r'報告日期', r'填寫日期',
                r'Fill\s*Date', r'Report\s*Date'
            ],
            'completion_date': [
                r'完工日期', r'完成日期', r'結束日期', r'竣工日期',
                r'Completion\s*Date', r'Finish\s*Date'
            ],
            'actual_cost': [
                r'實際花費', r'實際成本', r'實際金額', r'花費金額',
                r'Actual\s*Cost', r'Real\s*Cost', r'實際.*費用'
            ],
            'responsible_person': [
                r'工地負責人', r'負責人', r'填報人員', r'專案負責人',
                r'Project\s*Manager', r'Responsible\s*Person'
            ],
            'project_name': [
                r'工地名稱', r'專案名稱', r'工程名稱', r'計畫名稱',
                r'Project\s*Name', r'Site\s*Name'
            ],
            'progress': [
                r'工程進度', r'進度', r'完成度', r'進度百分比',
                r'Progress', r'Completion\s*Rate'
            ]
        }
        
        # 契約版本資料
        self.contract_versions = [
            {'version': 'V1', 'start_date': date(1900, 1, 1), 'end_date': date(2024, 3, 26), 'amount': 259250000},
            {'version': 'V2', 'start_date': date(2024, 3, 27), 'end_date': date(2025, 5, 19), 'amount': 259055906},
            {'version': 'V3', 'start_date': date(2025, 5, 20), 'end_date': date(2099, 12, 31), 'amount': 259250000}
        ]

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
                cells = []
                for row in sheet.iter_rows():
                    for cell in row:
                        if cell.value is None and not cell.has_style:
                            continue
                        
                        cells.append({
                            'address': cell.coordinate,
                            'value': str(cell.value) if cell.value is not None else None,
                            'font_info': json.dumps(self._extract_font_info(cell), ensure_ascii=False),
                            'fill_info': json.dumps(self._extract_fill_info(cell), ensure_ascii=False),
                            'border_info': json.dumps(self._extract_border_info(cell), ensure_ascii=False),
                            'alignment_info': json.dumps(self._extract_alignment_info(cell), ensure_ascii=False),
                            'is_merged': cell.coordinate in sheet.merged_cells
                        })
                
                total_cells += len(cells)
                
                # 提取列寬資料
                column_widths = []
                for col_idx in range(1, sheet.max_column + 1):
                    col_letter = openpyxl.utils.get_column_letter(col_idx)
                    width = sheet.column_dimensions[col_letter].width
                    if width is not None:
                        column_widths.append({
                            'index': col_idx,
                            'value': width
                        })
                
                # 提取行高資料
                row_heights = []
                for row_idx in range(1, sheet.max_row + 1):
                    height = sheet.row_dimensions[row_idx].height
                    if height is not None:
                        row_heights.append({
                            'index': row_idx,
                            'value': height
                        })
                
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
                'sheets': sheets_data
            }
        except Exception as e:
            print(f" Error: {e}")
            return {'success': False, 'error': str(e)}

    def save_complete_format_data(self, parsed_data: Dict[str, Any]):
        """儲存完整的Excel格式資訊到資料庫 (no longer needs db_manager)."""
        file_name = parsed_data['file_info']['filename']
        print(f"  💾 Saving data to database...", end='')
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.text_factory = str
                cursor = conn.cursor()
                cursor.execute("DELETE FROM sheet_structure WHERE file_name = ?", (file_name,))
                cursor.execute("DELETE FROM complete_cell_data WHERE file_name = ?", (file_name,))
                cursor.execute("DELETE FROM sheet_dimensions WHERE file_name = ?", (file_name,))

                for sheet_index, sheet in enumerate(parsed_data.get('sheets', [])):
                    sheet_name = sheet['sheet_name']
                    cursor.execute("INSERT INTO sheet_structure (file_name, sheet_name, sheet_index, total_rows, total_columns) VALUES (?, ?, ?, ?, ?)",
                                   (file_name, sheet_name, sheet_index, sheet['total_rows'], sheet['total_columns']))

                    cells_to_insert = []
                    for cell in sheet.get('cells', []):
                        cells_to_insert.append((
                            file_name, sheet_name, cell['address'], cell['value'],
                            cell['font_info'], cell['fill_info'], cell['border_info'],
                            cell['alignment_info'], cell['is_merged']
                        ))
                    
                    cursor.executemany("INSERT INTO complete_cell_data (file_name, sheet_name, cell_address, cell_value, font_info, fill_info, border_info, alignment_info, is_merged) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", cells_to_insert)
                    
                    # 儲存列寬資料
                    for col_width in sheet.get('column_widths', []):
                        cursor.execute("INSERT INTO sheet_dimensions (file_name, sheet_name, dimension_type, index_number, dimension_value) VALUES (?, ?, ?, ?, ?)",
                                     (file_name, sheet_name, 'column_width', col_width['index'], col_width['value']))
                    
                    # 儲存行高資料
                    for row_height in sheet.get('row_heights', []):
                        cursor.execute("INSERT INTO sheet_dimensions (file_name, sheet_name, dimension_type, index_number, dimension_value) VALUES (?, ?, ?, ?, ?)",
                                     (file_name, sheet_name, 'row_height', row_height['index'], row_height['value']))
                
                conn.commit()
                print(f" Done ({len(parsed_data.get('sheets', []))}) sheets).")
        except Exception as e:
            print(f" Error: {e}")

    # Helper methods for style extraction (simplified for brevity, can be expanded)
    def _extract_font_info(self, cell) -> Dict:
        try:
            return {'name': cell.font.name, 'size': cell.font.size, 'bold': cell.font.bold, 'italic': cell.font.italic, 'color': str(cell.font.color.rgb) if cell.font.color and hasattr(cell.font.color, 'rgb') else None}
        except: return {}

    def _extract_fill_info(self, cell) -> Dict:
        try:
            return {'pattern': cell.fill.patternType, 'fg_color': str(cell.fill.fgColor.rgb) if hasattr(cell.fill, 'fgColor') and cell.fill.fgColor and hasattr(cell.fill.fgColor, 'rgb') else None}
        except: return {}

    def _extract_border_info(self, cell) -> Dict:
        try:
            return {'left': cell.border.left.style, 'right': cell.border.right.style, 'top': cell.border.top.style, 'bottom': cell.border.bottom.style}
        except: return {}

    def _extract_alignment_info(self, cell) -> Dict:
        try:
            return {'horizontal': cell.alignment.horizontal, 'vertical': cell.alignment.vertical, 'wrap_text': cell.alignment.wrap_text}
        except: return {}

# --- Main Execution Block --- #

def main():
    """Main function to run the data ingestion process from the command line."""
    print("--- Starting Data Ingestion Process ---")
    
    # 1. Setup the database schema
    setup_database()

    # 2. Initialize the parser
    parser = EnhancedExcelParser()

    # 3. Define source directory
    project_root = r'C:\dev\excel_report_converter'
    source_dir = os.path.join(project_root, 'file_convert')
    if not os.path.exists(source_dir):
        print(f"❌ Source directory not found: {source_dir}")
        return

    # 4. Find all Excel files to process
    files_to_process = []
    for root, _, files in os.walk(source_dir):
        for file in files:
            if file.endswith('.xlsx') and not file.startswith('~$'):
                files_to_process.append(os.path.join(root, file))

    if not files_to_process:
        print("No Excel files found to process.")
        return

    print(f"Found {len(files_to_process)} Excel files to ingest.\n")

    # 5. Process each file
    for i, filepath in enumerate(files_to_process):
        parser.parse_and_save(filepath)
        print("-" * 50)

    print("\n--- Data Ingestion Process Finished ---")

if __name__ == "__main__":
    # This allows the script to be run directly from the command line
    # Add project root to sys.path to allow running from anywhere
    project_root = r'C:\dev\excel_report_converter'
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    main()
