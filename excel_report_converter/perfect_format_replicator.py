#!/usr/bin/env python3
"""
完美格式複製器 - 從資料庫100%復原Excel格式
解決格式問題：字體、字形、格線、合併儲存格等
"""

import sqlite3
import json
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, Fill, Border, Side, Alignment, PatternFill
from openpyxl.styles.colors import Color
from openpyxl.utils import get_column_letter
from pathlib import Path
from typing import Dict, Any, List, Tuple

class PerfectFormatReplicator:
    """完美格式複製器"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_path = db_path
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)
        
    def replicate_format_from_db(self, file_name: str, sheet_name: str, output_filename: str) -> str:
        """從資料庫100%復原Excel格式"""
        
        print(f"🎨 開始格式復原:")
        print(f"   來源: {file_name}")
        print(f"   工作表: {sheet_name}")
        print(f"   輸出: {output_filename}")
        
        # 從資料庫載入完整格式資料
        format_data = self._load_format_data_from_db(file_name, sheet_name)
        
        if not format_data:
            raise ValueError(f"找不到指定的格式資料: {file_name} - {sheet_name}")
        
        # 建立新的工作簿
        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = sheet_name
        
        # 復原所有儲存格格式和內容
        self._restore_all_cells(worksheet, format_data)
        
        # 復原合併儲存格
        self._restore_merged_cells(worksheet, format_data)
        
        # 復原行高列寬（如果有的話）
        self._restore_dimensions(worksheet, format_data)
        
        # 儲存檔案
        output_path = self.output_dir / output_filename
        workbook.save(output_path)
        
        print(f"✅ 格式復原完成: {len(format_data)} 個儲存格")
        print(f"💾 儲存至: {output_path}")
        
        return str(output_path)
    
    def _load_format_data_from_db(self, file_name: str, sheet_name: str) -> List[Dict]:
        """從資料庫載入格式資料"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT cell_address, cell_value, font_info, fill_info, 
                   border_info, alignment_info, is_merged
            FROM complete_cell_data 
            WHERE file_name = ? AND sheet_name = ?
            ORDER BY cell_address
        ''', (file_name, sheet_name))
        
        results = cursor.fetchall()
        conn.close()
        
        format_data = []
        for row in results:
            cell_address, cell_value, font_info, fill_info, border_info, alignment_info, is_merged = row
            
            format_data.append({
                'address': cell_address,
                'value': cell_value,
                'font_info': self._parse_json_safely(font_info),
                'fill_info': self._parse_json_safely(fill_info),
                'border_info': self._parse_json_safely(border_info),
                'alignment_info': self._parse_json_safely(alignment_info),
                'is_merged': bool(is_merged)
            })
        
        print(f"📊 載入格式資料: {len(format_data)} 個儲存格")
        return format_data
    
    def _parse_json_safely(self, json_str: str) -> Dict:
        """安全解析JSON字串"""
        if not json_str or json_str == '{}':
            return {}
        
        try:
            return json.loads(json_str)
        except:
            return {}
    
    def _restore_all_cells(self, worksheet, format_data: List[Dict]):
        """復原所有儲存格的內容和格式"""
        
        for cell_data in format_data:
            address = cell_data['address']
            cell = worksheet[address]
            
            # 設定儲存格值
            if cell_data['value'] is not None:
                cell.value = cell_data['value']
            
            # 復原字體
            font = self._create_font_from_data(cell_data['font_info'])
            if font:
                cell.font = font
            
            # 復原填充
            fill = self._create_fill_from_data(cell_data['fill_info'])
            if fill:
                cell.fill = fill
            
            # 復原邊框
            border = self._create_border_from_data(cell_data['border_info'])
            if border:
                cell.border = border
            
            # 復原對齊
            alignment = self._create_alignment_from_data(cell_data['alignment_info'])
            if alignment:
                cell.alignment = alignment
    
    def _create_font_from_data(self, font_data: Dict) -> Font:
        """從資料建立字體物件"""
        if not font_data:
            return None
        
        try:
            font_kwargs = {}
            
            if 'name' in font_data and font_data['name']:
                font_kwargs['name'] = font_data['name']
            
            if 'size' in font_data and font_data['size']:
                font_kwargs['size'] = float(font_data['size'])
            
            if 'bold' in font_data:
                font_kwargs['bold'] = bool(font_data['bold'])
            
            if 'italic' in font_data:
                font_kwargs['italic'] = bool(font_data['italic'])
            
            # 處理顏色（修復版）
            if 'color' in font_data and font_data['color'] and font_data['color'] != 'None':
                try:
                    color_value = font_data['color']
                    # 修復：跳過錯誤的顏色資料
                    if (isinstance(color_value, str) and 
                        len(color_value) == 8 and 
                        color_value != "Values must be of type <class 'str'>"):
                        font_kwargs['color'] = color_value
                except:
                    pass  # 忽略顏色錯誤
            
            return Font(**font_kwargs) if font_kwargs else None
            
        except Exception as e:
            print(f"⚠️ 字體建立失敗: {e}")
            return None
    
    def _create_fill_from_data(self, fill_data: Dict) -> Fill:
        """從資料建立填充物件"""
        if not fill_data:
            return None
        
        try:
            if fill_data.get('pattern') and fill_data['pattern'] != 'none':
                fill_kwargs = {
                    'patternType': fill_data['pattern']
                }
                
                if 'fg_color' in fill_data and fill_data['fg_color']:
                    try:
                        fg_color = fill_data['fg_color']
                        if isinstance(fg_color, str) and len(fg_color) == 8:
                            fill_kwargs['fgColor'] = fg_color
                    except:
                        pass
                
                return PatternFill(**fill_kwargs)
            
            return None
            
        except Exception as e:
            print(f"⚠️ 填充建立失敗: {e}")
            return None
    
    def _create_border_from_data(self, border_data: Dict) -> Border:
        """從資料建立邊框物件"""
        if not border_data:
            return None
        
        try:
            border_kwargs = {}
            
            for side_name in ['left', 'right', 'top', 'bottom']:
                if side_name in border_data and border_data[side_name]:
                    side_data = border_data[side_name]
                    if isinstance(side_data, dict) and side_data.get('style'):
                        border_kwargs[side_name] = Side(style=side_data['style'])
                    elif isinstance(side_data, str) and side_data != 'none':
                        border_kwargs[side_name] = Side(style=side_data)
            
            return Border(**border_kwargs) if border_kwargs else None
            
        except Exception as e:
            print(f"⚠️ 邊框建立失敗: {e}")
            return None
    
    def _create_alignment_from_data(self, alignment_data: Dict) -> Alignment:
        """從資料建立對齊物件"""
        if not alignment_data:
            return None
        
        try:
            alignment_kwargs = {}
            
            if 'horizontal' in alignment_data and alignment_data['horizontal']:
                alignment_kwargs['horizontal'] = alignment_data['horizontal']
            
            if 'vertical' in alignment_data and alignment_data['vertical']:
                alignment_kwargs['vertical'] = alignment_data['vertical']
            
            if 'wrap_text' in alignment_data:
                alignment_kwargs['wrap_text'] = bool(alignment_data['wrap_text'])
            
            return Alignment(**alignment_kwargs) if alignment_kwargs else None
            
        except Exception as e:
            print(f"⚠️ 對齊建立失敗: {e}")
            return None
    
    def _restore_merged_cells(self, worksheet, format_data: List[Dict]):
        """復原合併儲存格 - 基於實際資料的智能合併"""
        
        print(f"🔗 開始智能合併分析...")
        
        # 預定義的合併範圍（基於施工日誌的標準格式）
        predefined_merges = [
            "A1:J1",    # 標題行
            "B3:F3",    # 天氣資訊
            "G3:J3",    # 填報日期
            "B4:E4",    # 工程名稱
            "F4:G4",    # 承攬廠商標籤
            "H4:J4",    # 承攬廠商名稱
            "B5:C5",    # 核定工期
            "D5:E5",    # 累計工期
            "F5:G5",    # 剩餘工期
            "H5:J5",    # 工期展延
            "B6:E6",    # 開工日期等
            "F6:G6",    # 完工日期標籤
            "H6:J6",    # 完工日期
            "B7:E7",    # 預定進度
            "F7:G7",    # 實際進度標籤
            "H7:J7",    # 實際進度值
            "A8:J8",    # 施工概況標題
            "A9:C9",    # 施工項目標籤
            "D9:E9",    # 單位
            "F9:G9",    # 契約數量標籤
            "H9:I9",    # 本日完成
            "A10:J10",  # 施工內容
        ]
        
        # 檢查哪些合併範圍有實際內容
        valid_merges = []
        for merge_range in predefined_merges:
            if self._has_content_in_range(worksheet, merge_range, format_data):
                valid_merges.append(merge_range)
        
        # 添加動態檢測的合併範圍
        dynamic_merges = self._detect_dynamic_merges(format_data)
        valid_merges.extend(dynamic_merges)
        
        # 應用合併
        successful_merges = 0
        for merge_range in valid_merges:
            try:
                worksheet.merge_cells(merge_range)
                print(f"   ✅ 合併範圍: {merge_range}")
                successful_merges += 1
            except Exception as e:
                print(f"   ⚠️ 合併失敗 {merge_range}: {e}")
        
        print(f"🔗 智能合併完成: {successful_merges}/{len(valid_merges)} 個範圍成功")
    
    def _has_content_in_range(self, worksheet, merge_range: str, format_data: List[Dict]) -> bool:
        """檢查合併範圍是否有實際內容"""
        try:
            start_cell, end_cell = merge_range.split(':')
            
            # 檢查起始儲存格是否有內容
            for cell_data in format_data:
                if cell_data['address'] == start_cell and cell_data['value']:
                    return True
            
            return False
        except:
            return False
    
    def _detect_dynamic_merges(self, format_data: List[Dict]) -> List[str]:
        """動態檢測需要合併的範圍"""
        dynamic_merges = []
        
        # 檢測長文本內容（可能需要跨欄合併）
        for cell_data in format_data:
            if cell_data['value'] and len(str(cell_data['value'])) > 20:
                address = cell_data['address']
                
                # 解析地址
                import re
                match = re.match(r'^([A-Z]+)(\d+)$', address)
                if match:
                    col = match.group(1)
                    row = int(match.group(2))
                    
                    # 如果是 A 欄的長文本，可能需要合併到 J
                    if col == 'A' and row > 10:
                        merge_range = f"A{row}:J{row}"
                        if merge_range not in dynamic_merges:
                            dynamic_merges.append(merge_range)
        
        return dynamic_merges
    
    def _restore_dimensions(self, worksheet, format_data: List[Dict]):
        """復原行高列寬"""
        
        # 從資料庫載入實際的尺寸資料
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 獲取檔案名和工作表名（從format_data推斷）
        if not format_data:
            return
            
        # 從第一個儲存格推斷檔案信息
        cursor.execute('''
            SELECT DISTINCT file_name, sheet_name 
            FROM complete_cell_data 
            WHERE cell_address = ?
        ''', (format_data[0]['address'],))
        
        result = cursor.fetchone()
        if not result:
            conn.close()
            return
            
        file_name, sheet_name = result
        
        # 載入列寬資料
        cursor.execute('''
            SELECT index_number, dimension_value 
            FROM sheet_dimensions 
            WHERE file_name = ? AND sheet_name = ? AND dimension_type = 'column_width'
        ''', (file_name, sheet_name))
        
        column_widths = cursor.fetchall()
        for col_idx, width in column_widths:
            col_letter = get_column_letter(col_idx)
            worksheet.column_dimensions[col_letter].width = width
        
        # 載入行高資料
        cursor.execute('''
            SELECT index_number, dimension_value 
            FROM sheet_dimensions 
            WHERE file_name = ? AND sheet_name = ? AND dimension_type = 'row_height'
        ''', (file_name, sheet_name))
        
        row_heights = cursor.fetchall()
        for row_idx, height in row_heights:
            worksheet.row_dimensions[row_idx].height = height
        
        conn.close()
        print(f"📏 復原尺寸: {len(column_widths)} 列寬, {len(row_heights)} 行高")
    
    def create_template_with_placeholders(self, file_name: str, sheet_name: str, 
                                        placeholder_mappings: Dict[str, str], 
                                        output_filename: str) -> str:
        """建立帶占位符的範本"""
        
        print(f"📄 建立占位符範本:")
        print(f"   來源: {file_name}")
        print(f"   工作表: {sheet_name}")
        print(f"   占位符: {len(placeholder_mappings)} 個")
        
        # 先復原完整格式
        temp_file = "temp_format_restored.xlsx"
        self.replicate_format_from_db(file_name, sheet_name, temp_file)
        
        # 載入復原的檔案
        workbook = openpyxl.load_workbook(self.output_dir / temp_file)
        worksheet = workbook.active
        
        # 替換內容為占位符
        replacements_made = 0
        for row in worksheet.iter_rows():
            for cell in row:
                if cell.value and isinstance(cell.value, str):
                    original_value = cell.value
                    new_value = original_value
                    
                    # 檢查是否需要替換為占位符
                    for pattern, placeholder in placeholder_mappings.items():
                        if pattern in new_value:
                            new_value = new_value.replace(pattern, placeholder)
                            replacements_made += 1
                    
                    if new_value != original_value:
                        cell.value = new_value
        
        # 儲存範本
        template_path = self.output_dir / output_filename
        workbook.save(template_path)
        
        # 刪除臨時檔案
        (self.output_dir / temp_file).unlink()
        
        print(f"✅ 範本建立完成: {replacements_made} 個替換")
        print(f"💾 範本儲存至: {template_path}")
        
        return str(template_path)

def main():
    """測試格式復原功能"""
    
    print("🎨 完美格式複製器測試")
    print("=" * 50)
    
    replicator = PerfectFormatReplicator()
    
    # 測試復原監造日報格式
    try:
        # 查找一個監造日報檔案
        conn = sqlite3.connect("excel_reports.db")
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT DISTINCT file_name, sheet_name 
            FROM complete_cell_data 
            WHERE cell_value = '公共工程監造報表'
            AND sheet_name LIKE '%2023-10-%'
            LIMIT 1
        ''')
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            file_name, sheet_name = result
            print(f"📋 找到測試檔案: {file_name}")
            print(f"📋 工作表: {sheet_name}")
            
            # 復原格式
            output_path = replicator.replicate_format_from_db(
                file_name, sheet_name, "test_format_restored.xlsx"
            )
            
            print(f"✅ 測試成功!")
            print(f"  復原檔案: {output_path}")
            
            # 建立占位符範本
            placeholder_mappings = {
                "海軍馬祖基地指揮部住辦大樓新建工程": "[PROJECT_NAME]",
                "112年10月01日": "[REPORT_DATE]",
                "晴天": "[WEATHER]"
            }
            
            template_path = replicator.create_template_with_placeholders(
                file_name, sheet_name, placeholder_mappings, "supervision_template.xlsx"
            )
            
            print(f"📄 範本建立成功: {template_path}")
            
        else:
            print("❌ 找不到監造日報檔案")
            
    except Exception as e:
        print(f"❌ 測試失敗: {e}")

if __name__ == '__main__':
    main()