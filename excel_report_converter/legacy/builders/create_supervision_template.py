#!/usr/bin/env python3
"""
監造報表範本生成器
從監造報表原始檔案生成空白範本
"""

import sys
import os
import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
import openpyxl
from openpyxl.styles import Font, Fill, Border, Alignment, PatternFill, Side
from openpyxl.utils import get_column_letter
from pathlib import Path
import shutil

sys.path.append('.')
sys.path.append('..')

# 導入詳細分析規則
from detailed_analysis_rules import is_content_fixed_by_analysis

class SupervisionTemplateGenerator:
    """監造報表範本生成器"""
    
    def __init__(self):
        self.supervision_keywords = [
            '公共工程監造報表', '監造日期', '監造項目', '監造結果', 
            '改善建議', '監造工程師', '監造單位', '工程進度',
            '品質檢查', '安全檢查', '環保檢查', '監造簽名'
        ]
        # 加入資料庫連接
        self.db_connection = None
        self.source_filename = None
        
    def generate_supervision_template(self, source_file: str, output_file: str = None) -> Dict[str, Any]:
        """從監造報表原始檔案生成空白範本"""
        
        print(f"🏗️ 監造報表範本生成器")
        print(f"📄 來源檔案: {source_file}")
        
        if not os.path.exists(source_file):
            return {'error': f'來源檔案不存在: {source_file}'}
        
        if not output_file:
            output_file = "templates/supervision_daily_template.xlsx"
        
        # 確保輸出目錄存在
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # 設定資料庫連接和檔案名
        self.source_filename = os.path.basename(source_file)
        try:
            self.db_connection = sqlite3.connect('excel_reports.db')
            print(f"  🔗 已連接資料庫進行統計分析")
        except Exception as e:
            print(f"  ⚠️ 資料庫連接失敗，使用原有邏輯: {e}")
            self.db_connection = None
        
        result = {
            'source_file': source_file,
            'output_file': output_file,
            'sheets_processed': 0,
            'cells_total': 0,
            'cells_kept': 0,
            'cells_cleared': 0,
            'processing_time': 0,
            'sheet_details': [],
            'format_preserved': True
        }
        
        start_time = datetime.now()
        
        try:
            # 複製原檔案作為基礎
            shutil.copy2(source_file, output_file)
            print(f"  📋 已複製原檔案到: {output_file}")
            
            # 開啟工作簿進行清理
            workbook = openpyxl.load_workbook(output_file)
            
            # 處理每個工作表
            for sheet_name in workbook.sheetnames:
                sheet_result = self._clean_supervision_worksheet(
                    workbook[sheet_name], 
                    sheet_name
                )
                
                result['sheet_details'].append(sheet_result)
                result['sheets_processed'] += 1
                result['cells_total'] += sheet_result['cells_total']
                result['cells_kept'] += sheet_result['cells_kept']
                result['cells_cleared'] += sheet_result['cells_cleared']
            
            # 儲存清理後的範本
            workbook.save(output_file)
            
            # 關閉資料庫連接
            if self.db_connection:
                self.db_connection.close()
            
            end_time = datetime.now()
            result['processing_time'] = (end_time - start_time).total_seconds()
            
            print(f"  ✅ 監造範本生成完成")
            print(f"  📊 處理 {result['sheets_processed']} 工作表")
            print(f"  📋 總儲存格: {result['cells_total']}")
            print(f"  ✅ 保留固定內容: {result['cells_kept']}")
            print(f"  🧹 清空變數內容: {result['cells_cleared']}")
            print(f"  ⏱️ 處理時間: {result['processing_time']:.2f}秒")
            print(f"  💾 範本儲存至: {output_file}")
            
            # 生成分析規則報告
            self._generate_analysis_report(result)
            
            return result
            
        except Exception as e:
            error_msg = f"監造範本生成失敗: {str(e)}"
            print(f"  ❌ {error_msg}")
            return {'error': error_msg}
    
    def _clean_supervision_worksheet(self, worksheet, sheet_name: str) -> Dict[str, Any]:
        """清理監造報表工作表"""
        
        print(f"    📄 處理監造工作表: {sheet_name}")
        
        sheet_result = {
            'sheet_name': sheet_name,
            'cells_total': 0,
            'cells_kept': 0,
            'cells_cleared': 0,
            'fixed_content_found': [],
            'variable_content_cleared': [],
            'supervision_features': []
        }
        
        # 遍歷所有有值的儲存格
        for row in worksheet.iter_rows():
            for cell in row:
                if cell.value is not None:
                    sheet_result['cells_total'] += 1
                    
                    # 判斷是否為監造報表的固定內容（傳入儲存格位置）
                    if self._is_supervision_fixed_content(cell.value, cell.coordinate):
                        # 保留固定內容
                        sheet_result['cells_kept'] += 1
                        sheet_result['fixed_content_found'].append({
                            'address': cell.coordinate,
                            'value': str(cell.value)[:50]
                        })
                        
                        # 記錄監造特徵
                        for keyword in self.supervision_keywords:
                            if keyword in str(cell.value):
                                sheet_result['supervision_features'].append({
                                    'keyword': keyword,
                                    'address': cell.coordinate,
                                    'value': str(cell.value)[:30]
                                })
                    else:
                        # 清空變數內容，但保留格式
                        original_value = cell.value
                        cell.value = None  # 清空內容但保留格式
                        
                        sheet_result['cells_cleared'] += 1
                        sheet_result['variable_content_cleared'].append({
                            'address': cell.coordinate,
                            'original_value': str(original_value)[:50]
                        })
        
        print(f"      📊 {sheet_result['cells_total']} 儲存格 "
              f"(保留 {sheet_result['cells_kept']}, "
              f"清空 {sheet_result['cells_cleared']})")
        
        if sheet_result['supervision_features']:
            print(f"      🎯 發現監造特徵: {len(sheet_result['supervision_features'])} 個")
        
        return sheet_result
    
    def _analyze_cell_from_database(self, cell_address: str, cell_value: Any) -> Dict[str, Any]:
        """從資料庫分析儲存格的固定/變數特性"""
        
        if not self.db_connection or not self.source_filename:
            return {'is_analyzed': False}
        
        try:
            cursor = self.db_connection.cursor()
            
            # 統計該位置在所有工作表中的值分布
            query = '''
            SELECT cell_value, COUNT(*) as frequency,
                   COUNT(*) * 100.0 / (SELECT COUNT(DISTINCT sheet_name) 
                                       FROM complete_cell_data 
                                       WHERE file_name = ? AND cell_address = ?) as percentage
            FROM complete_cell_data 
            WHERE file_name = ? AND cell_address = ?
            GROUP BY cell_value
            ORDER BY frequency DESC
            '''
            
            cursor.execute(query, (self.source_filename, cell_address, self.source_filename, cell_address))
            results = cursor.fetchall()
            
            if not results:
                return {'is_analyzed': False}
            
            total_sheets = len(results) if len(results) > 1 else sum(r[1] for r in results)
            most_common_value, most_common_count, most_common_percentage = results[0]
            
            analysis = {
                'is_analyzed': True,
                'total_variations': len(results),
                'most_common_value': most_common_value,
                'most_common_count': most_common_count,
                'most_common_percentage': most_common_percentage,
                'is_consistent': len(results) == 1,  # 只有一種值
                'is_mostly_consistent': most_common_percentage >= 90,  # 90%以上相同
                'current_value_matches_common': str(cell_value) == str(most_common_value)
            }
            
            return analysis
            
        except Exception as e:
            print(f"      ⚠️ 資料庫分析失敗 {cell_address}: {e}")
            return {'is_analyzed': False}
    
    def _is_supervision_fixed_content(self, value: Any, cell_address: str = None) -> bool:
        """判斷是否為監造報表的固定內容（應該保留）"""
        
        if not value or str(value).strip() == '':
            return False
        
        value_str = str(value).strip()
        
        # 1. 優先使用詳細分析規則
        if cell_address:
            analysis_result = is_content_fixed_by_analysis(cell_address, value_str)
            # 如果詳細分析有明確結果，直接使用
            if analysis_result is not None:
                return analysis_result
        
        # 2. 進行資料庫統計分析作為補充
        if cell_address and self.db_connection:
            db_analysis = self._analyze_cell_from_database(cell_address, value)
            if db_analysis['is_analyzed']:
                # 如果該位置在所有工作表中都是相同值，則為固定內容
                if db_analysis['is_consistent']:
                    return True
                # 如果變化很大，則為變數內容
                elif db_analysis['total_variations'] > 10:
                    return False
        
        # 3. 基於業務邏輯的補充規則
        
        # 3.1 標籤格式（以冒號結尾的標籤）
        if value_str.endswith('：') or value_str.endswith(':'):
            return True
        
        # 3.2 固定說明文字和編號
        if (value_str.startswith(('註：', '注：', '說明：')) or 
            value_str.strip().startswith(('1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.'))):
            return True
        
        # 3.3 表格欄位標題
        table_headers = ['項目', '內容', '說明', '備註', '數量', '單位', '規格', '材質', '尺寸']
        if value_str in table_headers:
            return True
        
        # 3.4 短的純標籤文字（不包含變數資料）
        if len(value_str) <= 6 and not self._contains_specific_data(value_str):
            return True
        
        # 3.5 預設為變數內容
        return False
    
    def _generate_analysis_report(self, result: Dict[str, Any]) -> None:
        """生成分析規則報告，用於持續改進"""
        
        if not self.db_connection:
            return
        
        try:
            report_file = "templates/supervision_template_analysis_report.json"
            
            # 統計資料庫中的內容分布
            cursor = self.db_connection.cursor()
            
            # 找出所有一致性內容（固定內容候選）
            consistent_query = '''
            SELECT cell_address, cell_value, COUNT(*) as frequency
            FROM complete_cell_data 
            WHERE file_name = ?
            GROUP BY cell_address, cell_value
            HAVING COUNT(*) = (SELECT COUNT(DISTINCT sheet_name) 
                              FROM complete_cell_data 
                              WHERE file_name = ?)
            ORDER BY cell_address
            '''
            
            cursor.execute(consistent_query, (self.source_filename, self.source_filename))
            consistent_content = cursor.fetchall()
            
            # 找出變化很大的內容（變數內容候選）
            variable_query = '''
            SELECT cell_address, COUNT(DISTINCT cell_value) as variations
            FROM complete_cell_data 
            WHERE file_name = ?
            GROUP BY cell_address
            HAVING COUNT(DISTINCT cell_value) > 5
            ORDER BY variations DESC
            '''
            
            cursor.execute(variable_query, (self.source_filename,))
            variable_content = cursor.fetchall()
            
            analysis_report = {
                'generated_at': datetime.now().isoformat(),
                'source_file': self.source_filename,
                'template_quality_score': (result['cells_kept'] / result['cells_total'] * 100) if result['cells_total'] > 0 else 0,
                'statistics': {
                    'total_cells': result['cells_total'],
                    'cells_kept': result['cells_kept'],
                    'cells_cleared': result['cells_cleared'],
                    'keep_ratio': result['cells_kept'] / result['cells_total'] if result['cells_total'] > 0 else 0
                },
                'consistent_content_found': [
                    {'address': addr, 'value': val, 'frequency': freq} 
                    for addr, val, freq in consistent_content[:20]  # 前20個
                ],
                'variable_content_found': [
                    {'address': addr, 'variations': var} 
                    for addr, var in variable_content[:20]  # 前20個
                ],
                'improvement_suggestions': self._generate_improvement_suggestions(consistent_content, variable_content, result)
            }
            
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(analysis_report, f, ensure_ascii=False, indent=2)
            
            print(f"  📊 分析報告已生成: {report_file}")
            
        except Exception as e:
            print(f"  ⚠️ 分析報告生成失敗: {e}")
    
    def _generate_improvement_suggestions(self, consistent_content, variable_content, result) -> List[str]:
        """生成改進建議"""
        
        suggestions = []
        
        # 基於統計結果的建議
        if result['cells_kept'] / result['cells_total'] < 0.7:  # 保留比例太低
            suggestions.append("保留內容比例偏低，可能過度清空了固定內容")
        
        if result['cells_kept'] / result['cells_total'] > 0.9:  # 保留比例太高
            suggestions.append("保留內容比例偏高，可能未充分清空變數內容")
        
        # 基於一致性分析的建議
        if len(consistent_content) > 50:
            suggestions.append(f"發現 {len(consistent_content)} 個完全一致的內容，建議檢查是否都已正確保留")
        
        if len(variable_content) > 20:
            suggestions.append(f"發現 {len(variable_content)} 個高變化內容，建議檢查是否都已正確清空")
        
        return suggestions
    
    def _contains_specific_data(self, value_str: str) -> bool:
        """檢查是否包含具體的變數資料（應該清空）"""
        
        import re
        
        # 1. 包含具體日期
        date_patterns = [
            r'\d{4}[-/]\d{1,2}[-/]\d{1,2}',    # 2024-01-01
            r'\d{3}年\d{1,2}月\d{1,2}日',       # 113年1月1日
            r'\d{1,2}/\d{1,2}/\d{4}',          # 1/1/2024
            r'星期[一二三四五六日]',              # 星期幾
        ]
        
        for pattern in date_patterns:
            if re.search(pattern, value_str):
                return True
        
        # 2. 包含具體天氣資料
        weather_patterns = [
            r'上午：.*下午：',                   # 天氣格式
            r'晴天|陰天|雨天|多雲',               # 具體天氣
        ]
        
        for pattern in weather_patterns:
            if re.search(pattern, value_str):
                return True
        
        # 3. 包含具體工程項目編號
        if re.search(r'甲\.壹\.', value_str):
            return True
        
        # 4. 包含具體數據 - 但保留重要數據作為範本示例
        # 只清空明顯的百分比，保留契約金額等重要數據
        if re.search(r'\d+%', value_str):  # 只清空百分比
            return True
        
        # 5. 包含具體工程名稱（變數資料）- 但保留作為範本示例
        # if any(keyword in value_str for keyword in ['海軍', '馬祖', '基地', '指揮部']):
        #     return True
        
        # 6. 明顯的變數描述 - 但排除表格標題
        variable_keywords = ['實際', '目前', '今日', '昨日', '進行']
        # 排除表格標題中的"完成"，如"本日完成數量"、"累計完成數量"
        if any(keyword in value_str for keyword in variable_keywords):
            return True
        
        # 特別處理"完成" - 只有在不是表格標題時才清空
        if '完成' in value_str and not ('數量' in value_str or '項目' in value_str or '內容' in value_str):
            return True
        
        return False
    
    def compare_with_original(self, original_file: str, template_file: str) -> Dict[str, Any]:
        """比對原檔案與範本檔案的差異"""
        
        print(f"🔍 比對原檔案與範本差異")
        
        comparison = {
            'original_file': original_file,
            'template_file': template_file,
            'sheets_compared': 0,
            'differences': [],
            'format_preserved': True
        }
        
        try:
            wb_original = openpyxl.load_workbook(original_file)
            wb_template = openpyxl.load_workbook(template_file)
            
            for sheet_name in wb_original.sheetnames:
                if sheet_name in wb_template.sheetnames:
                    sheet_diff = self._compare_sheets(
                        wb_original[sheet_name], 
                        wb_template[sheet_name], 
                        sheet_name
                    )
                    comparison['differences'].append(sheet_diff)
                    comparison['sheets_compared'] += 1
            
            print(f"  📊 比對完成: {comparison['sheets_compared']} 工作表")
            
            return comparison
            
        except Exception as e:
            error_msg = f"比對失敗: {str(e)}"
            print(f"  ❌ {error_msg}")
            return {'error': error_msg}
    
    def _compare_sheets(self, original_sheet, template_sheet, sheet_name: str) -> Dict[str, Any]:
        """比對單個工作表的差異"""
        
        diff = {
            'sheet_name': sheet_name,
            'content_changes': 0,
            'format_preserved': 0,
            'cells_cleared': [],
            'cells_kept': []
        }
        
        for row in original_sheet.iter_rows():
            for cell in row:
                if cell.value is not None:
                    template_cell = template_sheet[cell.coordinate]
                    
                    # 檢查內容變化
                    if template_cell.value != cell.value:
                        diff['content_changes'] += 1
                        if template_cell.value is None:
                            diff['cells_cleared'].append({
                                'address': cell.coordinate,
                                'original': str(cell.value)[:30]
                            })
                    else:
                        diff['cells_kept'].append({
                            'address': cell.coordinate,
                            'value': str(cell.value)[:30]
                        })
                    
                    # 檢查格式保留（簡化檢查）
                    if (template_cell.font.name == cell.font.name and 
                        template_cell.font.size == cell.font.size):
                        diff['format_preserved'] += 1
        
        return diff

