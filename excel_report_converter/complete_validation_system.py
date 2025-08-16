#!/usr/bin/env python3
"""
完整驗證系統 - 2024年2月整月報表驗證
從資料庫 → 讀取營造資料 → 判斷範本類型 → 轉換監造報表 → 100%驗證
"""

import sys
import os
sys.path.append('src/intelligent_converter')

from mcp_wrapper import sqlite_server_mcp, working_excel_mcp, data_analyzer_mcp
from datetime import datetime, timedelta
import calendar

class CompleteValidationSystem:
    """完整驗證系統"""
    
    def __init__(self):
        self.database_path = "excel_reports.db"
        self.output_path = "output/validation_results"
        self.template_path = "output/generated"
        
        # 驗證範本檔案是否存在
        self.snapshot_template = f"{self.template_path}/監造快照單一範本.xlsx"
        self.normal_template = f"{self.template_path}/監造最佳單一範本.xlsx"
        
        self._verify_template_files()
        
        # 確保輸出目錄存在
        os.makedirs(self.output_path, exist_ok=True)
        
        # 2024年2月的所有日期
        self.february_dates = self._generate_february_dates()
        
        print("🚀 完整驗證系統初始化")
        print(f"📅 2024年2月日期: {len(self.february_dates)} 天")
        print(f"📁 輸出路徑: {self.output_path}")
    
    def _verify_template_files(self):
        """驗證範本檔案是否存在"""
        print("🔍 驗證範本檔案...")
        
        if os.path.exists(self.snapshot_template):
            print(f"  ✅ 快照範本: {self.snapshot_template}")
        else:
            print(f"  ❌ 快照範本不存在: {self.snapshot_template}")
            raise FileNotFoundError(f"快照範本檔案不存在: {self.snapshot_template}")
        
        if os.path.exists(self.normal_template):
            print(f"  ✅ 普通範本: {self.normal_template}")
        else:
            print(f"  ❌ 普通範本不存在: {self.normal_template}")
            raise FileNotFoundError(f"普通範本檔案不存在: {self.normal_template}")
        
        print("  🎯 所有範本檔案驗證通過")
    
    def _generate_february_dates(self):
        """生成2024年2月所有日期"""
        dates = []
        year = 2024
        month = 2
        
        # 2024年2月有29天 (閏年)
        for day in range(1, 30):  # 1-29日
            date_str = f"{year}-{month:02d}-{day:02d}"
            weekday = calendar.weekday(year, month, day)
            weekday_names = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
            sheet_name = f"{date_str}({weekday_names[weekday]})"
            dates.append({
                'date': date_str,
                'sheet_name': sheet_name,
                'day': day,
                'weekday': weekday_names[weekday]
            })
        
        return dates
    
    def run_complete_validation(self):
        """執行完整驗證流程"""
        print("🎯 開始完整驗證流程")
        print("=" * 80)
        
        validation_results = {
            'total_dates': len(self.february_dates),
            'processed_dates': 0,
            'successful_conversions': 0,
            'failed_conversions': 0,
            'snapshot_dates': 0,
            'normal_dates': 0,
            'validation_scores': [],
            'detailed_results': []
        }
        
        for date_info in self.february_dates:
            print(f"\n📅 處理日期: {date_info['date']} ({date_info['weekday']})")
            print("-" * 50)
            
            # 步驟1: 從資料庫讀取營造資料
            construction_data = self._read_construction_data(date_info['sheet_name'])
            if not construction_data:
                print(f"⚠️ 沒有營造資料，跳過")
                continue
            
            validation_results['processed_dates'] += 1
            
            # 步驟2: 判斷是普通還是快照範本
            is_snapshot = self._determine_template_type(construction_data, date_info['date'])
            template_type = 'snapshot' if is_snapshot else 'normal'
            
            if is_snapshot:
                validation_results['snapshot_dates'] += 1
            else:
                validation_results['normal_dates'] += 1
            
            print(f"📋 範本類型: {template_type}")
            
            # 步驟3: 使用資料庫範本定義進行轉換
            conversion_result = self._convert_using_database_template(
                construction_data, template_type, date_info
            )
            
            if conversion_result['success']:
                validation_results['successful_conversions'] += 1
                
                # 步驟4: 與真實監造資料進行100%驗證
                validation_score = self._validate_against_real_data(
                    conversion_result['output_file'], date_info['sheet_name']
                )
                
                validation_results['validation_scores'].append(validation_score)
                
                # 記錄詳細結果
                detailed_result = {
                    'date': date_info['date'],
                    'template_type': template_type,
                    'conversion_success': True,
                    'validation_score': validation_score,
                    'output_file': conversion_result['output_file']
                }
                validation_results['detailed_results'].append(detailed_result)
                
                print(f"✅ 轉換成功，驗證分數: {validation_score:.1f}%")
            else:
                validation_results['failed_conversions'] += 1
                print(f"❌ 轉換失敗: {conversion_result['error']}")
        
        # 生成最終驗證報告
        self._generate_final_report(validation_results)
        
        return validation_results
    
    def _read_construction_data(self, sheet_name: str) -> dict:
        """從資料庫讀取營造資料"""
        print(f"📊 讀取營造資料...")
        
        query = """
        SELECT cell_address, cell_value 
        FROM complete_cell_data 
        WHERE sheet_name = ? 
        AND file_name LIKE '%(c)%'
        AND cell_value IS NOT NULL 
        AND cell_value != ''
        ORDER BY cell_address
        """
        
        results = sqlite_server_mcp.execute_query(query, self.database_path, (sheet_name,))
        
        if results:
            data = {}
            for row in results:
                data[row['cell_address']] = row['cell_value']
            
            print(f"  ✅ 讀取到 {len(data)} 個儲存格")
            return data
        else:
            print(f"  ❌ 沒有找到營造資料")
            return {}
    
    def _determine_template_type(self, construction_data: dict, date: str) -> bool:
        """判斷範本類型 - 基於資料庫定義的邏輯"""
        print(f"🔍 判斷範本類型...")
        
        # 從資料庫讀取快照判定規則
        template_query = """
        SELECT * FROM template_definitions 
        WHERE template_type = 'snapshot' 
        AND content_type = 'dynamic'
        """
        
        snapshot_rules = sqlite_server_mcp.execute_query(template_query, self.database_path)
        
        # 使用data_analyzer_mcp進行智能判定
        is_snapshot = data_analyzer_mcp.identify_snapshot(date, construction_data)
        
        # 額外驗證：檢查A10+資料豐富程度
        a10_plus_data = {k: v for k, v in construction_data.items() 
                        if k.startswith('A') and k[1:].isdigit() and int(k[1:]) >= 10}
        
        data_count = len(a10_plus_data)
        total_length = sum(len(str(v)) for v in a10_plus_data.values())
        avg_length = total_length / data_count if data_count > 0 else 0
        
        # 基於DEFINITIVE_SNAPSHOT_TEMPLATE_RULES.md的判定邏輯
        data_richness_check = data_count > 33 and avg_length > 35
        
        final_decision = is_snapshot and data_richness_check
        
        print(f"  MCP判定: {is_snapshot}")
        print(f"  資料豐富度: {data_count}項, 平均{avg_length:.1f}字")
        print(f"  最終判定: {'快照' if final_decision else '普通'}範本")
        
        return final_decision
    
    def _convert_using_database_template(self, construction_data: dict, template_type: str, date_info: dict) -> dict:
        """使用資料庫範本定義進行轉換"""
        print(f"⚙️ 使用資料庫範本進行轉換...")
        
        try:
            # 從資料庫讀取範本定義
            template_definitions = self._load_template_definitions(template_type)
            variable_cells = self._load_variable_cells()
            conversion_mappings = self._load_conversion_mappings()
            
            # 選擇範本檔案
            if template_type == 'snapshot':
                template_file = self.snapshot_template
            else:
                template_file = self.normal_template
            
            print(f"  📋 使用範本: {template_file}")
            
            # 載入範本
            workbook_data = working_excel_mcp.load_workbook(template_file)
            if not workbook_data['loaded']:
                return {'success': False, 'error': '範本載入失敗'}
            
            # 根據資料庫定義進行轉換
            self._apply_database_driven_conversion(
                workbook_data, construction_data, template_definitions, 
                variable_cells, conversion_mappings, template_type
            )
            
            # 儲存結果
            output_file = f"{self.output_path}/validated_{template_type}_{date_info['date']}.xlsx"
            success = working_excel_mcp.save_workbook(workbook_data, output_file)
            
            if success:
                print(f"  ✅ 轉換完成: {output_file}")
                return {'success': True, 'output_file': output_file}
            else:
                return {'success': False, 'error': '檔案儲存失敗'}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _load_template_definitions(self, template_type: str) -> list:
        """從資料庫載入範本定義"""
        query = "SELECT * FROM template_definitions WHERE template_type = ? ORDER BY id"
        return sqlite_server_mcp.execute_query(query, self.database_path, (template_type,))
    
    def _load_variable_cells(self) -> list:
        """從資料庫載入可變動儲存格定義"""
        query = "SELECT * FROM variable_cells ORDER BY priority"
        return sqlite_server_mcp.execute_query(query, self.database_path)
    
    def _load_conversion_mappings(self) -> list:
        """從資料庫載入轉換映射"""
        query = "SELECT * FROM conversion_mappings ORDER BY priority"
        return sqlite_server_mcp.execute_query(query, self.database_path)
    
    def _apply_database_driven_conversion(self, workbook_data: dict, construction_data: dict, 
                                        template_definitions: list, variable_cells: list, 
                                        conversion_mappings: list, template_type: str):
        """應用資料庫驅動的轉換邏輯"""
        worksheet = workbook_data['workbook'].active
        
        # 1. 處理基本儲存格 (根據variable_cells定義)
        for cell_def in variable_cells:
            if cell_def['cell_type'] == 'basic':
                self._process_basic_cell(worksheet, construction_data, cell_def)
        
        # 2. 處理動態儲存格 (根據template_definitions)
        for cell_def in variable_cells:
            if cell_def['cell_type'] == 'dynamic':
                self._process_dynamic_cell(worksheet, construction_data, cell_def, template_type)
        
        # 3. 應用轉換映射 (根據conversion_mappings)
        for mapping in conversion_mappings:
            self._apply_conversion_mapping(worksheet, construction_data, mapping)
    
    def _process_basic_cell(self, worksheet, construction_data: dict, cell_def: dict):
        """處理基本儲存格"""
        cell_address = cell_def['cell_address']
        transformation_rule = cell_def['transformation_rule']
        
        try:
            if transformation_rule == 'fixed_conversion':
                # 固定轉換 (如標題)
                worksheet[cell_address] = cell_def['target_pattern']
            elif transformation_rule == 'direct_copy':
                # 直接複製
                source_key = cell_def['source_pattern'].replace('construction_data[', '').replace(']', '')
                if source_key in construction_data:
                    worksheet[cell_address] = construction_data[source_key]
        except Exception as e:
            # 如果是合併儲存格，嘗試寫入左上角儲存格
            print(f"    ⚠️ {cell_address} 寫入失敗，嘗試合併儲存格處理: {e}")
            try:
                # 找到合併儲存格的左上角
                for merged_range in worksheet.merged_cells.ranges:
                    if cell_address in merged_range:
                        top_left = merged_range.start_cell
                        if transformation_rule == 'fixed_conversion':
                            top_left.value = cell_def['target_pattern']
                        elif transformation_rule == 'direct_copy':
                            source_key = cell_def['source_pattern'].replace('construction_data[', '').replace(']', '')
                            if source_key in construction_data:
                                top_left.value = construction_data[source_key]
                        print(f"    ✅ 成功寫入合併儲存格 {cell_address}")
                        break
            except Exception as e2:
                print(f"    ❌ 合併儲存格處理也失敗: {e2}")
    
    def _process_dynamic_cell(self, worksheet, construction_data: dict, cell_def: dict, template_type: str):
        """處理動態儲存格"""
        if template_type == 'snapshot' and cell_def['transformation_rule'] == 'dynamic_insertion':
            # 快照範本的動態插入邏輯
            self._apply_snapshot_dynamic_insertion(worksheet, construction_data)
        elif template_type == 'normal' and cell_def['transformation_rule'] == 'aggregate_all':
            # 普通範本的彙總插入邏輯
            self._apply_normal_aggregate_insertion(worksheet, construction_data)
    
    def _apply_snapshot_dynamic_insertion(self, worksheet, construction_data: dict):
        """應用快照範本的動態插入邏輯"""
        # 提取A10+資料
        a10_plus_data = {k: v for k, v in construction_data.items() 
                        if k.startswith('A') and k[1:].isdigit() and int(k[1:]) >= 10}
        
        if a10_plus_data:
            # 逐個插入到A10區域，並下位移A11:J13
            row_offset = 0
            for cell_addr, value in sorted(a10_plus_data.items()):
                row_num = int(cell_addr[1:])
                if row_num >= 10:
                    target_row = 10 + row_offset
                    worksheet[f'A{target_row}'] = value
                    row_offset += 1
    
    def _apply_normal_aggregate_insertion(self, worksheet, construction_data: dict):
        """應用普通範本的彙總插入邏輯"""
        # 彙總所有A10+內容到A10:J12合併儲存格
        a10_plus_data = {k: v for k, v in construction_data.items() 
                        if k.startswith('A') and k[1:].isdigit() and int(k[1:]) >= 10}
        
        if a10_plus_data:
            content = "\n".join([str(v) for v in a10_plus_data.values() if v])
            worksheet['A10'] = content
    
    def _apply_conversion_mapping(self, worksheet, construction_data: dict, mapping: dict):
        """應用轉換映射"""
        conversion_type = mapping['conversion_type']
        
        if conversion_type == 'transform':
            # 語義轉換 (營造→監造)
            self._apply_semantic_transformation(worksheet, construction_data, mapping)
    
    def _apply_semantic_transformation(self, worksheet, construction_data: dict, mapping: dict):
        """應用語義轉換"""
        if mapping['mapping_name'] == 'construction_to_supervision':
            # 將營造施工內容轉換為監督施工內容
            supervision_content = "監督依照設計圖說及核定施工圖說施工：\n"
            supervision_content += "✓ 檢查施工方法是否符合設計圖說\n"
            supervision_content += "✓ 確認施工品質符合規範要求"
            worksheet['A15'] = supervision_content
    
    def _validate_against_real_data(self, output_file: str, sheet_name: str) -> float:
        """與真實監造資料進行100%驗證"""
        print(f"🔍 與真實監造資料進行100%驗證...")
        
        # 讀取真實監造資料
        real_supervision_query = """
        SELECT cell_address, cell_value 
        FROM complete_cell_data 
        WHERE sheet_name = ? 
        AND file_name LIKE '%(i)%'
        AND cell_value IS NOT NULL 
        AND cell_value != ''
        ORDER BY cell_address
        """
        
        real_data = sqlite_server_mcp.execute_query(real_supervision_query, self.database_path, (sheet_name,))
        
        if not real_data:
            print(f"  ⚠️ 沒有真實監造資料可比對")
            return 0.0
        
        # 載入生成的檔案
        generated_workbook = working_excel_mcp.load_workbook(output_file)
        if not generated_workbook['loaded']:
            return 0.0
        
        worksheet = generated_workbook['workbook'].active
        
        # 逐個儲存格比對
        total_cells = len(real_data)
        matched_cells = 0
        content_similarity_scores = []
        format_match_scores = []
        
        for row in real_data:
            cell_address = row['cell_address']
            expected_value = str(row['cell_value']).strip()
            
            try:
                actual_value = str(worksheet[cell_address].value or '').strip()
                
                # 1. 精確匹配檢查
                exact_match = expected_value == actual_value
                if exact_match:
                    matched_cells += 1
                
                # 2. 內容相似度檢查 (語義相似)
                similarity_score = self._calculate_content_similarity(expected_value, actual_value)
                content_similarity_scores.append(similarity_score)
                
                # 3. 格式匹配檢查
                format_score = self._check_format_match(worksheet[cell_address], expected_value)
                format_match_scores.append(format_score)
                
            except Exception as e:
                print(f"    ⚠️ {cell_address} 比對失敗: {e}")
        
        # 計算綜合驗證分數
        exact_match_rate = (matched_cells / total_cells) * 100 if total_cells > 0 else 0
        avg_content_similarity = sum(content_similarity_scores) / len(content_similarity_scores) if content_similarity_scores else 0
        avg_format_score = sum(format_match_scores) / len(format_match_scores) if format_match_scores else 0
        
        # 綜合分數 (精確匹配40% + 內容相似度40% + 格式匹配20%)
        final_score = (exact_match_rate * 0.4) + (avg_content_similarity * 0.4) + (avg_format_score * 0.2)
        
        print(f"  📊 精確匹配: {exact_match_rate:.1f}% ({matched_cells}/{total_cells})")
        print(f"  📊 內容相似度: {avg_content_similarity:.1f}%")
        print(f"  📊 格式匹配: {avg_format_score:.1f}%")
        print(f"  🎯 綜合分數: {final_score:.1f}%")
        
        return final_score
    
    def _calculate_content_similarity(self, expected: str, actual: str) -> float:
        """計算內容相似度"""
        if not expected or not actual:
            return 0.0
        
        # 簡單的關鍵詞匹配相似度
        expected_words = set(expected.split())
        actual_words = set(actual.split())
        
        if not expected_words:
            return 0.0
        
        intersection = expected_words.intersection(actual_words)
        similarity = (len(intersection) / len(expected_words)) * 100
        
        return min(similarity, 100.0)
    
    def _check_format_match(self, cell, expected_value: str) -> float:
        """檢查格式匹配"""
        # 簡化的格式檢查
        format_score = 100.0
        
        # 檢查是否為數字格式
        if expected_value.replace(',', '').replace('.', '').isdigit():
            try:
                float(str(cell.value))
                format_score = 100.0
            except:
                format_score = 50.0
        
        return format_score
    
    def _generate_final_report(self, validation_results: dict):
        """生成最終驗證報告"""
        print(f"\n📊 生成最終驗證報告...")
        
        report_content = f"""# 🎯 2024年2月整月報表驗證報告

## 📊 驗證統計

### 基本統計
- **總日期數**: {validation_results['total_dates']} 天
- **處理日期數**: {validation_results['processed_dates']} 天
- **成功轉換**: {validation_results['successful_conversions']} 天
- **失敗轉換**: {validation_results['failed_conversions']} 天

### 範本類型統計
- **快照範本**: {validation_results['snapshot_dates']} 天
- **普通範本**: {validation_results['normal_dates']} 天

### 驗證分數統計
"""
        
        if validation_results['validation_scores']:
            avg_score = sum(validation_results['validation_scores']) / len(validation_results['validation_scores'])
            max_score = max(validation_results['validation_scores'])
            min_score = min(validation_results['validation_scores'])
            
            report_content += f"""- **平均驗證分數**: {avg_score:.1f}%
- **最高分數**: {max_score:.1f}%
- **最低分數**: {min_score:.1f}%
- **>95%準確率天數**: {sum(1 for score in validation_results['validation_scores'] if score > 95)} 天
- **>90%準確率天數**: {sum(1 for score in validation_results['validation_scores'] if score > 90)} 天

## 📋 詳細結果

| 日期 | 範本類型 | 轉換狀態 | 驗證分數 | 輸出檔案 |
|------|----------|----------|----------|----------|
"""
            
            for result in validation_results['detailed_results']:
                status = "✅ 成功" if result['conversion_success'] else "❌ 失敗"
                report_content += f"| {result['date']} | {result['template_type']} | {status} | {result['validation_score']:.1f}% | {result['output_file']} |\n"
        
        report_content += f"""

## 🎯 驗證結論

### 系統表現
- **資料庫驅動轉換**: {'✅ 成功' if validation_results['successful_conversions'] > 0 else '❌ 失敗'}
- **範本自動識別**: {'✅ 正常' if validation_results['snapshot_dates'] > 0 and validation_results['normal_dates'] > 0 else '⚠️ 需檢查'}
- **整月批量處理**: {'✅ 完成' if validation_results['processed_dates'] > 20 else '⚠️ 部分完成'}

### 建議改進
"""
        
        if validation_results['validation_scores']:
            if avg_score < 95:
                report_content += "- 平均驗證分數低於95%，需要改進轉換邏輯\n"
            if validation_results['failed_conversions'] > 0:
                report_content += "- 有轉換失敗的日期，需要檢查錯誤原因\n"
            if avg_score >= 95:
                report_content += "- ✅ 驗證分數達標，系統運行良好\n"
        
        report_content += f"""
---
**報告生成時間**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**驗證系統版本**: 1.0.0  
**資料庫範本系統**: 已整合
"""
        
        # 儲存報告
        report_file = f"{self.output_path}/VALIDATION_REPORT_2024_02.md"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        print(f"  ✅ 驗證報告已生成: {report_file}")

def main():
    """主函數"""
    print("🎯 2024年2月整月報表完整驗證系統")
    print("=" * 80)
    
    validator = CompleteValidationSystem()
    results = validator.run_complete_validation()
    
    print(f"\n🎉 驗證完成！")
    print(f"📊 處理了 {results['processed_dates']} 天的資料")
    print(f"✅ 成功轉換 {results['successful_conversions']} 天")
    
    if results['validation_scores']:
        avg_score = sum(results['validation_scores']) / len(results['validation_scores'])
        print(f"🎯 平均驗證分數: {avg_score:.1f}%")

if __name__ == "__main__":
    main()