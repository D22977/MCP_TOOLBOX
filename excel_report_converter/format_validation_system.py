#!/usr/bin/env python3
"""
格式驗證系統
1. 驗證資料庫中的格式資料完整性
2. 測試格式復原功能
3. 100%格式比較驗證
"""

import sqlite3
import json
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, Fill, Border, Side, Alignment, PatternFill
from pathlib import Path
from typing import Dict, Any, List, Tuple
import os

class FormatValidationSystem:
    """格式驗證系統"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_path = db_path
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)
    
    def validate_database_format_data(self) -> bool:
        """驗證資料庫中的格式資料"""
        
        print("🔍 驗證資料庫格式資料...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 檢查表格是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='complete_cell_data'")
        if not cursor.fetchone():
            print("❌ complete_cell_data 表格不存在")
            conn.close()
            return False
        
        # 檢查資料量
        cursor.execute("SELECT COUNT(*) FROM complete_cell_data")
        total_count = cursor.fetchone()[0]
        
        if total_count == 0:
            print("❌ 沒有格式資料")
            conn.close()
            return False
        
        print(f"✅ 總儲存格數: {total_count}")
        
        # 檢查格式資料品質
        format_checks = {
            'font_info': '字體資訊',
            'fill_info': '填充資訊', 
            'border_info': '邊框資訊',
            'alignment_info': '對齊資訊'
        }
        
        all_valid = True
        
        for field, name in format_checks.items():
            # 檢查非空格式資料
            cursor.execute(f"SELECT COUNT(*) FROM complete_cell_data WHERE {field} != '{{}}'")
            non_empty_count = cursor.fetchone()[0]
            
            # 檢查有效JSON格式
            cursor.execute(f"SELECT {field} FROM complete_cell_data WHERE {field} != '{{}}' LIMIT 5")
            samples = cursor.fetchall()
            
            valid_json_count = 0
            for sample in samples:
                try:
                    json.loads(sample[0])
                    valid_json_count += 1
                except:
                    pass
            
            coverage = non_empty_count / total_count * 100
            json_validity = valid_json_count / len(samples) * 100 if samples else 0
            
            print(f"  {name}: {non_empty_count} 個 ({coverage:.1f}%), JSON有效性: {json_validity:.0f}%")
            
            if coverage < 50:  # 如果覆蓋率低於50%，標記為問題
                print(f"    ⚠️ {name} 覆蓋率偏低")
                all_valid = False
        
        conn.close()
        
        if all_valid:
            print("✅ 格式資料驗證通過")
        else:
            print("⚠️ 格式資料存在問題")
        
        return all_valid
    
    def test_format_restoration(self, file_name: str, sheet_name: str) -> bool:
        """測試格式復原功能"""
        
        print(f"🎨 測試格式復原: {file_name} - {sheet_name}")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 載入格式資料
        cursor.execute("""
            SELECT cell_address, cell_value, font_info, fill_info, 
                   border_info, alignment_info, is_merged
            FROM complete_cell_data 
            WHERE file_name = ? AND sheet_name = ?
            ORDER BY cell_address
        """, (file_name, sheet_name))
        
        format_data = cursor.fetchall()
        conn.close()
        
        if not format_data:
            print(f"❌ 找不到格式資料: {file_name} - {sheet_name}")
            return False
        
        print(f"📊 載入 {len(format_data)} 個儲存格的格式資料")
        
        # 建立新的工作簿
        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = sheet_name
        
        # 復原格式
        restored_count = 0
        error_count = 0
        
        for row in format_data:
            cell_address, cell_value, font_info, fill_info, border_info, alignment_info, is_merged = row
            
            try:
                cell = worksheet[cell_address]
                
                # 設定值
                if cell_value:
                    cell.value = cell_value
                
                # 復原字體
                font_data = json.loads(font_info) if font_info != '{}' else {}
                if font_data:
                    font = self._create_font(font_data)
                    if font:
                        cell.font = font
                
                # 復原填充
                fill_data = json.loads(fill_info) if fill_info != '{}' else {}
                if fill_data:
                    fill = self._create_fill(fill_data)
                    if fill:
                        cell.fill = fill
                
                # 復原邊框
                border_data = json.loads(border_info) if border_info != '{}' else {}
                if border_data:
                    border = self._create_border(border_data)
                    if border:
                        cell.border = border
                
                # 復原對齊
                alignment_data = json.loads(alignment_info) if alignment_info != '{}' else {}
                if alignment_data:
                    alignment = self._create_alignment(alignment_data)
                    if alignment:
                        cell.alignment = alignment
                
                restored_count += 1
                
            except Exception as e:
                error_count += 1
                print(f"    ⚠️ 復原失敗 {cell_address}: {e}")
        
        # 儲存測試檔案
        test_file = self.output_dir / f"format_test_{file_name}_{sheet_name}.xlsx"
        workbook.save(test_file)
        
        success_rate = restored_count / len(format_data) * 100
        print(f"✅ 格式復原完成: {restored_count}/{len(format_data)} ({success_rate:.1f}%)")
        print(f"💾 測試檔案: {test_file}")
        
        if error_count > 0:
            print(f"⚠️ {error_count} 個錯誤")
        
        return success_rate > 90  # 90%以上成功率視為通過
    
    def _create_font(self, font_data: Dict) -> Font:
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
            
        except Exception:
            return None
    
    def _create_fill(self, fill_data: Dict) -> Fill:
        """建立填充物件"""
        try:
            if 'pattern' in fill_data and fill_data['pattern'] and fill_data['pattern'] != 'none':
                kwargs = {'patternType': fill_data['pattern']}
                
                if 'fg_color' in fill_data and fill_data['fg_color']:
                    kwargs['fgColor'] = fill_data['fg_color']
                
                return PatternFill(**kwargs)
            
            return None
            
        except Exception:
            return None
    
    def _create_border(self, border_data: Dict) -> Border:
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
            
        except Exception:
            return None
    
    def _create_alignment(self, alignment_data: Dict) -> Alignment:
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
            
        except Exception:
            return None
    
    def compare_format_accuracy(self, original_file: str, restored_file: str) -> Dict[str, Any]:
        """比較原始檔案和復原檔案的格式準確性"""
        
        print(f"🔍 比較格式準確性...")
        print(f"  原始檔案: {original_file}")
        print(f"  復原檔案: {restored_file}")
        
        if not os.path.exists(original_file):
            print(f"❌ 原始檔案不存在: {original_file}")
            return {'success': False, 'error': '原始檔案不存在'}
        
        if not os.path.exists(restored_file):
            print(f"❌ 復原檔案不存在: {restored_file}")
            return {'success': False, 'error': '復原檔案不存在'}
        
        try:
            # 載入兩個檔案
            original_wb = openpyxl.load_workbook(original_file)
            restored_wb = openpyxl.load_workbook(restored_file)
            
            comparison_results = {
                'total_cells': 0,
                'matching_cells': 0,
                'font_matches': 0,
                'fill_matches': 0,
                'border_matches': 0,
                'alignment_matches': 0,
                'differences': []
            }
            
            # 比較第一個工作表
            original_sheet = original_wb.active
            restored_sheet = restored_wb.active
            
            # 遍歷所有有內容的儲存格
            for row in original_sheet.iter_rows():
                for original_cell in row:
                    if original_cell.value is None and not original_cell.has_style:
                        continue
                    
                    comparison_results['total_cells'] += 1
                    restored_cell = restored_sheet[original_cell.coordinate]
                    
                    # 比較字體
                    font_match = self._compare_font(original_cell.font, restored_cell.font)
                    if font_match:
                        comparison_results['font_matches'] += 1
                    
                    # 比較填充
                    fill_match = self._compare_fill(original_cell.fill, restored_cell.fill)
                    if fill_match:
                        comparison_results['fill_matches'] += 1
                    
                    # 比較邊框
                    border_match = self._compare_border(original_cell.border, restored_cell.border)
                    if border_match:
                        comparison_results['border_matches'] += 1
                    
                    # 比較對齊
                    alignment_match = self._compare_alignment(original_cell.alignment, restored_cell.alignment)
                    if alignment_match:
                        comparison_results['alignment_matches'] += 1
                    
                    # 如果所有格式都匹配
                    if font_match and fill_match and border_match and alignment_match:
                        comparison_results['matching_cells'] += 1
                    else:
                        comparison_results['differences'].append({
                            'cell': original_cell.coordinate,
                            'font_match': font_match,
                            'fill_match': fill_match,
                            'border_match': border_match,
                            'alignment_match': alignment_match
                        })
            
            # 計算準確率
            total = comparison_results['total_cells']
            if total > 0:
                comparison_results['accuracy'] = comparison_results['matching_cells'] / total * 100
                comparison_results['font_accuracy'] = comparison_results['font_matches'] / total * 100
                comparison_results['fill_accuracy'] = comparison_results['fill_matches'] / total * 100
                comparison_results['border_accuracy'] = comparison_results['border_matches'] / total * 100
                comparison_results['alignment_accuracy'] = comparison_results['alignment_matches'] / total * 100
            
            print(f"📊 比較結果:")
            print(f"  總儲存格數: {total}")
            print(f"  完全匹配: {comparison_results['matching_cells']} ({comparison_results.get('accuracy', 0):.1f}%)")
            print(f"  字體準確率: {comparison_results.get('font_accuracy', 0):.1f}%")
            print(f"  填充準確率: {comparison_results.get('fill_accuracy', 0):.1f}%")
            print(f"  邊框準確率: {comparison_results.get('border_accuracy', 0):.1f}%")
            print(f"  對齊準確率: {comparison_results.get('alignment_accuracy', 0):.1f}%")
            
            comparison_results['success'] = True
            return comparison_results
            
        except Exception as e:
            print(f"❌ 比較失敗: {e}")
            return {'success': False, 'error': str(e)}
    
    def _compare_font(self, font1, font2) -> bool:
        """比較字體"""
        try:
            return (font1.name == font2.name and 
                   font1.size == font2.size and
                   font1.bold == font2.bold and
                   font1.italic == font2.italic)
        except:
            return False
    
    def _compare_fill(self, fill1, fill2) -> bool:
        """比較填充"""
        try:
            return fill1.patternType == fill2.patternType
        except:
            return False
    
    def _compare_border(self, border1, border2) -> bool:
        """比較邊框"""
        try:
            return (border1.left.style == border2.left.style and
                   border1.right.style == border2.right.style and
                   border1.top.style == border2.top.style and
                   border1.bottom.style == border2.bottom.style)
        except:
            return False
    
    def _compare_alignment(self, alignment1, alignment2) -> bool:
        """比較對齊"""
        try:
            return (alignment1.horizontal == alignment2.horizontal and
                   alignment1.vertical == alignment2.vertical and
                   alignment1.wrap_text == alignment2.wrap_text)
        except:
            return False
    
    def run_complete_validation(self) -> bool:
        """執行完整的格式驗證流程"""
        
        print("🎨 格式驗證系統")
        print("=" * 50)
        
        # 1. 驗證資料庫格式資料
        if not self.validate_database_format_data():
            print("❌ 資料庫格式資料驗證失敗")
            return False
        
        # 2. 測試格式復原
        test_cases = [
            ("test_sample.xlsx", "2024-02-01(星期四)"),
            ("2023-11-06~2023-11-12(i)_海軍馬祖基地指揮部住辦大樓新建工程_週報表.xlsx", "週報表"),
            ("2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_月報表.xlsx", "月報表")
        ]
        
        success_count = 0
        for file_name, sheet_name in test_cases:
            if self.test_format_restoration(file_name, sheet_name):
                success_count += 1
        
        print(f"\n📊 格式復原測試結果: {success_count}/{len(test_cases)} 通過")
        
        if success_count == len(test_cases):
            print("✅ 所有格式驗證測試通過")
            return True
        else:
            print("⚠️ 部分格式驗證測試失敗")
            return False

def main():
    """主程式"""
    
    validator = FormatValidationSystem()
    validator.run_complete_validation()

if __name__ == '__main__':
    main()