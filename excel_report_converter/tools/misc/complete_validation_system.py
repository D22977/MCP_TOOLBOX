#!/usr/bin/env python3
"""
完整驗證系統 - 2024年2月整月報表驗證
本腳本已重構，將格式建立與資料填入分離，以提升模組化與可維護性。
"""

import sys
import os
import calendar
import json
from datetime import datetime, timedelta

sys.path.append('src/intelligent_converter')
from mcp_wrapper import sqlite_server_mcp, working_excel_mcp, data_analyzer_mcp

class FormatBuilder:
    """格式建立器：僅負責根據資料庫定義，建立帶有正確格式的空白Excel報表。"""
    def __init__(self, database_path, template_path_snapshot, template_path_normal):
        self.database_path = database_path
        self.snapshot_template_file = template_path_snapshot
        self.normal_template_file = template_path_normal
        print("🛠️  FormatBuilder 初始化完成")

    def build(self, template_type):
        """根據範本類型，建立並回傳一個帶有格式的空白活頁簿。"""
        print(f"🎨 FormatBuilder: 開始建立 '{template_type}' 範本格式...")
        template_file = self.snapshot_template_file if template_type == 'snapshot' else self.normal_template_file
        
        workbook_data = working_excel_mcp.load_workbook(template_file)
        if not workbook_data.get('loaded'):
            raise IOError(f"無法載入範本檔案: {template_file}")

        worksheet = workbook_data['workbook'].active
        print(f"  ✅ 成功從 '{template_file}' 載入基礎格式")
        
        return workbook_data

class DataFiller:
    """資料填入器：負責將資料填入由FormatBuilder準備好的空白報表中。"""
    def __init__(self, database_path):
        self.database_path = database_path
        print("✍️  DataFiller 初始化完成")

    def fill(self, workbook_data, source_data, template_type):
        """根據範本類型，將資料填入活頁簿。"""
        print(f"✍️  DataFiller: 開始填入 '{template_type}' 資料...")
        worksheet = workbook_data['workbook'].active

        variable_cells = self._load_variable_cells()
        
        for cell_def in variable_cells:
            if cell_def['cell_type'] == 'basic':
                self._process_basic_cell(worksheet, source_data, cell_def)
            elif cell_def['cell_type'] == 'dynamic':
                self._process_dynamic_cell(worksheet, source_data, cell_def, template_type)
        
        print("  ✅ 資料填入完成")
        return workbook_data

    def _load_variable_cells(self) -> list:
        query = "SELECT * FROM variable_cells ORDER BY priority"
        return sqlite_server_mcp.execute_query(query, self.database_path)

    def _process_basic_cell(self, worksheet, source_data: dict, cell_def: dict):
        cell_address = cell_def['cell_address']
        value_to_write = None
        if cell_def['transformation_rule'] == 'fixed_conversion':
            value_to_write = cell_def['target_pattern']
        elif cell_def['transformation_rule'] == 'direct_copy':
            source_key = cell_def['source_pattern'].replace('construction_data[', '').replace(']', '')
            if source_key in source_data:
                value_to_write = source_data[source_key]

        if value_to_write is None: return

        try:
            is_merged = any(cell_address in r for r in worksheet.merged_cells.ranges)
            if is_merged:
                for merged_range in worksheet.merged_cells.ranges:
                    if cell_address in merged_range:
                        top_left_cell = worksheet.cell(row=merged_range.min_row, column=merged_range.min_col)
                        top_left_cell.value = value_to_write
                        break
            else:
                worksheet[cell_address].value = value_to_write
        except Exception as e:
            print(f"    ❌ 在 {cell_address} 寫入 '{value_to_write}' 時發生錯誤: {e}")

    def _process_dynamic_cell(self, worksheet, source_data: dict, cell_def: dict, template_type: str):
        if template_type == 'snapshot' and cell_def['transformation_rule'] == 'dynamic_insertion':
            self._apply_snapshot_dynamic_insertion(worksheet, source_data)
        elif template_type == 'normal' and cell_def['transformation_rule'] == 'aggregate_all':
            self._apply_normal_aggregate_insertion(worksheet, source_data)

    def _apply_snapshot_dynamic_insertion(self, worksheet, source_data: dict):
        a10_plus_data = {k: v for k, v in source_data.items() if k.startswith('A') and k[1:].isdigit() and int(k[1:]) >= 10}
        if a10_plus_data:
            sorted_items = sorted(a10_plus_data.items(), key=lambda item: int(item[0][1:]))
            content = "\n".join([str(item[1]) for item in sorted_items if item[1]])
            worksheet['A11'].value = content

    def _apply_normal_aggregate_insertion(self, worksheet, source_data: dict):
        a10_plus_data = {k: v for k, v in source_data.items() if k.startswith('A') and k[1:].isdigit() and int(k[1:]) >= 10}
        if a10_plus_data:
            content = "\n".join([str(v) for v in a10_plus_data.values() if v])
            worksheet['A10'].value = content

