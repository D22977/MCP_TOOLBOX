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

    def parse_and_save(self, filepath: str, enable_verification: bool = True):
        """Parses a single Excel file and saves its complete data to the database."""
        try:
            print(f"--- Processing file: {os.path.basename(filepath)} ---")
            parsed_data = self.parse_excel_complete_data(filepath)
            if parsed_data and parsed_data.get('success'):
                self.save_complete_format_data(parsed_data)
                
                # 內建驗證機制
                if enable_verification:
                    print("  🔍 執行內建驗證...")
                    verification_result = self.verify_parsing_accuracy(filepath)
                    if verification_result['accuracy'] == 100.0:
                        print(f"  ✅ 驗證通過: {verification_result['accuracy']:.1f}% 準確率")
                    else:
                        print(f"  ⚠️ 驗證警告: {verification_result['accuracy']:.1f}% 準確率")
                        print(f"    缺少合併範圍: {verification_result['missing_merges']} 個")
                        print(f"    內容差異: {verification_result['content_differences']} 個")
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
                            'row': row,
                            'col': col,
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
                    'merged_cells': [str(r) for r in merged_ranges],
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
                            cell['alignment_info'], cell['is_merged'], 
                            cell.get('merge_range'), cell.get('is_top_left_of_merge', False)
                        ))
                    
                    cursor.executemany("INSERT INTO complete_cell_data (file_name, sheet_name, cell_address, cell_value, font_info, fill_info, border_info, alignment_info, is_merged, merge_range, is_top_left_of_merge) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", cells_to_insert)
                    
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

    # Helper methods for style extraction - 完整版本，不允許遺漏任何資訊
    def _extract_font_info(self, cell) -> Dict:
        """提取字體資訊 - 完整版本"""
        font_info = {}
        try:
            if cell.font:
                font_info['name'] = cell.font.name or 'Calibri'
                font_info['size'] = cell.font.size or 11
                font_info['bold'] = bool(cell.font.bold)
                font_info['italic'] = bool(cell.font.italic)
                font_info['underline'] = cell.font.underline or 'none'
                font_info['strike'] = bool(cell.font.strike)
                
                # 顏色處理
                if cell.font.color:
                    if hasattr(cell.font.color, 'rgb') and cell.font.color.rgb:
                        font_info['color'] = str(cell.font.color.rgb)
                    elif hasattr(cell.font.color, 'theme') and cell.font.color.theme is not None:
                        font_info['color_theme'] = cell.font.color.theme
                    elif hasattr(cell.font.color, 'indexed') and cell.font.color.indexed is not None:
                        font_info['color_indexed'] = cell.font.color.indexed
        except Exception as e:
            font_info['extraction_error'] = str(e)
        
        return font_info

    def _extract_fill_info(self, cell) -> Dict:
        """提取填充資訊 - 完整版本"""
        fill_info = {}
        try:
            if cell.fill:
                fill_info['pattern_type'] = cell.fill.patternType or 'none'
                
                # 前景色
                if hasattr(cell.fill, 'fgColor') and cell.fill.fgColor:
                    if hasattr(cell.fill.fgColor, 'rgb') and cell.fill.fgColor.rgb:
                        fill_info['fg_color'] = str(cell.fill.fgColor.rgb)
                    elif hasattr(cell.fill.fgColor, 'theme') and cell.fill.fgColor.theme is not None:
                        fill_info['fg_color_theme'] = cell.fill.fgColor.theme
                    elif hasattr(cell.fill.fgColor, 'indexed') and cell.fill.fgColor.indexed is not None:
                        fill_info['fg_color_indexed'] = cell.fill.fgColor.indexed
                
                # 背景色
                if hasattr(cell.fill, 'bgColor') and cell.fill.bgColor:
                    if hasattr(cell.fill.bgColor, 'rgb') and cell.fill.bgColor.rgb:
                        fill_info['bg_color'] = str(cell.fill.bgColor.rgb)
                    elif hasattr(cell.fill.bgColor, 'theme') and cell.fill.bgColor.theme is not None:
                        fill_info['bg_color_theme'] = cell.fill.bgColor.theme
                    elif hasattr(cell.fill.bgColor, 'indexed') and cell.fill.bgColor.indexed is not None:
                        fill_info['bg_color_indexed'] = cell.fill.bgColor.indexed
        except Exception as e:
            fill_info['extraction_error'] = str(e)
        
        return fill_info

    def _extract_border_info(self, cell) -> Dict:
        """提取邊框資訊 - 完整版本"""
        border_info = {}
        try:
            if cell.border:
                # 四個邊的樣式
                border_info['left_style'] = cell.border.left.style if cell.border.left else None
                border_info['right_style'] = cell.border.right.style if cell.border.right else None
                border_info['top_style'] = cell.border.top.style if cell.border.top else None
                border_info['bottom_style'] = cell.border.bottom.style if cell.border.bottom else None
                
                # 四個邊的顏色
                if cell.border.left and cell.border.left.color:
                    if hasattr(cell.border.left.color, 'rgb') and cell.border.left.color.rgb:
                        border_info['left_color'] = str(cell.border.left.color.rgb)
                
                if cell.border.right and cell.border.right.color:
                    if hasattr(cell.border.right.color, 'rgb') and cell.border.right.color.rgb:
                        border_info['right_color'] = str(cell.border.right.color.rgb)
                
                if cell.border.top and cell.border.top.color:
                    if hasattr(cell.border.top.color, 'rgb') and cell.border.top.color.rgb:
                        border_info['top_color'] = str(cell.border.top.color.rgb)
                
                if cell.border.bottom and cell.border.bottom.color:
                    if hasattr(cell.border.bottom.color, 'rgb') and cell.border.bottom.color.rgb:
                        border_info['bottom_color'] = str(cell.border.bottom.color.rgb)
        except Exception as e:
            border_info['extraction_error'] = str(e)
        
        return border_info

    def _extract_alignment_info(self, cell) -> Dict:
        """提取對齊資訊 - 完整版本"""
        alignment_info = {}
        try:
            if cell.alignment:
                # 保持原始值，不要用預設值替換None
                alignment_info['horizontal'] = cell.alignment.horizontal
                alignment_info['vertical'] = cell.alignment.vertical
                alignment_info['wrap_text'] = bool(cell.alignment.wrap_text)
                alignment_info['shrink_to_fit'] = bool(cell.alignment.shrink_to_fit)
                alignment_info['indent'] = cell.alignment.indent or 0
                alignment_info['text_rotation'] = cell.alignment.text_rotation or 0
        except Exception as e:
            alignment_info['extraction_error'] = str(e)
        
        return alignment_info
    
    def verify_parsing_accuracy(self, filepath: str, test_sheet: str = None, max_rows: int = 50, max_cols: int = 20) -> Dict[str, Any]:
        """內建驗證機制：驗證解析準確性"""
        
        try:
            filename = os.path.basename(filepath)
            
            # 1. 使用 openpyxl 直接讀取 (正確答案)
            with open(filepath, 'rb') as f:
                workbook = openpyxl.load_workbook(f, data_only=True)
            
            # 選擇測試工作表
            if test_sheet and test_sheet in workbook.sheetnames:
                sheet = workbook[test_sheet]
                sheet_name = test_sheet
            else:
                sheet = workbook.active
                sheet_name = sheet.title
            
            # 讀取原始合併範圍
            original_merged_ranges = set(str(r) for r in sheet.merged_cells.ranges)
            
            # 讀取原始儲存格內容 (限制範圍以提高效率)
            original_cells = {}
            for row in range(1, min(max_rows + 1, sheet.max_row + 1)):
                for col in range(1, min(max_cols + 1, sheet.max_column + 1)):
                    cell_coord = openpyxl.utils.get_column_letter(col) + str(row)
                    cell = sheet[cell_coord]
                    if cell.value is not None:
                        original_cells[cell_coord] = str(cell.value)
            
            # 2. 從資料庫讀取解析結果
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # 讀取合併範圍
                cursor.execute("""
                    SELECT DISTINCT merge_range 
                    FROM complete_cell_data 
                    WHERE file_name = ? AND sheet_name = ? AND is_merged = 1 AND merge_range IS NOT NULL
                """, (filename, sheet_name))
                
                db_merged_ranges = set(row[0] for row in cursor.fetchall())
                
                # 讀取儲存格內容
                cursor.execute("""
                    SELECT cell_address, cell_value 
                    FROM complete_cell_data 
                    WHERE file_name = ? AND sheet_name = ? AND cell_value IS NOT NULL
                """, (filename, sheet_name))
                
                db_cells = {row[0]: row[1] for row in cursor.fetchall()}
            
            # 3. 比對分析
            missing_merges = original_merged_ranges - db_merged_ranges
            extra_merges = db_merged_ranges - original_merged_ranges
            
            content_differences = 0
            for cell_addr, original_value in original_cells.items():
                db_value = db_cells.get(cell_addr, '')
                if original_value != db_value:
                    content_differences += 1
            
            # 4. 計算準確率
            total_merges = len(original_merged_ranges)
            total_cells = len(original_cells)
            
            merge_accuracy = ((total_merges - len(missing_merges)) / total_merges * 100) if total_merges > 0 else 100.0
            content_accuracy = ((total_cells - content_differences) / total_cells * 100) if total_cells > 0 else 100.0
            
            # 綜合準確率 (合併範圍權重30%，內容權重70%)
            overall_accuracy = (merge_accuracy * 0.3 + content_accuracy * 0.7)
            
            return {
                'accuracy': overall_accuracy,
                'merge_accuracy': merge_accuracy,
                'content_accuracy': content_accuracy,
                'missing_merges': len(missing_merges),
                'extra_merges': len(extra_merges),
                'content_differences': content_differences,
                'total_merges': total_merges,
                'total_cells': total_cells,
                'sheet_name': sheet_name
            }
            
        except Exception as e:
            return {
                'accuracy': 0.0,
                'error': str(e),
                'missing_merges': 0,
                'content_differences': 0
            }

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
