#!/usr/bin/env python3
"""
重新生成正確的範本檔案
使用正確的資料庫資料和範本結構
"""

import sqlite3
import json
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, Fill, Border, Side, Alignment, PatternFill
from datetime import datetime, date
from pathlib import Path

class RegenerateCorrectTemplate:
    """重新生成正確的範本"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_path = db_path
        self.output_dir = Path("excel_report_converter/output")
    
    def regenerate_supervision_template(self):
        """重新生成監造範本"""
        
        print("🔄 重新生成正確的監造範本")
        print("=" * 50)
        
        # 使用月報表作為基礎範本（因為它有完整的結構）
        template_file = "2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_月報表.xlsx"
        template_sheet = "月報表"
        
        # 從資料庫載入範本資料
        template_data = self._load_template_from_db(template_file, template_sheet)
        
        if not template_data:
            print("❌ 無法載入範本資料")
            return
        
        print(f"📋 使用範本: {template_file} - {template_sheet}")
        print(f"📊 載入 {len(template_data)} 個儲存格")
        
        # 建立新的工作簿
        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = "監造月報表"
        
        # 復原所有儲存格的格式和內容
        self._restore_template_structure(worksheet, template_data)
        
        # 修正特定問題
        self._apply_specific_fixes(worksheet)
        
        # 儲存檔案
        output_file = self.output_dir / "corrected_supervision_template.xlsx"
        workbook.save(output_file)
        
        print(f"✅ 重新生成完成: {output_file}")
        
        # 驗證結果
        self._verify_regenerated_template(str(output_file))
    
    def _load_template_from_db(self, file_name: str, sheet_name: str):
        """從資料庫載入範本資料"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT cell_address, cell_value, font_info, fill_info, 
                   border_info, alignment_info, is_merged
            FROM complete_cell_data 
            WHERE file_name = ? AND sheet_name = ?
            ORDER BY cell_address
        """, (file_name, sheet_name))
        
        results = cursor.fetchall()
        conn.close()
        
        template_data = []
        for row in results:
            cell_address, cell_value, font_info, fill_info, border_info, alignment_info, is_merged = row
            
            template_data.append({
                'address': cell_address,
                'value': cell_value,
                'font_info': self._parse_json_safely(font_info),
                'fill_info': self._parse_json_safely(fill_info),
                'border_info': self._parse_json_safely(border_info),
                'alignment_info': self._parse_json_safely(alignment_info),
                'is_merged': bool(is_merged)
            })
        
        return template_data
    
    def _parse_json_safely(self, json_str: str):
        """安全解析JSON字串"""
        if not json_str or json_str == '{}':
            return {}
        
        try:
            return json.loads(json_str)
        except:
            return {}
    
    def _restore_template_structure(self, worksheet, template_data):
        """復原範本結構"""
        
        print("🎨 復原範本結構...")
        
        for cell_data in template_data:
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
        
        print(f"✅ 復原了 {len(template_data)} 個儲存格")
    
    def _apply_specific_fixes(self, worksheet):
        """應用特定的修正"""
        
        print("🔧 應用特定修正...")
        
        # 修正1: A1設定為"公共工程監造報表"（如果用戶要求）
        # 但保持原始結構，A1是機關名稱，C1是標題
        
        # 修正2: H8是完工日期，根據契約變更設定
        current_date = "2024-02-26"
        completion_date = self._get_contract_completion_date(current_date)
        if completion_date:
            worksheet['H8'] = completion_date
            print(f"   ✅ H8設定為: {completion_date}")
        
        # 修正3: 根據用戶要求，如果要A1是標題
        if True:  # 用戶要求A1是標題
            worksheet['A1'] = "公共工程監造報表"
            print("   ✅ A1設定為: 公共工程監造報表")
        
        # 修正4: B6變更次數
        change_count = self._get_contract_change_count(current_date)
        if change_count == 0:
            worksheet['B6'] = ""  # 空白，不寫0次
        else:
            worksheet['B6'] = f"{change_count}次變更"
        print(f"   ✅ B6變更次數: {change_count if change_count > 0 else '空白'}")
    
    def _create_font_from_data(self, font_data):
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
            
            if 'color' in font_data and font_data['color'] and font_data['color'] != 'None':
                try:
                    color_value = font_data['color']
                    if isinstance(color_value, str) and len(color_value) == 8:
                        font_kwargs['color'] = color_value
                except:
                    pass
            
            return Font(**font_kwargs) if font_kwargs else None
            
        except Exception as e:
            return None
    
    def _create_fill_from_data(self, fill_data):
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
            return None
    
    def _create_border_from_data(self, border_data):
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
            return None
    
    def _create_alignment_from_data(self, alignment_data):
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
            return None
    
    def _get_contract_completion_date(self, report_date: str) -> str:
        """獲取契約完工日期"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            report_dt = datetime.strptime(report_date, "%Y-%m-%d").date()
        except:
            return None
        
        cursor.execute("""
            SELECT end_date FROM contract_versions 
            WHERE start_date <= ? AND (end_date >= ? OR end_date IS NULL)
            ORDER BY start_date DESC LIMIT 1
        """, (report_dt, report_dt))
        
        result = cursor.fetchone()
        conn.close()
        
        if result and result[0]:
            end_date = datetime.strptime(result[0], "%Y-%m-%d").date()
            minguo_year = end_date.year - 1911
            return f"{minguo_year}年{end_date.month:02d}月{end_date.day:02d}日"
        
        return None
    
    def _get_contract_change_count(self, report_date: str) -> int:
        """計算契約變更次數"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            report_dt = datetime.strptime(report_date, "%Y-%m-%d").date()
        except:
            return 0
        
        cursor.execute("""
            SELECT COUNT(*) FROM contract_versions 
            WHERE start_date <= ? AND start_date > '1900-01-01'
        """, (report_dt,))
        
        result = cursor.fetchone()
        conn.close()
        
        return max(0, (result[0] if result else 0) - 1)
    
    def _verify_regenerated_template(self, output_file: str):
        """驗證重新生成的範本"""
        
        print("\n🔍 驗證重新生成的範本")
        print("-" * 30)
        
        # 使用比對工具測試
        from database_template_comparison import DatabaseTemplateComparison
        
        comparator = DatabaseTemplateComparison()
        result = comparator.compare_file_with_database(output_file)
        
        if result.get('success'):
            accuracy = result['comparison']['content_accuracy']
            print(f"📊 內容準確率: {accuracy:.1f}%")
            
            if accuracy >= 90:
                print("✅ 重新生成成功！")
            else:
                print("⚠️ 準確率仍需改進")
        else:
            print("❌ 驗證失敗")

def main():
    """主程式"""
    
    regenerator = RegenerateCorrectTemplate()
    regenerator.regenerate_supervision_template()

if __name__ == '__main__':
    main()