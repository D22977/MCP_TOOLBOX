#!/usr/bin/env python3
"""
100%準確率測試工具
驗證Enhanced Excel Parser是否能達到100%準確讀取
"""

import os
import sys
import json
import sqlite3
import openpyxl
from typing import Dict, List, Any, Tuple
from datetime import datetime
from pathlib import Path

# 添加專案根目錄到路徑
PROJECT_ROOT = Path(__file__).resolve().parents[2] # excel_report_converter
sys.path.insert(0, str(PROJECT_ROOT))

from src.config.constants import DB_PATH, EXCEL_REPORT_CONVERTER_ROOT

from src.input_layer.enhanced_excel_parser import EnhancedExcelParser

class AccuracyTester:
    """100%準確率測試器"""
    
    def __init__(self):
        self.db_path = DB_PATH
        self.parser = EnhancedExcelParser(self.db_path)
        
    def test_file_accuracy(self, filepath: str, sheet_name: str = None, max_rows: int = 20, max_cols: int = 10) -> Dict[str, Any]:
        """測試單個檔案的讀取準確率"""
        
        print(f"🔍 測試檔案: {os.path.basename(filepath)}")
        
        # 1. 使用Enhanced Excel Parser讀取並存入資料庫
        print("  📋 使用Enhanced Excel Parser讀取...")
        self.parser.parse_and_save(filepath)
        
        # 2. 直接讀取原始檔案
        print("  📖 直接讀取原始檔案...")
        original_data = self._read_original_file(filepath, sheet_name, max_rows, max_cols)
        
        # 3. 從資料庫讀取解析後的資料
        print("  💾 從資料庫讀取解析資料...")
        parsed_data = self._read_parsed_data(os.path.basename(filepath), sheet_name or original_data['sheet_name'], max_rows, max_cols)
        
        # 4. 進行100%比對
        print("  🔍 執行100%比對...")
        comparison_result = self._compare_data(original_data, parsed_data)
        
        # 5. 生成報告
        report = self._generate_report(filepath, comparison_result, original_data, parsed_data)
        
        return report
    
    def _read_original_file(self, filepath: str, sheet_name: str = None, max_rows: int = 20, max_cols: int = 10) -> Dict[str, Any]:
        """直接讀取原始Excel檔案"""
        
        with open(filepath, 'rb') as f:
            workbook = openpyxl.load_workbook(f, data_only=True)
        
        # 選擇工作表
        if sheet_name:
            sheet = workbook[sheet_name]
        else:
            sheet = workbook.active
        
        # 獲取合併範圍
        merged_ranges = list(sheet.merged_cells.ranges)
        merged_cells_dict = {}
        for merged_range in merged_ranges:
            for row in range(merged_range.min_row, merged_range.max_row + 1):
                for col in range(merged_range.min_col, merged_range.max_col + 1):
                    cell_coord = openpyxl.utils.get_column_letter(col) + str(row)
                    merged_cells_dict[cell_coord] = {
                        'is_merged': True,
                        'merge_range': str(merged_range),
                        'is_top_left': (row == merged_range.min_row and col == merged_range.min_col)
                    }
        
        # 讀取儲存格資料
        cells = {}
        for row in range(1, min(max_rows + 1, sheet.max_row + 1)):
            for col in range(1, min(max_cols + 1, sheet.max_column + 1)):
                cell_coord = openpyxl.utils.get_column_letter(col) + str(row)
                cell = sheet[cell_coord]
                
                merge_info = merged_cells_dict.get(cell_coord, {'is_merged': False})
                
                cells[cell_coord] = {
                    'value': str(cell.value) if cell.value is not None else None,
                    'is_merged': merge_info['is_merged'],
                    'merge_range': merge_info.get('merge_range'),
                    'is_top_left_of_merge': merge_info.get('is_top_left', False),
                    'font_name': cell.font.name if cell.font else None,
                    'font_size': cell.font.size if cell.font else None,
                    'font_bold': cell.font.bold if cell.font else None,
                    'alignment_horizontal': cell.alignment.horizontal if cell.alignment else None,
                    'alignment_vertical': cell.alignment.vertical if cell.alignment else None,
                    'border_left': cell.border.left.style if cell.border and cell.border.left else None,
                    'border_right': cell.border.right.style if cell.border and cell.border.right else None,
                    'border_top': cell.border.top.style if cell.border and cell.border.top else None,
                    'border_bottom': cell.border.bottom.style if cell.border and cell.border.bottom else None,
                }
        
        return {
            'sheet_name': sheet.title,
            'cells': cells,
            'merged_ranges': [str(r) for r in merged_ranges],
            'total_cells': len(cells)
        }
    
    def _read_parsed_data(self, filename: str, sheet_name: str, max_rows: int = 20, max_cols: int = 10) -> Dict[str, Any]:
        """從資料庫讀取解析後的資料"""
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 讀取儲存格資料
            cursor.execute("""
                SELECT cell_address, cell_value, font_info, fill_info, border_info, 
                       alignment_info, is_merged, merge_range, is_top_left_of_merge
                FROM complete_cell_data 
                WHERE file_name = ? AND sheet_name = ?
            """, (filename, sheet_name))
            
            rows = cursor.fetchall()
            
            cells = {}
            for row in rows:
                cell_coord = row[0]
                
                # 檢查是否在測試範圍內
                col_letter = ''.join([c for c in cell_coord if c.isalpha()])
                row_num = int(''.join([c for c in cell_coord if c.isdigit()]))
                col_num = openpyxl.utils.column_index_from_string(col_letter)
                
                if row_num <= max_rows and col_num <= max_cols:
                    font_info = json.loads(row[2]) if row[2] else {}
                    border_info = json.loads(row[4]) if row[4] else {}
                    alignment_info = json.loads(row[5]) if row[5] else {}
                    
                    cells[cell_coord] = {
                        'value': row[1],
                        'is_merged': bool(row[6]),
                        'merge_range': row[7],
                        'is_top_left_of_merge': bool(row[8]),
                        'font_name': font_info.get('name'),
                        'font_size': font_info.get('size'),
                        'font_bold': font_info.get('bold'),
                        'alignment_horizontal': alignment_info.get('horizontal'),
                        'alignment_vertical': alignment_info.get('vertical'),
                        'border_left': border_info.get('left_style'),
                        'border_right': border_info.get('right_style'),
                        'border_top': border_info.get('top_style'),
                        'border_bottom': border_info.get('bottom_style'),
                    }
            
            # 獲取合併範圍
            merged_ranges = list(set([cells[coord]['merge_range'] for coord in cells if cells[coord]['merge_range']]))
            
            return {
                'sheet_name': sheet_name,
                'cells': cells,
                'merged_ranges': merged_ranges,
                'total_cells': len(cells)
            }
    
    def _compare_data(self, original: Dict[str, Any], parsed: Dict[str, Any]) -> Dict[str, Any]:
        """比對原始資料和解析資料"""
        
        differences = []
        total_comparisons = 0
        
        # 比對儲存格數量
        original_cells = set(original['cells'].keys())
        parsed_cells = set(parsed['cells'].keys())
        
        missing_cells = original_cells - parsed_cells
        extra_cells = parsed_cells - original_cells
        
        if missing_cells:
            differences.append(f"缺少 {len(missing_cells)} 個儲存格: {list(missing_cells)[:10]}")
        
        if extra_cells:
            differences.append(f"多出 {len(extra_cells)} 個儲存格: {list(extra_cells)[:10]}")
        
        # 比對共同儲存格
        common_cells = original_cells & parsed_cells
        
        for cell_coord in sorted(common_cells):
            orig_cell = original['cells'][cell_coord]
            parsed_cell = parsed['cells'][cell_coord]
            
            # 比對各個屬性
            attributes = ['value', 'is_merged', 'merge_range', 'is_top_left_of_merge',
                         'font_name', 'font_size', 'font_bold', 'alignment_horizontal', 
                         'alignment_vertical', 'border_left', 'border_right', 'border_top', 'border_bottom']
            
            for attr in attributes:
                total_comparisons += 1
                orig_val = orig_cell.get(attr)
                parsed_val = parsed_cell.get(attr)
                
                if orig_val != parsed_val:
                    differences.append(f"{cell_coord} ({attr}): '{orig_val}' → '{parsed_val}'")
        
        # 比對合併範圍
        orig_merged = set(original['merged_ranges'])
        parsed_merged = set([r for r in parsed['merged_ranges'] if r])
        
        missing_merges = orig_merged - parsed_merged
        extra_merges = parsed_merged - orig_merged
        
        if missing_merges:
            differences.append(f"缺少合併範圍: {missing_merges}")
        
        if extra_merges:
            differences.append(f"多出合併範圍: {extra_merges}")
        
        # 計算準確率
        accuracy = ((total_comparisons - len([d for d in differences if ' → ' in d])) / total_comparisons * 100) if total_comparisons > 0 else 0
        
        return {
            'total_comparisons': total_comparisons,
            'differences': differences,
            'accuracy_percentage': accuracy,
            'missing_cells': len(missing_cells),
            'extra_cells': len(extra_cells),
            'missing_merges': len(missing_merges),
            'extra_merges': len(extra_merges)
        }
    
    def _generate_report(self, filepath: str, comparison: Dict[str, Any], original: Dict[str, Any], parsed: Dict[str, Any]) -> Dict[str, Any]:
        """生成測試報告"""
        
        report = {
            'test_time': datetime.now().isoformat(),
            'file_path': filepath,
            'file_name': os.path.basename(filepath),
            'sheet_name': original['sheet_name'],
            'accuracy_percentage': comparison['accuracy_percentage'],
            'total_comparisons': comparison['total_comparisons'],
            'original_cells': original['total_cells'],
            'parsed_cells': parsed['total_cells'],
            'differences_count': len(comparison['differences']),
            'missing_cells': comparison['missing_cells'],
            'extra_cells': comparison['extra_cells'],
            'missing_merges': comparison['missing_merges'],
            'extra_merges': comparison['extra_merges'],
            'differences': comparison['differences'][:20],  # 只顯示前20個差異
            'status': 'PASS' if comparison['accuracy_percentage'] == 100.0 else 'FAIL'
        }
        
        return report
    
    def print_report(self, report: Dict[str, Any]):
        """列印測試報告"""
        
        print(f"\n{'='*60}")
        print(f"📊 100%準確率測試報告")
        print(f"{'='*60}")
        print(f"📁 檔案: {report['file_name']}")
        print(f"📋 工作表: {report['sheet_name']}")
        print(f"⏰ 測試時間: {report['test_time']}")
        print(f"")
        print(f"📊 測試結果:")
        print(f"  🎯 準確率: {report['accuracy_percentage']:.1f}%")
        print(f"  📈 狀態: {'✅ PASS' if report['status'] == 'PASS' else '❌ FAIL'}")
        print(f"  🔍 總比對項目: {report['total_comparisons']}")
        print(f"  📋 原始儲存格: {report['original_cells']}")
        print(f"  💾 解析儲存格: {report['parsed_cells']}")
        print(f"")
        print(f"📋 差異統計:")
        print(f"  ❌ 內容/格式差異: {report['differences_count']}")
        print(f"  📉 缺少儲存格: {report['missing_cells']}")
        print(f"  📈 多出儲存格: {report['extra_cells']}")
        print(f"  🔗 缺少合併範圍: {report['missing_merges']}")
        print(f"  🔗 多出合併範圍: {report['extra_merges']}")
        
        if report['differences']:
            print(f"\n❌ 發現差異 (前10個):")
            for i, diff in enumerate(report['differences'][:10], 1):
                print(f"   {i}. {diff}")
        
        print(f"{'='*60}")

def main():
    """主函數"""
    
    print("🚀 Enhanced Excel Parser 100%準確率測試")
    print("="*50)
    
    # 測試檔案路徑
    test_file = EXCEL_REPORT_CONVERTER_ROOT / "file_convert" / "營造日周月報表" / "日報表" / "113.02" / "2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if not os.path.exists(test_file):
        print(f"❌ 測試檔案不存在: {test_file}")
        return
    
    # 執行測試
    tester = AccuracyTester()
    report = tester.test_file_accuracy(test_file, "2024-02-04(星期日)", max_rows=20, max_cols=10)
    
    # 列印報告
    tester.print_report(report)
    
    # 儲存報告
    report_path = f"output/accuracy_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 詳細報告已儲存: {report_path}")

if __name__ == "__main__":
    main()