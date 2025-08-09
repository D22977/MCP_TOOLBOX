#!/usr/bin/env python3
"""
完整格式資料驗證器
1. 建立 complete_cell_data 表格
2. 從現有Excel檔案匯入完整格式資料
3. 驗證格式資料的完整性
"""

import sqlite3
import json
import openpyxl
import os
from pathlib import Path
from typing import Dict, Any, List

class CompleteFormatDataValidator:
    """完整格式資料驗證器"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_path = db_path
        self.source_dir = Path("file_convert")
        
    def setup_complete_cell_data_table(self):
        """建立 complete_cell_data 表格"""
        
        print("🔧 建立 complete_cell_data 表格...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 刪除舊表格（如果存在）
        cursor.execute("DROP TABLE IF EXISTS complete_cell_data")
        
        # 建立新表格
        cursor.execute("""
            CREATE TABLE complete_cell_data (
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
            )
        """)
        
        conn.commit()
        conn.close()
        
        print("✅ complete_cell_data 表格建立完成")
    
    def import_excel_format_data(self, excel_file: str):
        """從Excel檔案匯入完整格式資料"""
        
        print(f"📥 匯入格式資料: {excel_file}")
        
        if not os.path.exists(excel_file):
            print(f"❌ 檔案不存在: {excel_file}")
            return False
        
        try:
            # 載入Excel檔案
            workbook = openpyxl.load_workbook(excel_file, data_only=False)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            file_name = os.path.basename(excel_file)
            total_cells = 0
            
            # 刪除該檔案的舊資料
            cursor.execute("DELETE FROM complete_cell_data WHERE file_name = ?", (file_name,))
            
            # 處理每個工作表
            for sheet in workbook.worksheets:
                sheet_name = sheet.title
                print(f"  📋 處理工作表: {sheet_name}")
                
                cells_data = []
                
                # 處理每個儲存格
                for row in sheet.iter_rows():
                    for cell in row:
                        # 跳過完全空白的儲存格
                        if cell.value is None and not cell.has_style:
                            continue
                        
                        # 擷取格式資訊
                        font_info = self._extract_font_info(cell)
                        fill_info = self._extract_fill_info(cell)
                        border_info = self._extract_border_info(cell)
                        alignment_info = self._extract_alignment_info(cell)
                        
                        # 檢查是否為合併儲存格
                        is_merged = cell.coordinate in sheet.merged_cells
                        
                        cells_data.append((
                            file_name,
                            sheet_name,
                            cell.coordinate,
                            str(cell.value) if cell.value is not None else None,
                            json.dumps(font_info, ensure_ascii=False),
                            json.dumps(fill_info, ensure_ascii=False),
                            json.dumps(border_info, ensure_ascii=False),
                            json.dumps(alignment_info, ensure_ascii=False),
                            is_merged
                        ))
                
                # 批次插入資料
                cursor.executemany("""
                    INSERT INTO complete_cell_data 
                    (file_name, sheet_name, cell_address, cell_value, 
                     font_info, fill_info, border_info, alignment_info, is_merged)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, cells_data)
                
                total_cells += len(cells_data)
                print(f"    ✅ {len(cells_data)} 個儲存格")
            
            conn.commit()
            conn.close()
            
            print(f"✅ 匯入完成: {total_cells} 個儲存格")
            return True
            
        except Exception as e:
            print(f"❌ 匯入失敗: {e}")
            return False
    
    def _extract_font_info(self, cell) -> Dict:
        """擷取字體資訊"""
        try:
            font_info = {}
            
            if cell.font.name:
                font_info['name'] = cell.font.name
            
            if cell.font.size:
                font_info['size'] = cell.font.size
            
            if cell.font.bold is not None:
                font_info['bold'] = cell.font.bold
            
            if cell.font.italic is not None:
                font_info['italic'] = cell.font.italic
            
            # 處理顏色
            if cell.font.color and hasattr(cell.font.color, 'rgb'):
                try:
                    font_info['color'] = str(cell.font.color.rgb)
                except:
                    pass
            
            return font_info
            
        except Exception:
            return {}
    
    def _extract_fill_info(self, cell) -> Dict:
        """擷取填充資訊"""
        try:
            fill_info = {}
            
            if hasattr(cell.fill, 'patternType') and cell.fill.patternType:
                fill_info['pattern'] = cell.fill.patternType
            
            if hasattr(cell.fill, 'fgColor') and cell.fill.fgColor:
                try:
                    if hasattr(cell.fill.fgColor, 'rgb'):
                        fill_info['fg_color'] = str(cell.fill.fgColor.rgb)
                except:
                    pass
            
            return fill_info
            
        except Exception:
            return {}
    
    def _extract_border_info(self, cell) -> Dict:
        """擷取邊框資訊"""
        try:
            border_info = {}
            
            if cell.border.left and cell.border.left.style:
                border_info['left'] = {'style': cell.border.left.style}
            
            if cell.border.right and cell.border.right.style:
                border_info['right'] = {'style': cell.border.right.style}
            
            if cell.border.top and cell.border.top.style:
                border_info['top'] = {'style': cell.border.top.style}
            
            if cell.border.bottom and cell.border.bottom.style:
                border_info['bottom'] = {'style': cell.border.bottom.style}
            
            return border_info
            
        except Exception:
            return {}
    
    def _extract_alignment_info(self, cell) -> Dict:
        """擷取對齊資訊"""
        try:
            alignment_info = {}
            
            if cell.alignment.horizontal:
                alignment_info['horizontal'] = cell.alignment.horizontal
            
            if cell.alignment.vertical:
                alignment_info['vertical'] = cell.alignment.vertical
            
            if cell.alignment.wrap_text is not None:
                alignment_info['wrap_text'] = cell.alignment.wrap_text
            
            return alignment_info
            
        except Exception:
            return {}
    
    def validate_format_data_completeness(self):
        """驗證格式資料的完整性"""
        
        print("🔍 驗證格式資料完整性...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 檢查總資料量
        cursor.execute("SELECT COUNT(*) FROM complete_cell_data")
        total_count = cursor.fetchone()[0]
        print(f"📊 總儲存格數: {total_count}")
        
        if total_count == 0:
            print("❌ 沒有格式資料")
            conn.close()
            return False
        
        # 檢查有格式資訊的儲存格
        cursor.execute("""
            SELECT COUNT(*) FROM complete_cell_data 
            WHERE font_info != '{}' OR fill_info != '{}' 
               OR border_info != '{}' OR alignment_info != '{}'
        """)
        formatted_count = cursor.fetchone()[0]
        
        print(f"📊 有格式資訊的儲存格: {formatted_count}")
        print(f"📊 格式覆蓋率: {formatted_count/total_count*100:.1f}%")
        
        # 檢查各種格式類型
        format_types = {
            'font_info': '字體',
            'fill_info': '填充',
            'border_info': '邊框',
            'alignment_info': '對齊'
        }
        
        for field, name in format_types.items():
            cursor.execute(f"SELECT COUNT(*) FROM complete_cell_data WHERE {field} != '{{}}'")
            count = cursor.fetchone()[0]
            print(f"  {name}: {count} 個儲存格 ({count/total_count*100:.1f}%)")
        
        # 檢查檔案分布
        cursor.execute("SELECT file_name, COUNT(*) FROM complete_cell_data GROUP BY file_name")
        file_stats = cursor.fetchall()
        
        print(f"📋 檔案分布:")
        for file_name, count in file_stats:
            print(f"  {file_name}: {count} 個儲存格")
        
        conn.close()
        
        return formatted_count > 0
    
    def find_excel_files(self) -> List[str]:
        """尋找可用的Excel檔案"""
        
        excel_files = []
        
        # 檢查 file_convert 目錄及其子目錄
        if self.source_dir.exists():
            for file_path in self.source_dir.rglob("*.xlsx"):
                excel_files.append(str(file_path))
        
        # 檢查當前目錄
        for file_path in Path(".").glob("*.xlsx"):
            excel_files.append(str(file_path))
        
        # 檢查 excel_report_converter 目錄
        excel_dir = Path("excel_report_converter")
        if excel_dir.exists():
            for file_path in excel_dir.glob("*.xlsx"):
                excel_files.append(str(file_path))
        
        return excel_files
    
    def run_complete_validation(self):
        """執行完整的格式資料驗證流程"""
        
        print("🎨 完整格式資料驗證器")
        print("=" * 50)
        
        # 1. 建立表格
        self.setup_complete_cell_data_table()
        
        # 2. 尋找Excel檔案
        excel_files = self.find_excel_files()
        
        if not excel_files:
            print("❌ 找不到Excel檔案")
            return False
        
        print(f"📁 找到 {len(excel_files)} 個Excel檔案:")
        for file_path in excel_files:
            print(f"  - {file_path}")
        
        # 3. 匯入格式資料
        success_count = 0
        for file_path in excel_files:
            if self.import_excel_format_data(file_path):
                success_count += 1
        
        print(f"✅ 成功匯入 {success_count}/{len(excel_files)} 個檔案")
        
        # 4. 驗證完整性
        is_valid = self.validate_format_data_completeness()
        
        if is_valid:
            print("✅ 格式資料驗證通過")
        else:
            print("❌ 格式資料驗證失敗")
        
        return is_valid

def main():
    """主程式"""
    
    validator = CompleteFormatDataValidator()
    validator.run_complete_validation()

if __name__ == '__main__':
    main()