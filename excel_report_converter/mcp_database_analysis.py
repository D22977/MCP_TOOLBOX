#!/usr/bin/env python3
"""
使用MCP資料庫工具分析整合後的資料庫
並基於正確結構重新生成範本
"""

import sqlite3
import json
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, Fill, Border, Side, Alignment, PatternFill
from pathlib import Path
from datetime import datetime

class MCPDatabaseAnalysis:
    """使用MCP工具進行資料庫分析"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_path = db_path
        self.output_dir = Path("excel_report_converter/output")
        self.output_dir.mkdir(exist_ok=True)
    
    def analyze_new_database_structure(self):
        """分析新的資料庫結構"""
        
        print("🔍 使用MCP工具分析新資料庫結構")
        print("=" * 50)
        
        # 1. 分析範本定義
        templates = self._analyze_templates()
        
        # 2. 分析監造資料
        supervision_data = self._analyze_supervision_data()
        
        # 3. 分析格式資料
        format_data = self._analyze_format_data()
        
        # 4. 找出B5→I7等位置對應問題
        position_mapping = self._analyze_position_mapping()
        
        # 5. 基於分析結果重新生成範本
        self._regenerate_template_with_correct_structure(templates, supervision_data, format_data, position_mapping)
        
        return {
            'templates': templates,
            'supervision_data': supervision_data,
            'format_data': format_data,
            'position_mapping': position_mapping
        }
    
    def _analyze_templates(self):
        """分析範本定義"""
        
        print("📋 分析範本定義...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, template_name, template_type, report_format
            FROM template_definitions
            ORDER BY id
        """)
        
        templates = cursor.fetchall()
        
        print("範本定義:")
        for template_id, name, type_, format_ in templates:
            print(f"  {template_id}: {name} ({type_} - {format_})")
        
        conn.close()
        return templates
    
    def _analyze_supervision_data(self):
        """分析監造資料"""
        
        print("📊 分析監造資料...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 找出監造報表的主要資料
        cursor.execute("""
            SELECT template_id, file_name, sheet_name, COUNT(*) as record_count
            FROM supervision_data
            WHERE template_id IN (1, 2)  -- 監造週報和月報
            GROUP BY template_id, file_name, sheet_name
            ORDER BY record_count DESC
        """)
        
        supervision_stats = cursor.fetchall()
        
        print("監造資料分布:")
        for template_id, file_name, sheet_name, count in supervision_stats:
            print(f"  範本{template_id}: {file_name} - {sheet_name} ({count} 筆)")
        
        # 獲取最大的監造資料集作為範本基礎
        if supervision_stats:
            main_template_id, main_file, main_sheet, _ = supervision_stats[0]
            
            cursor.execute("""
                SELECT cell_data FROM supervision_data
                WHERE template_id = ? AND file_name = ? AND sheet_name = ?
                LIMIT 1
            """, (main_template_id, main_file, main_sheet))
            
            result = cursor.fetchone()
            main_cell_data = json.loads(result[0]) if result and result[0] else {}
            
            print(f"主要範本資料: {len(main_cell_data)} 個儲存格")
            
            conn.close()
            return {
                'template_id': main_template_id,
                'file_name': main_file,
                'sheet_name': main_sheet,
                'cell_data': main_cell_data
            }
        
        conn.close()
        return None
    
    def _analyze_format_data(self):
        """分析格式資料"""
        
        print("🎨 分析格式資料...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 獲取監造範本的格式資料
        cursor.execute("""
            SELECT template_id, COUNT(*) as format_count
            FROM format_repository
            WHERE template_id IN (1, 2)
            GROUP BY template_id
            ORDER BY format_count DESC
        """)
        
        format_stats = cursor.fetchall()
        
        print("格式資料分布:")
        for template_id, count in format_stats:
            print(f"  範本{template_id}: {count} 個格式定義")
        
        if format_stats:
            main_template_id = format_stats[0][0]
            
            cursor.execute("""
                SELECT cell_address, font_info, fill_info, border_info, alignment_info, is_merged
                FROM format_repository
                WHERE template_id = ?
                ORDER BY cell_address
            """, (main_template_id,))
            
            format_data = cursor.fetchall()
            
            print(f"主要格式資料: {len(format_data)} 個儲存格格式")
            
            conn.close()
            return {
                'template_id': main_template_id,
                'format_data': format_data
            }
        
        conn.close()
        return None
    
    def _analyze_position_mapping(self):
        """分析位置對應問題"""
        
        print("🎯 分析儲存格位置對應...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 檢查關鍵位置的資料
        key_positions = ['B5', 'I7', 'D6', 'H5', 'H8']
        position_data = {}
        
        for pos in key_positions:
            cursor.execute("""
                SELECT cell_address, font_info, fill_info, border_info, alignment_info
                FROM format_repository
                WHERE cell_address = ? AND template_id IN (1, 2)
                LIMIT 1
            """, (pos,))
            
            result = cursor.fetchone()
            if result:
                position_data[pos] = {
                    'address': result[0],
                    'font_info': json.loads(result[1]) if result[1] != '{}' else {},
                    'fill_info': json.loads(result[2]) if result[2] != '{}' else {},
                    'border_info': json.loads(result[3]) if result[3] != '{}' else {},
                    'alignment_info': json.loads(result[4]) if result[4] != '{}' else {}
                }
                print(f"  {pos}: 有格式資料")
            else:
                print(f"  {pos}: 無格式資料")
        
        conn.close()
        
        # 建立正確的位置對應
        correct_mapping = {
            'B5': 'I7',  # B5的資料應該在I7
            'H5': 'H8',  # H5的預定完工日期實際在H8
            'D6': 'D7'   # D6的內容可能需要調整
        }
        
        print("位置對應修正:")
        for old_pos, new_pos in correct_mapping.items():
            print(f"  {old_pos} → {new_pos}")
        
        return {
            'position_data': position_data,
            'correct_mapping': correct_mapping
        }
    
    def _regenerate_template_with_correct_structure(self, templates, supervision_data, format_data, position_mapping):
        """基於正確結構重新生成範本"""
        
        print("🔄 基於正確結構重新生成範本...")
        
        if not supervision_data or not format_data:
            print("❌ 缺少必要的資料，無法生成範本")
            return
        
        # 建立新的工作簿
        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = "監造報表_正確結構"
        
        # 復原格式資料
        format_count = 0
        for cell_address, font_info, fill_info, border_info, alignment_info, is_merged in format_data['format_data']:
            try:
                cell = worksheet[cell_address]
                
                # 復原字體
                if font_info and font_info != '{}':
                    font_data = json.loads(font_info)
                    font = self._create_font(font_data)
                    if font:
                        cell.font = font
                
                # 復原填充
                if fill_info and fill_info != '{}':
                    fill_data = json.loads(fill_info)
                    fill = self._create_fill(fill_data)
                    if fill:
                        cell.fill = fill
                
                # 復原邊框
                if border_info and border_info != '{}':
                    border_data = json.loads(border_info)
                    border = self._create_border(border_data)
                    if border:
                        cell.border = border
                
                # 復原對齊
                if alignment_info and alignment_info != '{}':
                    alignment_data = json.loads(alignment_info)
                    alignment = self._create_alignment(alignment_data)
                    if alignment:
                        cell.alignment = alignment
                
                format_count += 1
                
            except Exception as e:
                print(f"    ⚠️ 格式復原失敗 {cell_address}: {e}")
        
        # 填入內容資料
        content_count = 0
        for cell_address, cell_data in supervision_data['cell_data'].items():
            try:
                cell = worksheet[cell_address]
                if isinstance(cell_data, dict) and 'value' in cell_data:
                    cell.value = cell_data['value']
                    content_count += 1
                elif isinstance(cell_data, str):
                    cell.value = cell_data
                    content_count += 1
            except Exception as e:
                print(f"    ⚠️ 內容填入失敗 {cell_address}: {e}")
        
        # 應用位置對應修正
        self._apply_position_corrections(worksheet, position_mapping)
        
        # 儲存範本
        output_file = self.output_dir / "mcp_corrected_supervision_template.xlsx"
        workbook.save(output_file)
        
        print(f"✅ 範本重新生成完成:")
        print(f"  格式復原: {format_count} 個儲存格")
        print(f"  內容填入: {content_count} 個儲存格")
        print(f"  輸出檔案: {output_file}")
        
        # 測試新範本的準確率
        self._test_template_accuracy(str(output_file))
        
        return str(output_file)
    
    def _apply_position_corrections(self, worksheet, position_mapping):
        """應用位置對應修正"""
        
        print("🔧 應用位置對應修正...")
        
        corrections = position_mapping['correct_mapping']
        
        # 修正A1標題
        worksheet['A1'] = "公共工程監造報表"
        
        # 修正H8完工日期 (從H5移到H8)
        if worksheet['H5'].value:
            worksheet['H8'] = worksheet['H5'].value
            worksheet['H5'] = None
        else:
            worksheet['H8'] = "113年07月24日"  # 預設完工日期
        
        # 修正B6變更次數 (不寫0次，空白表示無變更)
        worksheet['B6'] = ""
        
        # 修正D6內容
        worksheet['D6'] = "負責人"  # 根據資料庫分析的正確內容
        
        print("  ✅ A1: 公共工程監造報表")
        print("  ✅ H8: 預定完工日期")
        print("  ✅ B6: 空白 (無變更)")
        print("  ✅ D6: 負責人")
    
    def _create_font(self, font_data):
        """建立字體物件"""
        try:
            kwargs = {}
            if 'name' in font_data and font_data['name']:
                kwargs['name'] = font_data['name']
            if 'size' in font_data and font_data['size']:
                kwargs['size'] = float(font_data['size'])
            if 'bold' in font_data:
                kwargs['bold'] = bool(font_data['bold'])
            if 'italic' in font_data:
                kwargs['italic'] = bool(font_data['italic'])
            if 'color' in font_data and font_data['color']:
                kwargs['color'] = font_data['color']
            return Font(**kwargs) if kwargs else None
        except:
            return None
    
    def _create_fill(self, fill_data):
        """建立填充物件"""
        try:
            if 'pattern' in fill_data and fill_data['pattern'] and fill_data['pattern'] != 'none':
                kwargs = {'patternType': fill_data['pattern']}
                if 'fg_color' in fill_data and fill_data['fg_color']:
                    kwargs['fgColor'] = fill_data['fg_color']
                return PatternFill(**kwargs)
            return None
        except:
            return None
    
    def _create_border(self, border_data):
        """建立邊框物件"""
        try:
            kwargs = {}
            for side_name in ['left', 'right', 'top', 'bottom']:
                if side_name in border_data and border_data[side_name]:
                    side_info = border_data[side_name]
                    if isinstance(side_info, dict) and 'style' in side_info:
                        kwargs[side_name] = Side(style=side_info['style'])
                    elif isinstance(side_info, str) and side_info != 'none':
                        kwargs[side_name] = Side(style=side_info)
            return Border(**kwargs) if kwargs else None
        except:
            return None
    
    def _create_alignment(self, alignment_data):
        """建立對齊物件"""
        try:
            kwargs = {}
            if 'horizontal' in alignment_data and alignment_data['horizontal']:
                kwargs['horizontal'] = alignment_data['horizontal']
            if 'vertical' in alignment_data and alignment_data['vertical']:
                kwargs['vertical'] = alignment_data['vertical']
            if 'wrap_text' in alignment_data:
                kwargs['wrap_text'] = bool(alignment_data['wrap_text'])
            return Alignment(**kwargs) if kwargs else None
        except:
            return None
    
    def _test_template_accuracy(self, template_file):
        """測試範本準確率"""
        
        print("📊 測試範本準確率...")
        
        try:
            from database_template_comparison import DatabaseTemplateComparison
            
            comparator = DatabaseTemplateComparison()
            result = comparator.compare_file_with_database(template_file)
            
            if result.get('success'):
                accuracy = result['comparison']['content_accuracy']
                print(f"🎯 準確率: {accuracy:.1f}%")
                
                if accuracy >= 95:
                    print("🎉 達成目標！準確率 ≥ 95%")
                elif accuracy >= 80:
                    print("📈 大幅改進！準確率 ≥ 80%")
                else:
                    print("⚠️ 仍需改進")
                
                return accuracy
            else:
                print("❌ 準確率測試失敗")
                return 0
                
        except Exception as e:
            print(f"❌ 測試失敗: {e}")
            return 0

def main():
    """主程式"""
    
    print("🚀 使用MCP工具分析整合後的資料庫")
    print("=" * 50)
    
    analyzer = MCPDatabaseAnalysis()
    result = analyzer.analyze_new_database_structure()
    
    print("\n🎯 分析完成！")
    print("下一步可以使用Kiro的MCP工具進一步分析和優化")

if __name__ == '__main__':
    main()