class CompleteValidationSystem:
    """完整驗證系統 (已重構)"""
    
    def __init__(self):
        self.database_path = "excel_reports.db"
        self.output_path = "output/validation_results"
        self.template_path = "output/generated"
        self.snapshot_template = f"{self.template_path}/監造快照單一範本.xlsx"
        self.normal_template = f"{self.template_path}/監造最佳單一範本.xlsx"
        self._verify_template_files()
        os.makedirs(self.output_path, exist_ok=True)
        self.february_dates = self._generate_february_dates()
        self.format_builder = FormatBuilder(self.database_path, self.snapshot_template, self.normal_template)
        self.data_filler = DataFiller(self.database_path)
        print("🚀 完整驗證系統(已重構)初始化")

    def _verify_template_files(self):
        print("🔍 驗證範本檔案...")
        for f in [self.snapshot_template, self.normal_template]:
            if not os.path.exists(f):
                raise FileNotFoundError(f"範本檔案不存在: {f}")
        print("  🎯 所有範本檔案驗證通過")

    def _generate_february_dates(self):
        # ... (代碼不變)
        dates = []
        for day in range(1, 30):
            date_obj = datetime(2024, 2, day)
            sheet_name = f"{date_obj.strftime('%Y-%m-%d')}({['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日'][date_obj.weekday()]})"
            dates.append({'date': date_obj.strftime('%Y-%m-%d'), 'sheet_name': sheet_name})
        return dates

    def run_complete_validation(self):
        print("🎯 開始完整驗證流程")
        validation_results = self._initialize_results()
        for date_info in self.february_dates:
            print(f"\n📅 處理日期: {date_info['date']}")
            source_data = self._read_source_data(date_info['sheet_name'], 'construction')
            if not source_data:
                print(f"⚠️ 沒有來源資料，跳過")
                continue
            validation_results['processed_dates'] += 1
            try:
                is_snapshot = self._determine_template_type(source_data, date_info['date'])
                template_type = 'snapshot' if is_snapshot else 'normal'
                print(f"📋 範本類型: {template_type}")
                if is_snapshot: validation_results['snapshot_dates'] += 1
                else: validation_results['normal_dates'] += 1
                workbook_data = self.format_builder.build(template_type)
                filled_workbook_data = self.data_filler.fill(workbook_data, source_data, template_type)
                output_file = f"{self.output_path}/reconstructed_{template_type}_{date_info['date']}.xlsx"
                working_excel_mcp.save_workbook(filled_workbook_data, output_file)
                print(f"  💾 重建檔案已儲存: {output_file}")
                validation_details = self._validate_against_real_data(output_file, date_info['sheet_name'])
                validation_score = validation_details['score']
                validation_results['successful_conversions'] += 1
                validation_results['validation_scores'].append(validation_score)
                detailed_result = {
                    'date': date_info['date'], 'template_type': template_type,
                    'conversion_success': True, 'validation_score': validation_score,
                    'output_file': output_file,
                    'discrepancies': validation_details['discrepancies']
                }
                validation_results['detailed_results'].append(detailed_result)
                print(f"✅ 處理成功，驗證分數: {validation_score:.1f}%")
                if validation_details['discrepancies']:
                    print(f"  ⚠️  發現 {len(validation_details['discrepancies'])} 項差異")
            except Exception as e:
                validation_results['failed_conversions'] += 1
                print(f"❌ 處理失敗: {e}")
        self._generate_final_report(validation_results)
        return validation_results

    def _initialize_results(self):
        return {
            'total_dates': len(self.february_dates), 'processed_dates': 0,
            'successful_conversions': 0, 'failed_conversions': 0,
            'snapshot_dates': 0, 'normal_dates': 0,
            'validation_scores': [], 'detailed_results': []
        }

    def _read_source_data(self, sheet_name: str, report_type: str) -> dict:
        file_type_char = '(c)' if report_type == 'construction' else '(i)'
        print(f"📊 讀取 {report_type} 資料...")
        query = (f"SELECT cell_address, cell_value FROM complete_cell_data "
                 f"WHERE sheet_name = ? AND file_name LIKE '%{file_type_char}%' "
                 f"AND cell_value IS NOT NULL AND cell_value != '' ORDER BY cell_address")
        results = sqlite_server_mcp.execute_query(query, self.database_path, (sheet_name,))
        if results:
            data = {row['cell_address']: row['cell_value'] for row in results}
            print(f"  ✅ 讀取到 {len(data)} 個儲存格")
            return data
        return {}

    def _determine_template_type(self, source_data: dict, date: str) -> bool:
        data_count = sum(1 for k in source_data if k.startswith('A') and k[1:].isdigit() and int(k[1:]) >= 10)
        return data_count > 33

    def _validate_against_real_data(self, output_file: str, sheet_name: str) -> dict:
        """與真實監造資料進行100%驗證，並記錄詳細差異。"""
        print(f"🔍 與真實監造資料進行100%驗證...")
        real_data = self._read_source_data(sheet_name, 'supervision')
        if not real_data: 
            return {'score': 0.0, 'discrepancies': [{'cell': 'N/A', 'expected': '有監造資料', 'actual': '無監造資料'}]}

        generated_workbook = working_excel_mcp.load_workbook(output_file)
        if not generated_workbook.get('loaded'): 
            return {'score': 0.0, 'discrepancies': [{'cell': 'N/A', 'expected': '可讀取生成檔案', 'actual': '無法讀取'}]}
        
        worksheet = generated_workbook['workbook'].active
        
        discrepancies = []
        matched_cells = 0
        total_cells = len(real_data)

        for addr, expected_val in real_data.items():
            actual_val_str = str(worksheet[addr].value or '').strip()
            expected_val_str = str(expected_val).strip()
            
            if actual_val_str == expected_val_str:
                matched_cells += 1
            else:
                discrepancy = {
                    'cell': addr,
                    'expected': expected_val_str,
                    'actual': actual_val_str
                }
                discrepancies.append(discrepancy)
                
        exact_match_rate = (matched_cells / total_cells) * 100 if total_cells > 0 else 0
        print(f"  🎯 精確匹配率: {exact_match_rate:.1f}% ({matched_cells}/{total_cells})")
        
        return {'score': exact_match_rate, 'discrepancies': discrepancies}

    def _generate_final_report(self, validation_results: dict):
        """生成最終驗證報告"""
        print(f"\n📊 生成最終驗證報告...")
        report_file = f"{self.output_path}/VALIDATION_REPORT_2024_02_REFACTORED.md"
        
        # 使用json模組來美化輸出
        report_content = json.dumps(validation_results, indent=4, ensure_ascii=False)
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report_content)
        print(f"  ✅ 驗證報告已生成: {report_file}")

def main():
    """主函數"""
    print("🎯 2024年2月整月報表完整驗證系統 (已重構)")
    print("=" * 80)
    validator = CompleteValidationSystem()
    validator.run_complete_validation()

if __name__ == "__main__":
    main()
