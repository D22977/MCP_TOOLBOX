#!/usr/bin/env python3
"""
範本資料庫比較驗證器
比較用戶提供的正確範本與從資料庫生成的範本
找出資料庫填入邏輯的問題
"""

import openpyxl
import sqlite3
import json
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

class TemplateDatabaseComparisonValidator:
    """範本資料庫比較驗證器"""
    
    def __init__(self):
        self.db_path = "excel_report_converter/excel_reports.db"
        self.output_dir = Path("excel_report_converter/output")
        self.output_dir.mkdir(exist_ok=True)
        
        # 用戶提供的正確範本
        self.correct_templates = {
            'best_template': self.output_dir / "監造最佳單一範本.xlsx",
            'snapshot_template': self.output_dir / "監造快照單一範本.xlsx"
        }
        
        # 我生成的範本
        self.generated_templates = {}
        
    def compare_all_templates(self):
        """比較所有範本，找出問題"""
        
        print("🔍 範本資料庫比較驗證")
        print("找出我的資料庫填入邏輯問題")
        print("=" * 60)
        
        # 1. 載入用戶的正確範本
        correct_data = self._load_correct_templates()
        
        # 2. 從資料庫重建範本
        database_data = self._rebuild_templates_from_database()
        
        # 3. 詳細比較分析
        comparison_results = self._detailed_comparison_analysis(correct_data, database_data)
        
        # 4. 找出我的邏輯問題
        logic_problems = self._identify_logic_problems(comparison_results)
        
        # 5. 生成修正建議
        fix_suggestions = self._generate_fix_suggestions(logic_problems)
        
        # 6. 輸出詳細報告
        self._generate_detailed_report({
            'correct_data': correct_data,
            'database_data': database_data,
            'comparison_results': comparison_results,
            'logic_problems': logic_problems,
            'fix_suggestions': fix_suggestions
        })
        
        return fix_suggestions
    
    def _load_correct_templates(self) -> Dict[str, Any]:
        """載入用戶提供的正確範本"""
        
        print("📋 載入用戶提供的正確範本...")
        
        correct_data = {}
        
        for template_name, template_path in self.correct_templates.items():
            if template_path.exists():
                print(f"  📄 載入 {template_name}: {template_path.name}")
                
                try:
                    wb = openpyxl.load_workbook(template_path)
                    ws = wb.active
                    
                    template_data = {
                        'filename': template_path.name,
                        'cells': {},
                        'merged_cells': [],
                        'formatting': {},
                        'structure': {
                            'max_row': ws.max_row,
                            'max_column': ws.max_column
                        }
                    }
                    
                    # 讀取所有儲存格內容
                    for row in ws.iter_rows():
                        for cell in row:
                            if cell.value is not None:
                                template_data['cells'][cell.coordinate] = {
                                    'value': cell.value,
                                    'data_type': cell.data_type,
                                    'font': {
                                        'name': cell.font.name,
                                        'size': cell.font.size,
                                        'bold': cell.font.bold
                                    },
                                    'alignment': {
                                        'horizontal': cell.alignment.horizontal,
                                        'vertical': cell.alignment.vertical,
                                        'wrap_text': cell.alignment.wrap_text
                                    }
                                }
                    
                    # 讀取合併儲存格
                    template_data['merged_cells'] = [str(merged_range) for merged_range in ws.merged_cells.ranges]
                    
                    correct_data[template_name] = template_data
                    print(f"    ✅ 載入完成: {len(template_data['cells'])} 個儲存格")
                    
                    wb.close()
                    
                except Exception as e:
                    print(f"    ❌ 載入失敗: {e}")
            else:
                print(f"  ❌ 範本不存在: {template_path}")
        
        return correct_data
    
    def _rebuild_templates_from_database(self) -> Dict[str, Any]:
        """從資料庫重建範本（模擬我的邏輯）"""
        
        print("🔧 從資料庫重建範本（模擬我的邏輯）...")
        
        database_data = {}
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 1. 重建最佳範本（基於2024-02-10）
            best_template = self._rebuild_best_template_from_db(cursor)
            if best_template:
                database_data['best_template'] = best_template
                print(f"  ✅ 重建最佳範本: {len(best_template['cells'])} 個儲存格")
            
            # 2. 重建快照範本（基於2024-02-01）
            snapshot_template = self._rebuild_snapshot_template_from_db(cursor)
            if snapshot_template:
                database_data['snapshot_template'] = snapshot_template
                print(f"  ✅ 重建快照範本: {len(snapshot_template['cells'])} 個儲存格")
            
            conn.close()
            
        except Exception as e:
            print(f"  ❌ 從資料庫重建失敗: {e}")
        
        return database_data
    
    def _rebuild_best_template_from_db(self, cursor) -> Optional[Dict[str, Any]]:
        """從資料庫重建最佳範本（基於2024-02-10）"""
        
        print("    📊 重建最佳範本（基於2024-02-10）...")
        
        try:
            # 查詢2024-02-10的監造資料
            cursor.execute("""
                SELECT cell_address, cell_value
                FROM complete_cell_data 
                WHERE sheet_name = '2024-02-10(星期六)'
                AND file_name LIKE '%(i)%'
                AND cell_value IS NOT NULL
                AND cell_value != ''
                ORDER BY cell_address
            """)
            
            rows = cursor.fetchall()
            
            if not rows:
                print("      ❌ 找不到2024-02-10的監造資料")
                return None
            
            template_data = {
                'source': '2024-02-10 監造資料',
                'cells': {},
                'generation_logic': 'direct_database_copy',
                'issues': []
            }
            
            for cell_address, cell_value in rows:
                template_data['cells'][cell_address] = {
                    'value': cell_value,
                    'source': 'database_direct'
                }
                
                # 檢查是否是動態內容被錯誤固化
                if self._is_dynamic_content_wrongly_fixed(cell_address, cell_value):
                    template_data['issues'].append({
                        'cell': cell_address,
                        'issue': 'dynamic_content_fixed',
                        'value': cell_value,
                        'should_be': 'placeholder_or_empty'
                    })
            
            print(f"      📋 重建完成: {len(template_data['cells'])} 個儲存格")
            print(f"      ⚠️ 發現問題: {len(template_data['issues'])} 個")
            
            return template_data
            
        except Exception as e:
            print(f"      ❌ 重建最佳範本失敗: {e}")
            return None
    
    def _rebuild_snapshot_template_from_db(self, cursor) -> Optional[Dict[str, Any]]:
        """從資料庫重建快照範本（基於2024-02-01）"""
        
        print("    📸 重建快照範本（基於2024-02-01）...")
        
        try:
            # 查詢2024-02-01的監造資料
            cursor.execute("""
                SELECT cell_address, cell_value
                FROM complete_cell_data 
                WHERE sheet_name = '2024-02-01(星期四)'
                AND file_name LIKE '%(i)%'
                AND cell_value IS NOT NULL
                AND cell_value != ''
                ORDER BY cell_address
            """)
            
            rows = cursor.fetchall()
            
            template_data = {
                'source': '2024-02-01 監造資料（快照日期）',
                'cells': {},
                'generation_logic': 'snapshot_date_copy',
                'issues': [],
                'snapshot_problems': []
            }
            
            # 檢查快照日期的特殊問題
            expected_cells = ['A10', 'A13', 'A17', 'A25']
            found_cells = []
            
            for cell_address, cell_value in rows:
                template_data['cells'][cell_address] = {
                    'value': cell_value,
                    'source': 'database_snapshot'
                }
                found_cells.append(cell_address)
                
                # 檢查動態內容問題
                if self._is_dynamic_content_wrongly_fixed(cell_address, cell_value):
                    template_data['issues'].append({
                        'cell': cell_address,
                        'issue': 'dynamic_content_fixed',
                        'value': cell_value,
                        'should_be': 'placeholder_or_empty'
                    })
            
            # 檢查快照日期缺失的關鍵欄位
            for expected_cell in expected_cells:
                if expected_cell not in found_cells:
                    template_data['snapshot_problems'].append({
                        'cell': expected_cell,
                        'issue': 'missing_in_snapshot',
                        'description': f'快照日期{expected_cell}缺失，可能導致範本不完整'
                    })
            
            print(f"      📋 重建完成: {len(template_data['cells'])} 個儲存格")
            print(f"      ⚠️ 發現問題: {len(template_data['issues'])} 個")
            print(f"      📸 快照問題: {len(template_data['snapshot_problems'])} 個")
            
            return template_data
            
        except Exception as e:
            print(f"      ❌ 重建快照範本失敗: {e}")
            return None
    
    def _is_dynamic_content_wrongly_fixed(self, cell_address: str, cell_value: str) -> bool:
        """檢查是否是動態內容被錯誤固化"""
        
        # 定義應該是動態的儲存格
        dynamic_cells = ['A10', 'A11', 'G3', 'B3', 'H10', 'I10']
        
        if cell_address in dynamic_cells:
            # 檢查是否包含特定日期或數據
            if any(keyword in str(cell_value) for keyword in ['2024', '02', '10', '01', '星期']):
                return True
            
            # 檢查是否是具體的數值
            if cell_address in ['H10', 'I10'] and str(cell_value).replace('.', '').isdigit():
                return True
        
        return False
    
    def _detailed_comparison_analysis(self, correct_data: Dict, database_data: Dict) -> Dict[str, Any]:
        """詳細比較分析"""
        
        print("🔍 詳細比較分析...")
        
        comparison_results = {}
        
        for template_type in ['best_template', 'snapshot_template']:
            if template_type in correct_data and template_type in database_data:
                print(f"  📊 比較 {template_type}...")
                
                correct = correct_data[template_type]
                database = database_data[template_type]
                
                comparison = self._compare_single_template(correct, database, template_type)
                comparison_results[template_type] = comparison
                
                print(f"    ✅ 相同儲存格: {len(comparison['exact_matches'])}")
                print(f"    🔄 值不同: {len(comparison['value_differences'])}")
                print(f"    ➕ 正確範本獨有: {len(comparison['correct_only'])}")
                print(f"    ➖ 資料庫範本獨有: {len(comparison['database_only'])}")
        
        return comparison_results
    
    def _compare_single_template(self, correct: Dict, database: Dict, template_type: str) -> Dict[str, Any]:
        """比較單一範本"""
        
        comparison = {
            'template_type': template_type,
            'exact_matches': [],
            'value_differences': [],
            'correct_only': [],
            'database_only': [],
            'format_differences': [],
            'critical_issues': []
        }
        
        correct_cells = correct.get('cells', {})
        database_cells = database.get('cells', {})
        
        all_cells = set(correct_cells.keys()) | set(database_cells.keys())
        
        for cell in sorted(all_cells):
            correct_info = correct_cells.get(cell)
            database_info = database_cells.get(cell)
            
            if correct_info and database_info:
                correct_value = correct_info['value']
                database_value = database_info['value']
                
                if correct_value == database_value:
                    comparison['exact_matches'].append({
                        'cell': cell,
                        'value': correct_value
                    })
                else:
                    difference = {
                        'cell': cell,
                        'correct_value': correct_value,
                        'database_value': database_value,
                        'issue_type': self._classify_difference(cell, correct_value, database_value)
                    }
                    comparison['value_differences'].append(difference)
                    
                    # 檢查是否是關鍵問題
                    if self._is_critical_difference(cell, correct_value, database_value):
                        comparison['critical_issues'].append(difference)
            
            elif correct_info and not database_info:
                comparison['correct_only'].append({
                    'cell': cell,
                    'value': correct_info['value'],
                    'importance': self._assess_cell_importance(cell, correct_info['value'])
                })
            
            elif database_info and not correct_info:
                comparison['database_only'].append({
                    'cell': cell,
                    'value': database_info['value'],
                    'issue': 'should_not_exist_in_template'
                })
        
        return comparison
    
    def _classify_difference(self, cell: str, correct_value: str, database_value: str) -> str:
        """分類差異類型"""
        
        # 動態內容被固化
        if cell in ['A10', 'A11', 'G3', 'B3'] and '2024' in str(database_value):
            return 'dynamic_content_fixed'
        
        # 格式差異
        if len(str(correct_value)) != len(str(database_value)):
            return 'format_difference'
        
        # 內容差異
        if str(correct_value).replace(' ', '') == str(database_value).replace(' ', ''):
            return 'whitespace_difference'
        
        return 'content_difference'
    
    def _is_critical_difference(self, cell: str, correct_value: str, database_value: str) -> bool:
        """判斷是否是關鍵差異"""
        
        # A10應該為空但有值
        if cell == 'A10' and correct_value is None and database_value is not None:
            return True
        
        # 日期欄位被固化
        if cell == 'G3' and '2024' in str(database_value) and '___' in str(correct_value):
            return True
        
        # 標題欄位不一致
        if cell in ['A1', 'A13', 'A17', 'A25'] and correct_value != database_value:
            return True
        
        return False
    
    def _assess_cell_importance(self, cell: str, value: str) -> str:
        """評估儲存格重要性"""
        
        if cell in ['A1', 'A13', 'A17', 'A25']:
            return 'critical'
        elif cell in ['A10', 'G3', 'B3']:
            return 'high'
        else:
            return 'medium'
    
    def _identify_logic_problems(self, comparison_results: Dict) -> List[Dict[str, Any]]:
        """識別我的邏輯問題"""
        
        print("🔧 識別邏輯問題...")
        
        logic_problems = []
        
        for template_type, comparison in comparison_results.items():
            print(f"  📊 分析 {template_type} 的邏輯問題...")
            
            # 問題1: 動態內容被固化
            dynamic_fixed_issues = [
                diff for diff in comparison['value_differences']
                if diff['issue_type'] == 'dynamic_content_fixed'
            ]
            
            if dynamic_fixed_issues:
                logic_problems.append({
                    'problem_type': 'dynamic_content_fixed',
                    'template': template_type,
                    'description': '動態內容被錯誤固化到範本中',
                    'affected_cells': [issue['cell'] for issue in dynamic_fixed_issues],
                    'severity': 'high',
                    'examples': dynamic_fixed_issues[:3]
                })
                print(f"    ❌ 動態內容固化問題: {len(dynamic_fixed_issues)} 個儲存格")
            
            # 問題2: 關鍵儲存格缺失
            critical_missing = [
                item for item in comparison['correct_only']
                if item['importance'] == 'critical'
            ]
            
            if critical_missing:
                logic_problems.append({
                    'problem_type': 'critical_cells_missing',
                    'template': template_type,
                    'description': '關鍵儲存格在資料庫範本中缺失',
                    'affected_cells': [item['cell'] for item in critical_missing],
                    'severity': 'critical',
                    'examples': critical_missing
                })
                print(f"    ❌ 關鍵儲存格缺失: {len(critical_missing)} 個")
            
            # 問題3: 不應存在的儲存格
            should_not_exist = comparison['database_only']
            
            if should_not_exist:
                logic_problems.append({
                    'problem_type': 'unnecessary_cells',
                    'template': template_type,
                    'description': '範本中包含不應存在的儲存格',
                    'affected_cells': [item['cell'] for item in should_not_exist],
                    'severity': 'medium',
                    'examples': should_not_exist[:3]
                })
                print(f"    ⚠️ 不必要儲存格: {len(should_not_exist)} 個")
        
        print(f"  📋 總共發現 {len(logic_problems)} 類邏輯問題")
        
        return logic_problems
    
    def _generate_fix_suggestions(self, logic_problems: List[Dict]) -> List[Dict[str, Any]]:
        """生成修正建議"""
        
        print("💡 生成修正建議...")
        
        fix_suggestions = []
        
        for problem in logic_problems:
            if problem['problem_type'] == 'dynamic_content_fixed':
                fix_suggestions.append({
                    'issue': problem['description'],
                    'priority': 'high',
                    'solution': '修改範本生成邏輯，動態儲存格應設為空或占位符',
                    'affected_cells': problem['affected_cells'],
                    'code_changes': [
                        '在範本生成時檢查儲存格是否為動態內容',
                        '動態儲存格設為None或占位符如"___年__月__日"',
                        '避免直接複製特定日期的資料到範本'
                    ],
                    'test_method': '檢查A10是否為空，G3是否為占位符格式'
                })
            
            elif problem['problem_type'] == 'critical_cells_missing':
                fix_suggestions.append({
                    'issue': problem['description'],
                    'priority': 'critical',
                    'solution': '補充缺失的關鍵儲存格到範本中',
                    'affected_cells': problem['affected_cells'],
                    'code_changes': [
                        '檢查用戶正確範本中的所有儲存格',
                        '確保關鍵儲存格都被包含在生成邏輯中',
                        '使用多個日期的資料來補全缺失欄位'
                    ],
                    'test_method': '比較生成範本與正確範本的儲存格數量'
                })
            
            elif problem['problem_type'] == 'unnecessary_cells':
                fix_suggestions.append({
                    'issue': problem['description'],
                    'priority': 'medium',
                    'solution': '移除範本中不必要的儲存格',
                    'affected_cells': problem['affected_cells'],
                    'code_changes': [
                        '建立範本儲存格白名單',
                        '只包含用戶正確範本中存在的儲存格',
                        '過濾掉臨時或測試用的儲存格'
                    ],
                    'test_method': '確保生成範本不包含多餘儲存格'
                })
        
        print(f"  💡 生成了 {len(fix_suggestions)} 個修正建議")
        
        return fix_suggestions
    
    def _generate_detailed_report(self, analysis_data: Dict):
        """生成詳細報告"""
        
        print("📋 生成詳細報告...")
        
        report_file = self.output_dir / f"template_database_comparison_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        # 準備報告資料
        report_data = {
            'analysis_time': datetime.now().isoformat(),
            'summary': {
                'total_templates_compared': len(analysis_data['comparison_results']),
                'total_logic_problems': len(analysis_data['logic_problems']),
                'total_fix_suggestions': len(analysis_data['fix_suggestions'])
            },
            'template_analysis': {},
            'logic_problems': analysis_data['logic_problems'],
            'fix_suggestions': analysis_data['fix_suggestions'],
            'recommendations': []
        }
        
        # 分析每個範本
        for template_type, comparison in analysis_data['comparison_results'].items():
            report_data['template_analysis'][template_type] = {
                'exact_matches': len(comparison['exact_matches']),
                'value_differences': len(comparison['value_differences']),
                'correct_only': len(comparison['correct_only']),
                'database_only': len(comparison['database_only']),
                'critical_issues': len(comparison['critical_issues']),
                'accuracy_rate': len(comparison['exact_matches']) / (
                    len(comparison['exact_matches']) + len(comparison['value_differences']) + 
                    len(comparison['correct_only']) + len(comparison['database_only'])
                ) * 100 if (len(comparison['exact_matches']) + len(comparison['value_differences']) + 
                           len(comparison['correct_only']) + len(comparison['database_only'])) > 0 else 0
            }
        
        # 生成建議
        report_data['recommendations'] = [
            "立即修正動態內容固化問題，這是最嚴重的邏輯錯誤",
            "補充缺失的關鍵儲存格，確保範本完整性",
            "建立範本生成的標準流程，避免重複問題",
            "使用用戶正確範本作為標準，而非資料庫特定日期",
            "實施範本生成後的自動驗證機制"
        ]
        
        # 儲存報告
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2, default=str)
        
        print(f"  📄 詳細報告已儲存: {report_file.name}")
        
        # 顯示摘要
        print(f"\n📊 分析摘要:")
        for template_type, analysis in report_data['template_analysis'].items():
            print(f"  {template_type}:")
            print(f"    準確率: {analysis['accuracy_rate']:.1f}%")
            print(f"    關鍵問題: {analysis['critical_issues']} 個")
        
        print(f"\n🔧 主要問題:")
        for i, problem in enumerate(analysis_data['logic_problems'], 1):
            print(f"  {i}. {problem['description']} ({problem['severity']})")
        
        print(f"\n💡 修正建議:")
        for i, suggestion in enumerate(analysis_data['fix_suggestions'], 1):
            print(f"  {i}. {suggestion['solution']} ({suggestion['priority']})")

def main():
    """主函數"""
    
    print("🔍 範本資料庫比較驗證系統")
    print("=" * 60)
    
    validator = TemplateDatabaseComparisonValidator()
    fix_suggestions = validator.compare_all_templates()
    
    print(f"\n🎯 分析完成！")
    if fix_suggestions:
        print(f"發現 {len(fix_suggestions)} 個需要修正的問題")
        print(f"請根據修正建議改進範本生成邏輯")
    else:
        print(f"沒有發現明顯問題，範本生成邏輯基本正確")

if __name__ == '__main__':
    main()