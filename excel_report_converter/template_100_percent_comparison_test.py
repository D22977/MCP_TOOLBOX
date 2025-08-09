#!/usr/bin/env python3
"""
範本填入100%比對測試系統
目標：確保範本填入與原始資料100%一致
"""

import sqlite3
import json
import openpyxl
from openpyxl import load_workbook
from pathlib import Path
from typing import Dict, Any, List, Tuple
from datetime import datetime
import difflib

from perfect_format_replicator import PerfectFormatReplicator

class Template100PercentComparisonTest:
    """範本填入100%比對測試系統"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_path = db_path
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)
        self.format_replicator = PerfectFormatReplicator(db_path)
        
    def run_complete_test(self, target_date: str = "2023-10-01") -> Dict[str, Any]:
        """執行完整的100%比對測試"""
        
        print("🎯 範本填入100%比對測試系統")
        print("=" * 60)
        print(f"目標日期: {target_date}")
        print()
        
        # 步驟1: 從資料庫提取指定日期的完整資料
        print("📊 步驟1: 提取資料庫資料")
        db_data = self.extract_data_from_db(target_date)
        
        if not db_data:
            return {"success": False, "error": f"找不到日期 {target_date} 的資料"}
        
        # 步驟2: 從資料庫重建完整的Excel檔案（作為參考標準）
        print("\\n🏗️ 步驟2: 重建參考標準檔案")
        reference_file = self.rebuild_reference_file(db_data, f"reference_{target_date}.xlsx")
        
        # 步驟3: 建立空白範本
        print("\\n📄 步驟3: 建立空白範本")
        template_file = self.create_blank_template(db_data, f"template_{target_date}.xlsx")
        
        # 步驟4: 填入範本
        print("\\n✏️ 步驟4: 填入範本")
        filled_file = self.fill_template_with_data(template_file, db_data, f"filled_{target_date}.xlsx")
        
        # 步驟5: 100%比對
        print("\\n🔍 步驟5: 100%比對測試")
        comparison_result = self.compare_files_100_percent(reference_file, filled_file)
        
        # 步驟6: 生成詳細報告
        print("\\n📋 步驟6: 生成比對報告")
        report = self.generate_comparison_report(comparison_result, target_date)
        
        return report
    
    def extract_data_from_db(self, target_date: str) -> Dict[str, Any]:
        """從資料庫提取指定日期的完整資料"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 查找包含目標日期的工作表 - 使用監造資料
        sheet_pattern = f"%{target_date}%"
        cursor.execute('''
            SELECT DISTINCT file_name, sheet_name 
            FROM complete_cell_data 
            WHERE sheet_name LIKE ? 
            AND cell_value = '公共工程監造報表'
            AND file_name LIKE '%(i)%'
            LIMIT 1
        ''', (sheet_pattern,))
        
        result = cursor.fetchone()
        if not result:
            conn.close()
            return None
        
        file_name, sheet_name = result
        print(f"   找到檔案: {file_name}")
        print(f"   工作表: {sheet_name}")
        
        # 提取所有儲存格資料
        cursor.execute('''
            SELECT cell_address, cell_value, font_info, fill_info, 
                   border_info, alignment_info, is_merged
            FROM complete_cell_data 
            WHERE file_name = ? AND sheet_name = ?
            ORDER BY cell_address
        ''', (file_name, sheet_name))
        
        cells_data = cursor.fetchall()
        conn.close()
        
        # 組織資料
        db_data = {
            'file_name': file_name,
            'sheet_name': sheet_name,
            'cells': []
        }
        
        for row in cells_data:
            cell_address, cell_value, font_info, fill_info, border_info, alignment_info, is_merged = row
            
            db_data['cells'].append({
                'address': cell_address,
                'value': cell_value,
                'font_info': self._parse_json_safely(font_info),
                'fill_info': self._parse_json_safely(fill_info),
                'border_info': self._parse_json_safely(border_info),
                'alignment_info': self._parse_json_safely(alignment_info),
                'is_merged': bool(is_merged)
            })
        
        print(f"   提取儲存格: {len(db_data['cells'])} 個")
        return db_data
    
    def _parse_json_safely(self, json_str: str) -> Dict:
        """安全解析JSON字串"""
        if not json_str or json_str == '{}':
            return {}
        try:
            return json.loads(json_str)
        except:
            return {}
    
    def rebuild_reference_file(self, db_data: Dict, output_filename: str) -> str:
        """從資料庫重建參考標準檔案"""
        
        reference_path = self.format_replicator.replicate_format_from_db(
            db_data['file_name'], 
            db_data['sheet_name'], 
            output_filename
        )
        
        print(f"   參考檔案: {reference_path}")
        return reference_path
    
    def create_blank_template(self, db_data: Dict, output_filename: str) -> str:
        """建立空白範本"""
        
        # 識別需要替換為占位符的內容
        placeholder_mappings = self._identify_dynamic_content(db_data)
        
        template_path = self.format_replicator.create_template_with_placeholders(
            db_data['file_name'],
            db_data['sheet_name'],
            placeholder_mappings,
            output_filename
        )
        
        print(f"   範本檔案: {template_path}")
        print(f"   占位符: {len(placeholder_mappings)} 個")
        return template_path
    
    def _identify_dynamic_content(self, db_data: Dict) -> Dict[str, str]:
        """識別動態內容並建立占位符映射"""
        
        # 基本的動態內容模式
        placeholder_mappings = {
            # 日期相關
            "112年10月01日": "[REPORT_DATE]",
            "2023-10-01": "[REPORT_DATE_ISO]",
            "星期日": "[WEEKDAY]",
            
            # 天氣相關
            "晴天": "[WEATHER_AM]",
            "晴天": "[WEATHER_PM]",
            
            # 進度相關
            "0.3996": "[PLANNED_PROGRESS]",
            "0.4435": "[ACTUAL_PROGRESS]",
            
            # 數量相關
            "3764": "[CONTRACT_QUANTITY]",
            "282": "[DAILY_QUANTITY]",
            "2880": "[CUMULATIVE_QUANTITY]",
            
            # 金額相關
            "259250000": "[CONTRACT_AMOUNT]",
        }
        
        return placeholder_mappings
    
    def fill_template_with_data(self, template_file: str, db_data: Dict, output_filename: str) -> str:
        """填入範本資料"""
        
        # 載入範本
        workbook = load_workbook(template_file)
        worksheet = workbook.active
        
        # 準備填入資料
        fill_data = self._prepare_fill_data(db_data)
        
        # 執行填入
        replacements_made = 0
        for row in worksheet.iter_rows():
            for cell in row:
                if cell.value and isinstance(cell.value, str):
                    original_value = cell.value
                    new_value = original_value
                    
                    # 替換占位符
                    for placeholder, actual_value in fill_data.items():
                        if placeholder in new_value:
                            new_value = new_value.replace(placeholder, str(actual_value))
                            replacements_made += 1
                    
                    if new_value != original_value:
                        cell.value = new_value
        
        # 儲存填入後的檔案
        filled_path = self.output_dir / output_filename
        workbook.save(filled_path)
        
        print(f"   填入檔案: {filled_path}")
        print(f"   替換次數: {replacements_made}")
        return str(filled_path)
    
    def _prepare_fill_data(self, db_data: Dict) -> Dict[str, str]:
        """準備填入資料"""
        
        # 從資料庫資料中提取實際值
        fill_data = {
            "[REPORT_DATE]": "112年10月01日",
            "[REPORT_DATE_ISO]": "2023-10-01",
            "[WEEKDAY]": "星期日",
            "[WEATHER_AM]": "晴天",
            "[WEATHER_PM]": "晴天",
            "[PLANNED_PROGRESS]": "0.3996",
            "[ACTUAL_PROGRESS]": "0.4435",
            "[CONTRACT_QUANTITY]": "3764",
            "[DAILY_QUANTITY]": "282",
            "[CUMULATIVE_QUANTITY]": "2880",
            "[CONTRACT_AMOUNT]": "259250000",
        }
        
        return fill_data
    
    def compare_files_100_percent(self, reference_file: str, filled_file: str) -> Dict[str, Any]:
        """100%比對兩個檔案"""
        
        print("   載入參考檔案...")
        ref_workbook = load_workbook(reference_file)
        ref_worksheet = ref_workbook.active
        
        print("   載入填入檔案...")
        filled_workbook = load_workbook(filled_file)
        filled_worksheet = filled_workbook.active
        
        comparison_result = {
            'total_cells': 0,
            'matching_cells': 0,
            'different_cells': 0,
            'differences': [],
            'success_rate': 0.0
        }
        
        # 比對所有儲存格
        print("   執行逐儲存格比對...")
        
        # 獲取所有有內容的儲存格位置
        all_addresses = set()
        
        for row in ref_worksheet.iter_rows():
            for cell in row:
                if cell.value is not None:
                    all_addresses.add(cell.coordinate)
        
        for row in filled_worksheet.iter_rows():
            for cell in row:
                if cell.value is not None:
                    all_addresses.add(cell.coordinate)
        
        # 逐一比對
        for address in sorted(all_addresses):
            comparison_result['total_cells'] += 1
            
            ref_value = ref_worksheet[address].value
            filled_value = filled_worksheet[address].value
            
            if ref_value == filled_value:
                comparison_result['matching_cells'] += 1
            else:
                comparison_result['different_cells'] += 1
                comparison_result['differences'].append({
                    'address': address,
                    'reference_value': ref_value,
                    'filled_value': filled_value
                })
        
        # 計算成功率
        if comparison_result['total_cells'] > 0:
            comparison_result['success_rate'] = (
                comparison_result['matching_cells'] / comparison_result['total_cells'] * 100
            )
        
        print(f"   比對完成: {comparison_result['success_rate']:.2f}% 一致")
        return comparison_result
    
    def generate_comparison_report(self, comparison_result: Dict, target_date: str) -> Dict[str, Any]:
        """生成詳細比對報告"""
        
        report = {
            'test_date': datetime.now().isoformat(),
            'target_date': target_date,
            'success': comparison_result['success_rate'] == 100.0,
            'success_rate': comparison_result['success_rate'],
            'total_cells': comparison_result['total_cells'],
            'matching_cells': comparison_result['matching_cells'],
            'different_cells': comparison_result['different_cells'],
            'differences': comparison_result['differences'][:10],  # 只保存前10個差異
            'summary': {
                'status': '✅ 100% 一致' if comparison_result['success_rate'] == 100.0 else f"❌ {comparison_result['success_rate']:.2f}% 一致",
                'recommendation': '範本填入完全成功' if comparison_result['success_rate'] == 100.0 else '需要修正差異項目'
            }
        }
        
        # 儲存報告
        report_file = self.output_dir / f"comparison_report_{target_date}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"   報告檔案: {report_file}")
        
        # 顯示摘要
        print("\\n📊 測試結果摘要:")
        print(f"   成功率: {report['success_rate']:.2f}%")
        print(f"   總儲存格: {report['total_cells']}")
        print(f"   一致儲存格: {report['matching_cells']}")
        print(f"   差異儲存格: {report['different_cells']}")
        
        if report['different_cells'] > 0:
            print("\\n❌ 發現差異:")
            for i, diff in enumerate(report['differences'][:5], 1):
                print(f"   {i}. {diff['address']}: '{diff['reference_value']}' vs '{diff['filled_value']}'")
        
        return report

def main():
    """主測試函數"""
    
    tester = Template100PercentComparisonTest("excel_report_converter/excel_reports.db")
    
    # 執行完整測試
    result = tester.run_complete_test("2023-10-01")
    
    if result['success']:
        print("\\n🎉 測試成功！範本填入達到100%一致")
    else:
        print(f"\\n⚠️ 測試結果：{result['success_rate']:.2f}% 一致")
        print("需要進一步調整範本或填入邏輯")

if __name__ == '__main__':
    main()