def main():
    """測試監造範本生成器"""
    print("🧪 測試監造報表範本生成器")
    
    generator = SupervisionTemplateGenerator()
    
    # 使用最新的監造報表檔案
    source_file = "file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if os.path.exists(source_file):
        print(f"\\n🏗️ 生成監造範本: {source_file}")
        
        result = generator.generate_supervision_template(
            source_file,
            "templates/supervision_daily_template.xlsx"
        )
        
        if 'error' not in result:
            print(f"✅ 監造範本生成成功!")
            print(f"  📊 清空比例: {result['cells_cleared']}/{result['cells_total']} "
                  f"({result['cells_cleared']/result['cells_total']*100:.1f}%)")
            
            # 顯示監造特徵
            for sheet in result['sheet_details']:
                if sheet['supervision_features']:
                    print(f"  🎯 {sheet['sheet_name']} 監造特徵:")
                    for feature in sheet['supervision_features'][:3]:
                        print(f"    - {feature['keyword']}: {feature['address']}")
            
            # 進行比對
            print(f"\\n🔍 進行原檔案與範本比對...")
            comparison = generator.compare_with_original(source_file, result['output_file'])
            
            if 'error' not in comparison:
                print(f"✅ 比對完成!")
                print(f"  📊 比對工作表: {comparison['sheets_compared']}")
                for diff in comparison['differences'][:2]:
                    print(f"  📄 {diff['sheet_name']}: 清空 {len(diff['cells_cleared'])} 儲存格, 保留 {len(diff['cells_kept'])} 儲存格")
        else:
            print(f"❌ 生成失敗: {result['error']}")
    else:
        print(f"❌ 找不到監造報表檔案: {source_file}")

if __name__ == '__main__':
    main()