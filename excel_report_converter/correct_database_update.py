#!/usr/bin/env python3
"""
正確的資料庫更新工具
重新匯入Excel資料，確保儲存格位置正確對應
"""

import sqlite3
import json
import openpyxl
import os
from pathlib import Path
from typing import Dict, Any, List

class CorrectDatabaseUpdate:
    """正確的資料庫更新器"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_path = db_path
    
    def update_database_with_correct_data(self):
        """使用正確的資料更新資料庫"""
        
        print("🔧 更新資料庫為正確資料")
        print("=" * 50)
        
        # 清空舊資料
        self._clear_old_data()
        
        # 重新匯入正確資料
        excel_files = [
            "excel_report_converter/file_convert/監造報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_月報表.xlsx",
            "excel_report_converter/file_convert/監造報表/2023-11-06~2023-11-12(i)_海軍馬祖基地指揮部住辦大樓新建工程_週報表.xlsx"
        ]
        
        for excel_file in excel_files:
            if os.path.exists(excel_file):
                self._import_correct_excel_data(excel_file)
            else:
                print(f"⚠️ 檔案不存在: {excel_file}")
        
        # 驗證更新結果
        self._verify_updated_data()
    
    def _clear_old_data(self):
        """清空舊的錯誤資料"""
        
        print("🗑️ 清空舊資料...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM complete_cell_data")
        conn.commit()
        conn.close()
        
        print("✅ 舊資料已清空")
    
    def _import_correct_excel_data(self, excel_file: str):
        """匯入正確的Excel資料"""
        
        print(f"📥 匯入正確資料: {os.path.basename(excel_file)}")
        
        try:
            workbook = openpyxl.load_workbook(excel_file, data_only=False)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            file_name = os.path.basename(excel_file)
            
            for sheet in workbook.worksheets:
                sheet_name = sheet.title
                print(f"  📋 處理工作表: {sheet_name}")
                
                cells_data = []
                
                # 正確擷取每個儲存格的資料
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
                    INSERT OR REPLACE INTO complete_cell_data 
                    (file_name, sheet_name, cell_address, cell_value, 
                     font_info, fill_info, border_info, alignment_info, is_merged)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, cells_data)
                
                print(f"    ✅ {len(cells_data)} 個儲存格")
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"❌ 匯入失敗: {e}")
    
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
    
    def _verify_updated_data(self):
        """驗證更新後的資料"""
        
        print("\n🔍 驗證更新後的資料")
        print("-" * 30)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 檢查關鍵儲存格
        key_checks = [
            ("C1", "工 程 監 造 月 報 表"),  # 正確的標題位置
            ("H8", "113年07月24日"),         # 正確的完工日期位置
            ("A1", "海軍基隆後勤支援指揮部"), # 機關名稱
        ]
        
        for cell_addr, expected_content in key_checks:
            cursor.execute("""
                SELECT file_name, sheet_name, cell_value 
                FROM complete_cell_data 
                WHERE cell_address = ? AND cell_value LIKE ?
            """, (cell_addr, f"%{expected_content}%"))
            
            results = cursor.fetchall()
            
            if results:
                print(f"✅ {cell_addr}: 找到 {len(results)} 個匹配")
                for file_name, sheet_name, cell_value in results:
                    print(f"    {file_name} - {sheet_name}: '{cell_value}'")
            else:
                print(f"❌ {cell_addr}: 未找到預期內容 '{expected_content}'")
        
        # 檢查總資料量
        cursor.execute("SELECT COUNT(*) FROM complete_cell_data")
        total_count = cursor.fetchone()[0]
        print(f"\n📊 總儲存格數: {total_count}")
        
        conn.close()

def main():
    """主程式"""
    
    updater = CorrectDatabaseUpdate()
    updater.update_database_with_correct_data()

if __name__ == '__main__':
    main()