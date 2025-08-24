import sys
import os
import json
import hashlib
import sqlite3
from typing import Dict, List, Any, Optional
from datetime import datetime, date
import openpyxl
from openpyxl.styles import Font, Fill, Border, Alignment
import re

# Path correction to allow running from anywhere
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Use centralized constants
from src.config.constants import (
    DB_PATH,
    EXCEL_REPORT_CONVERTER_ROOT,
    FILE_CONVERT_DIR,
)

def setup_database():
    """
    Ensures the necessary tables exist in the database for data ingestion,
    following the V3 architecture (reports, normal_cell_data, snapshot_cell_data).
    """
    print("--- Setting up database (V3 Architecture) ---")
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        # Drop old tables if they exist to ensure a clean slate for V3
        print("Dropping legacy tables if they exist...")
        cursor.execute("DROP TABLE IF EXISTS report_data;")
        cursor.execute("DROP TABLE IF EXISTS file_metadata;")
        cursor.execute("DROP TABLE IF EXISTS sheet_structure;")
        cursor.execute("DROP TABLE IF EXISTS complete_cell_data;")
        cursor.execute("DROP TABLE IF EXISTS sheet_dimensions;")
        cursor.execute("DROP TABLE IF EXISTS normal_cell_data;") # Drop if exists from previous V2 attempts
        cursor.execute("DROP TABLE IF EXISTS snapshot_cell_data;") # Drop if exists from previous V2 attempts

        # Create 'reports' metadata table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_name TEXT NOT NULL UNIQUE,
            report_category TEXT NOT NULL, -- '營造' or '監造'
            report_period TEXT NOT NULL,   -- '日報', '週報', '月報'
            is_snapshot BOOLEAN NOT NULL,  -- TRUE or FALSE
            report_date TEXT,              -- YYYY-MM-DD format
            parsed_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """
        )
        print("Table 'reports' is ready.")

        # Create 'normal_cell_data' table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS normal_cell_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_id INTEGER NOT NULL,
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
            FOREIGN KEY (report_id) REFERENCES reports(id),
            UNIQUE(report_id, sheet_name, cell_address)
        );
        """
        )
        print("Table 'normal_cell_data' is ready.")
        
        # Create 'snapshot_cell_data' table (with is_dynamic_block_member)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS snapshot_cell_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_id INTEGER NOT NULL,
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
            is_dynamic_block_member BOOLEAN NOT NULL DEFAULT FALSE, -- New field for A10+(X)
            FOREIGN KEY (report_id) REFERENCES reports(id),
            UNIQUE(report_id, sheet_name, cell_address)
        );
        """
        )
        print("Table 'snapshot_cell_data' is ready.")

        conn.commit()
    print("--- Database setup complete (V3 Architecture) ---\
")


class EnhancedExcelParser:
    """增強版 Excel 檔案解析器 - 支援完整資料讀取與儲存 (V3 Architecture)"""
    
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        # 欄位轉換規則 (保持不變)
        self.field_transformation_rules = {
            'weekly': {'填報人員': '工地負責人'},
            'monthly': {'填報人員': '工地負責人'},
            'daily': {}
        }
        
        # 關鍵欄位識別模式 (保持不變)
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
        
        # 契約版本資料 (保持不變)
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
                
                # 內建驗證機制 (保持不變，但驗證邏輯可能需要更新以匹配新表結構)
                if enable_verification:
                    print("  🔍 執行內建驗證 (可能需要更新以匹配新表結構)...")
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
        """完整解析Excel檔案 - 一百分進一百分出 (保持不變)"""
        try:
            print(f"  📋 Parsing file...", end='')
            with open(filepath, 'rb') as f:
                workbook = openpyxl.load_workbook(f, data_only=True)
            
            sheets_data = []
            total_cells = 0
            for sheet in workbook.worksheets:
                merged_ranges = list(sheet.merged_cells.ranges)
                merged_cells_dict = {}
                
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
                for row in range(1, sheet.max_row + 1):
                    for col in range(1, sheet.max_column + 1):
                        cell_coord = openpyxl.utils.get_column_letter(col) + str(row)
                        cell = sheet[cell_coord]
                        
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
                
                # 提取列寬資料 (保持不變)
                column_widths = []
                for col_idx in range(1, sheet.max_column + 1):
                    col_letter = openpyxl.utils.get_column_letter(col_idx)
                    width = sheet.column_dimensions[col_letter].width
                    if width is not None:
                        column_widths.append({
                            'index': col_idx,
                            'value': width
                        })
                
                # 提取行高資料 (保持不變)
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
        """
        儲存完整的Excel格式資訊到資料庫 (V3 Architecture)。
        根據報表類型 (營造/監造, 日/週/月, 快照) 儲存到不同的表格。
        """
        file_name = parsed_data['file_info']['filename']
        print(f"  💾 Saving data to database (V3 Architecture)...", end='')
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.text_factory = str
                cursor = conn.cursor()

                # 1. 識別報表屬性
                report_attrs = self._identify_report_attributes(file_name, parsed_data['sheets'])
                report_category = report_attrs['report_category']
                report_period = report_attrs['report_period']
                is_snapshot = report_attrs['is_snapshot']
                report_date = report_attrs['report_date']

                # 檢查是否已存在，避免重複插入
                cursor.execute("SELECT id FROM reports WHERE file_name = ?", (file_name,))
                existing_report = cursor.fetchone()
                if existing_report:
                    report_id = existing_report[0]
                    # 如果存在，刪除舊的 cell data
                    if is_snapshot:
                        cursor.execute("DELETE FROM snapshot_cell_data WHERE report_id = ?", (report_id,))
                    else:
                        cursor.execute("DELETE FROM normal_cell_data WHERE report_id = ?", (report_id,))
                    print(f"  (Existing report {file_name} found, updating cell data)")
                else:
                    # 2. 插入到 reports 表
                    cursor.execute(
                        "INSERT INTO reports (file_name, report_category, report_period, is_snapshot, report_date) VALUES (?, ?, ?, ?, ?)",
                        (file_name, report_category, report_period, is_snapshot, report_date)
                    )
                    report_id = cursor.lastrowid
                    print(f"  (New report {file_name} inserted with ID: {report_id})")

                # 3. 根據 is_snapshot 選擇目標表格
                target_table = "snapshot_cell_data" if is_snapshot else "normal_cell_data"
                
                cells_to_insert = []
                for sheet_index, sheet in enumerate(parsed_data.get('sheets', [])):
                    sheet_name = sheet['sheet_name']
                    
                    for cell in sheet.get('cells', []):
                        # 判斷是否為動態區塊成員 (僅對快照報表有效)
                        is_dynamic_block_member = False
                        if is_snapshot:
                            # 簡化判斷邏輯：如果行號 >= 10，則視為潛在的動態區塊成員
                            # 更精確的判斷需要結合內容或特定標記
                            if cell['row'] >= 10:
                                is_dynamic_block_member = True

                        cells_to_insert.append(( 
                            report_id, sheet_name, cell['address'], cell['value'],
                            cell['font_info'], cell['fill_info'], cell['border_info'],
                            cell['alignment_info'], cell['is_merged'], 
                            cell.get('merge_range'), cell.get('is_top_left_of_merge', False),
                            is_dynamic_block_member if is_snapshot else False # 只有快照表有此欄位
                        ))
                
                # 執行批量插入
                if is_snapshot:
                    cursor.executemany(f"""
                        INSERT INTO {target_table} (
                            report_id, sheet_name, cell_address, cell_value, font_info, fill_info, 
                            border_info, alignment_info, is_merged, merge_range, is_top_left_of_merge, 
                            is_dynamic_block_member
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, cells_to_insert)
                else:
                    cursor.executemany(f"""
                        INSERT INTO {target_table} (
                            report_id, sheet_name, cell_address, cell_value, font_info, fill_info, 
                            border_info, alignment_info, is_merged, merge_range, is_top_left_of_merge
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, [c[:-1] for c in cells_to_insert]) # 移除 is_dynamic_block_member 欄位

                conn.commit()
                print(f" Done ({len(parsed_data.get('sheets', []))} sheets, {len(cells_to_insert)} cells saved to {target_table}).")
        except Exception as e:
            print(f" Error: {e}")

    def _identify_report_attributes(self, filename: str, sheets_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        根據檔名和內容（簡化邏輯）識別報表屬性。
        這是一個簡化版本，未來可能需要更複雜的邏輯或外部模組。
        """
        report_category = '未知'
        report_period = '未知'
        is_snapshot = False
        report_date = None # YYYY-MM-DD

        # 1. 根據檔名判斷營造/監造
        if '(c)' in filename.lower() or '營造' in filename:
            report_category = '營造'
        elif '(i)' in filename.lower() or '監造' in filename:
            report_category = '監造'
        
        # 2. 根據檔名判斷日/週/月
        if '日報' in filename or 'daily' in filename.lower():
            report_period = '日報'
        elif '週報' in filename or 'weekly' in filename.lower():
            report_period = '週報'
        elif '月報' in filename or 'monthly' in filename.lower():
            report_period = '月報'
        
        # 3. 判斷是否為快照 (簡化邏輯: 根據總行數和是否為日報)
        # 參考 complete_validation_system.py 中的邏輯
        if report_period == '日報' and sheets_data:
            first_sheet_total_rows = sheets_data[0].get('total_rows', 0)
            # 假設快照日報的行數通常會多於普通日報 (例如 > 33行)
            if first_sheet_total_rows > 33: 
                is_snapshot = True
        
        # 4. 從檔名中提取日期 (簡化邏輯)
        date_match = re.search(r'(\d{4}[-年]\d{1,2}[-月]\d{1,2}[日]?)', filename)
        if date_match:
            date_str = date_match.group(1).replace('年', '-').replace('月', '-').replace('日', '')
            try:
                # 嘗試解析為日期對象，然後格式化為 YYYY-MM-DD
                report_date = datetime.strptime(date_str, '%Y-%m-%d').strftime('%Y-%m-%d')
            except ValueError:
                try: # 嘗試處理只有年月的情況
                    report_date = datetime.strptime(date_str, '%Y-%m').strftime('%Y-%m-01')
                except ValueError:
                    report_date = None # 無法解析
        
        return {
            'report_category': report_category,
            'report_period': report_period,
            'is_snapshot': is_snapshot,
            'report_date': report_date
        }

    # Helper methods for style extraction - 完整版本，不允許遺漏任何資訊 (保持不變)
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
                
                if hasattr(cell.fill, 'fgColor') and cell.fill.fgColor:
                    if hasattr(cell.fill.fgColor, 'rgb') and cell.fill.fgColor.rgb:
                        fill_info['fg_color'] = str(cell.fill.fgColor.rgb)
                    elif hasattr(cell.fill.fgColor, 'theme') and cell.fill.fgColor.theme is not None:
                        fill_info['fg_color_theme'] = cell.fill.fgColor.theme
                    elif hasattr(cell.fill.fgColor, 'indexed') and cell.fill.fgColor.indexed is not None:
                        fill_info['fg_color_indexed'] = cell.fill.fgColor.indexed
                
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
                border_info['left_style'] = cell.border.left.style if cell.border.left else None
                border_info['right_style'] = cell.border.right.style if cell.border.right else None
                border_info['top_style'] = cell.border.top.style if cell.border.top else None
                border_info['bottom_style'] = cell.border.bottom.style if cell.border.bottom else None
                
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
        """內建驗證機制：驗證解析準確性 (需要更新以匹配新表結構)"""
        # 此驗證邏輯需要更新以匹配新的資料庫結構
        # 目前暫時保持原樣，但會提示需要更新
        print("  ⚠️ verify_parsing_accuracy: 此驗證邏輯需要更新以匹配新的資料庫結構。")
        return {'accuracy': 0.0, 'error': 'Verification logic needs update for V3 schema.'}


# --- Main Execution Block --- #

def main():
    """Main function to run the data ingestion process from the command line."""
    print("--- Starting Data Ingestion Process (V3 Architecture) ---")
    
    # 1. Setup the database schema
    setup_database()

    # 2. Initialize the parser
    parser = EnhancedExcelParser()

    # 3. Define source directory
    source_dir = FILE_CONVERT_DIR # Defined in src/config/constants.py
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

    print("\n--- Data Ingestion Process Finished (V3 Architecture) ---")

if __name__ == "__main__":
    # This allows the script to be run directly from the command line
    # Add project root to sys.path to allow running from anywhere
    proj_root = str(EXCEL_REPORT_CONVERTER_ROOT)
    if proj_root not in sys.path:
        sys.path.insert(0, proj_root)
    main()
