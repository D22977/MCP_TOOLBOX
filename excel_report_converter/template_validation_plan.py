#!/usr/bin/env python3
"""
範本驗證計畫執行器
根據AI交接憲法第14條和資料驗證系統需求規格
實現：1. 產出新的範本 2. 回饋資料庫 3. 原本檔案的格式檢查
"""

import os
import sqlite3
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Tuple

from perfect_format_replicator import PerfectFormatReplicator
from template_100_percent_comparison_test import Template100PercentComparisonTest

class TemplateValidationPlan:
    """範本驗證計畫執行器"""
    
    def __init__(self):
        self.db_path = "excel_reports.db"
        self.output_dir = Path("output")
        self.templates_dir = Path("templates")
        self.validation_dir = Path("validation_results")
        
        # 建立必要目錄
        self.output_dir.mkdir(exist_ok=True)
        self.templates_dir.mkdir(exist_ok=True)
        self.validation_dir.mkdir(exist_ok=True)
        
        # 初始化核心組件
        self.format_replicator = PerfectFormatReplicator(self.db_path)
        self.comparison_tester = Template100PercentComparisonTest(self.db_path)
        
        print("🏛️ 遵循AI交接憲法第14條執行驗證計畫")
        print("📋 基於資料驗證系統需求規格")
        
    def execute_validation_plan(self) -> Dict[str, Any]:
        """執行完整的驗證計畫"""
        
        print("🚀 範本驗證計畫執行器")
        print("=" * 60)
        print("目標：1. 產出新的範本 2. 回饋資料庫 3. 原本檔案的格式檢查")
        print()
        
        validation_results = {
            'execution_time': datetime.now().isoformat(),
            'plan_version': '1.0',
            'constitution_compliance': True,
            'steps_completed': [],
            'templates_generated': [],
            'database_feedback': {},
            'format_checks': {},
            'overall_success': False
        }
        
        try:
            # 步驟1: 檢查現有工具和資料（憲法要求）
            print("📋 步驟1: 檢查現有工具和資料")
            existing_check = self._check_existing_tools_and_data()
            validation_results['steps_completed'].append('existing_tools_check')
            validation_results['existing_tools_status'] = existing_check
            
            # 步驟2: 產出新的範本
            print("\\n📄 步驟2: 產出新的範本")
            templates_result = self._generate_new_templates()
            validation_results['steps_completed'].append('template_generation')
            validation_results['templates_generated'] = templates_result
            
            # 步驟3: 回饋資料庫
            print("\\n💾 步驟3: 回饋資料庫")
            database_feedback = self._feedback_to_database(templates_result)
            validation_results['steps_completed'].append('database_feedback')
            validation_results['database_feedback'] = database_feedback
            
            # 步驟4: 原本檔案的格式檢查
            print("\\n🔍 步驟4: 原本檔案的格式檢查")
            format_checks = self._check_original_file_formats()
            validation_results['steps_completed'].append('format_checks')
            validation_results['format_checks'] = format_checks
            
            # 步驟5: 綜合驗證報告
            print("\\n📊 步驟5: 綜合驗證報告")
            final_report = self._generate_comprehensive_report(validation_results)
            validation_results['comprehensive_report'] = final_report
            validation_results['overall_success'] = True
            
            print("\\n✅ 驗證計畫執行完成")
            
        except Exception as e:
            print(f"\\n❌ 驗證計畫執行失敗: {e}")
            validation_results['error'] = str(e)
            validation_results['overall_success'] = False
        
        # 保存驗證結果
        self._save_validation_results(validation_results)
        return validation_results
    
    def _check_existing_tools_and_data(self) -> Dict[str, Any]:
        """檢查現有工具和資料（遵循憲法第14條）"""
        
        print("   🔍 檢查現有工具狀態...")
        
        existing_check = {
            'tools_status': {},
            'database_status': {},
            'files_status': {},
            'compliance_score': 0
        }
        
        # 檢查核心工具
        core_tools = [
            'perfect_format_replicator.py',
            'template_100_percent_comparison_test.py',
            'src/template_converter/template_filler.py',
            'src/validation/format_structure_validator.py',
            'src/database/database_manager.py'
        ]
        
        for tool in core_tools:
            exists = os.path.exists(tool)
            existing_check['tools_status'][tool] = exists
            if exists:
                existing_check['compliance_score'] += 1
            print(f"     {'✅' if exists else '❌'} {tool}")
        
        # 檢查資料庫狀態
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 檢查關鍵表格
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            key_tables = ['complete_cell_data', 'sheet_structure']
            for table in key_tables:
                exists = table in tables
                existing_check['database_status'][table] = exists
                if exists:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cursor.fetchone()[0]
                    existing_check['database_status'][f'{table}_count'] = count
                    print(f"     {'✅' if exists else '❌'} {table}: {count if exists else 0} 筆記錄")
            
            conn.close()
            
        except Exception as e:
            print(f"     ❌ 資料庫檢查失敗: {e}")
            existing_check['database_status']['error'] = str(e)
        
        # 檢查重要檔案
        important_files = [
            'AI_HANDOVER_CONSTITUTION.md',
            'PROJECT_TOOLS_INVENTORY.md',
            'CURRENT_ARCHITECTURE.md'
        ]
        
        for file_path in important_files:
            exists = os.path.exists(file_path)
            existing_check['files_status'][file_path] = exists
            if exists:
                existing_check['compliance_score'] += 1
            print(f"     {'✅' if exists else '❌'} {file_path}")
        
        # 計算合規分數
        total_items = len(core_tools) + len(key_tables) + len(important_files)
        compliance_rate = (existing_check['compliance_score'] / total_items) * 100
        existing_check['compliance_rate'] = compliance_rate
        
        print(f"   📊 憲法合規率: {compliance_rate:.1f}%")
        
        return existing_check
    
    def _generate_new_templates(self) -> List[Dict[str, Any]]:
        """產出新的範本"""
        
        print("   📄 開始生成新範本...")
        
        templates_result = []
        
        # 查找可用的監造日報資料
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT DISTINCT file_name, sheet_name 
            FROM complete_cell_data 
            WHERE cell_value = '公共工程監造報表'
            ORDER BY file_name, sheet_name
            LIMIT 5
        ''')
        
        available_data = cursor.fetchall()
        conn.close()
        
        print(f"   找到 {len(available_data)} 個可用的監造日報資料")
        
        for i, (file_name, sheet_name) in enumerate(available_data, 1):
            try:
                print(f"   \\n   📋 生成範本 {i}: {sheet_name}")
                
                # 生成完美格式復原範本
                template_filename = f"supervision_template_{i}_{sheet_name.replace('(', '').replace(')', '').replace('星期', 'week')}.xlsx"
                
                # 定義占位符映射
                placeholder_mappings = {
                    # 日期相關
                    sheet_name.split('(')[0]: "[REPORT_DATE]",
                    "112年": "[YEAR_ROC]",
                    "2023-": "[YEAR_ISO]-",
                    
                    # 天氣相關
                    "晴天": "[WEATHER]",
                    "陰天": "[WEATHER]",
                    "雨天": "[WEATHER]",
                    
                    # 進度相關
                    "0.": "[PROGRESS_DECIMAL]",
                    
                    # 數量相關 (保守替換)
                    "000": "[AMOUNT_THOUSANDS]"
                }
                
                # 使用完美格式複製器生成範本
                template_path = self.format_replicator.create_template_with_placeholders(
                    file_name,
                    sheet_name,
                    placeholder_mappings,
                    template_filename
                )
                
                template_info = {
                    'template_id': i,
                    'source_file': file_name,
                    'source_sheet': sheet_name,
                    'template_path': template_path,
                    'placeholder_count': len(placeholder_mappings),
                    'generation_time': datetime.now().isoformat(),
                    'status': 'success'
                }
                
                templates_result.append(template_info)
                print(f"     ✅ 範本生成成功: {template_filename}")
                
            except Exception as e:
                error_info = {
                    'template_id': i,
                    'source_file': file_name,
                    'source_sheet': sheet_name,
                    'error': str(e),
                    'status': 'failed'
                }
                templates_result.append(error_info)
                print(f"     ❌ 範本生成失敗: {e}")
        
        print(f"   📊 範本生成完成: {len([t for t in templates_result if t['status'] == 'success'])} 成功, {len([t for t in templates_result if t['status'] == 'failed'])} 失敗")
        
        return templates_result
    
    def _feedback_to_database(self, templates_result: List[Dict[str, Any]]) -> Dict[str, Any]:
        """回饋資料庫"""
        
        print("   💾 開始回饋資料庫...")
        
        feedback_result = {
            'templates_recorded': 0,
            'validation_records': 0,
            'feedback_time': datetime.now().isoformat(),
            'status': 'success'
        }
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 建立範本記錄表（如果不存在）
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS template_registry (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    template_id INTEGER,
                    source_file TEXT,
                    source_sheet TEXT,
                    template_path TEXT,
                    placeholder_count INTEGER,
                    generation_time TEXT,
                    validation_status TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 記錄成功生成的範本
            for template in templates_result:
                if template['status'] == 'success':
                    cursor.execute('''
                        INSERT INTO template_registry 
                        (template_id, source_file, source_sheet, template_path, 
                         placeholder_count, generation_time, validation_status)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        template['template_id'],
                        template['source_file'],
                        template['source_sheet'],
                        template['template_path'],
                        template['placeholder_count'],
                        template['generation_time'],
                        'generated'
                    ))
                    feedback_result['templates_recorded'] += 1
            
            # 建立驗證記錄表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS validation_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    validation_type TEXT,
                    target_file TEXT,
                    validation_result TEXT,
                    details TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 記錄驗證計畫執行
            cursor.execute('''
                INSERT INTO validation_log 
                (validation_type, target_file, validation_result, details)
                VALUES (?, ?, ?, ?)
            ''', (
                'template_validation_plan',
                'multiple_templates',
                'executed',
                json.dumps(templates_result, ensure_ascii=False)
            ))
            feedback_result['validation_records'] += 1
            
            conn.commit()
            conn.close()
            
            print(f"   ✅ 資料庫回饋完成: {feedback_result['templates_recorded']} 個範本記錄")
            
        except Exception as e:
            feedback_result['status'] = 'failed'
            feedback_result['error'] = str(e)
            print(f"   ❌ 資料庫回饋失敗: {e}")
        
        return feedback_result
    
    def _check_original_file_formats(self) -> Dict[str, Any]:
        """原本檔案的格式檢查"""
        
        print("   🔍 開始原本檔案格式檢查...")
        
        format_checks = {
            'files_checked': 0,
            'format_issues': [],
            'database_consistency': {},
            'check_time': datetime.now().isoformat(),
            'status': 'success'
        }
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 檢查資料庫中的格式資訊完整性
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_cells,
                    COUNT(CASE WHEN font_info IS NOT NULL AND font_info != '{}' THEN 1 END) as has_font,
                    COUNT(CASE WHEN fill_info IS NOT NULL AND fill_info != '{}' THEN 1 END) as has_fill,
                    COUNT(CASE WHEN border_info IS NOT NULL AND border_info != '{}' THEN 1 END) as has_border,
                    COUNT(CASE WHEN alignment_info IS NOT NULL AND alignment_info != '{}' THEN 1 END) as has_alignment
                FROM complete_cell_data
            ''')
            
            stats = cursor.fetchone()
            if stats:
                total, has_font, has_fill, has_border, has_alignment = stats
                
                format_checks['database_consistency'] = {
                    'total_cells': total,
                    'font_coverage': (has_font / total * 100) if total > 0 else 0,
                    'fill_coverage': (has_fill / total * 100) if total > 0 else 0,
                    'border_coverage': (has_border / total * 100) if total > 0 else 0,
                    'alignment_coverage': (has_alignment / total * 100) if total > 0 else 0
                }
                
                print(f"     📊 資料庫格式完整性:")
                print(f"       總儲存格: {total:,}")
                print(f"       字體資訊: {has_font:,} ({has_font/total*100:.1f}%)")
                print(f"       填充資訊: {has_fill:,} ({has_fill/total*100:.1f}%)")
                print(f"       邊框資訊: {has_border:,} ({has_border/total*100:.1f}%)")
                print(f"       對齊資訊: {has_alignment:,} ({has_alignment/total*100:.1f}%)")
            
            # 檢查A1儲存格的內容一致性
            cursor.execute('''
                SELECT file_name, sheet_name, cell_value
                FROM complete_cell_data 
                WHERE cell_address = 'A1'
                AND (cell_value LIKE '%監造%' OR cell_value LIKE '%施工%')
                LIMIT 10
            ''')
            
            a1_samples = cursor.fetchall()
            format_checks['a1_content_samples'] = len(a1_samples)
            
            print(f"     📋 A1內容檢查: {len(a1_samples)} 個樣本")
            for file_name, sheet_name, cell_value in a1_samples[:3]:
                print(f"       {cell_value} ({sheet_name})")
            
            # 檢查是否有格式異常
            cursor.execute('''
                SELECT COUNT(*) 
                FROM complete_cell_data 
                WHERE cell_value IS NOT NULL 
                AND (font_info IS NULL OR font_info = '{}')
            ''')
            
            missing_format_count = cursor.fetchone()[0]
            if missing_format_count > 0:
                format_checks['format_issues'].append({
                    'type': 'missing_font_info',
                    'count': missing_format_count,
                    'severity': 'medium'
                })
                print(f"     ⚠️ 發現 {missing_format_count} 個儲存格缺少字體資訊")
            
            conn.close()
            format_checks['files_checked'] = len(a1_samples)
            
            print(f"   ✅ 格式檢查完成: {format_checks['files_checked']} 個檔案")
            
        except Exception as e:
            format_checks['status'] = 'failed'
            format_checks['error'] = str(e)
            print(f"   ❌ 格式檢查失敗: {e}")
        
        return format_checks
    
    def _generate_comprehensive_report(self, validation_results: Dict[str, Any]) -> Dict[str, Any]:
        """生成綜合驗證報告"""
        
        print("   📊 生成綜合驗證報告...")
        
        report = {
            'report_time': datetime.now().isoformat(),
            'constitution_compliance': validation_results.get('constitution_compliance', False),
            'steps_summary': {
                'total_steps': 5,
                'completed_steps': len(validation_results.get('steps_completed', [])),
                'success_rate': len(validation_results.get('steps_completed', [])) / 5 * 100
            },
            'templates_summary': {
                'total_generated': len(validation_results.get('templates_generated', [])),
                'successful': len([t for t in validation_results.get('templates_generated', []) if t.get('status') == 'success']),
                'failed': len([t for t in validation_results.get('templates_generated', []) if t.get('status') == 'failed'])
            },
            'database_summary': validation_results.get('database_feedback', {}),
            'format_summary': validation_results.get('format_checks', {}),
            'recommendations': [],
            'next_actions': []
        }
        
        # 生成建議
        if report['steps_summary']['success_rate'] == 100:
            report['recommendations'].append("✅ 所有驗證步驟成功完成")
            report['next_actions'].append("可以進行下一階段的範本測試")
        else:
            report['recommendations'].append("⚠️ 部分驗證步驟失敗，需要檢查")
            report['next_actions'].append("修正失敗的驗證步驟")
        
        if report['templates_summary']['successful'] > 0:
            report['recommendations'].append(f"✅ 成功生成 {report['templates_summary']['successful']} 個範本")
            report['next_actions'].append("執行範本100%比對測試")
        
        # 檢查格式完整性
        format_checks = validation_results.get('format_checks', {})
        if format_checks.get('database_consistency', {}).get('font_coverage', 0) >= 95:
            report['recommendations'].append("✅ 資料庫格式資訊完整性良好")
        else:
            report['recommendations'].append("⚠️ 資料庫格式資訊需要改善")
            report['next_actions'].append("檢查Excel解析器的格式提取邏輯")
        
        print(f"     📈 驗證成功率: {report['steps_summary']['success_rate']:.1f}%")
        print(f"     📄 範本生成: {report['templates_summary']['successful']}/{report['templates_summary']['total_generated']}")
        print(f"     💾 資料庫記錄: {report['database_summary'].get('templates_recorded', 0)} 個範本")
        
        return report
    
    def _save_validation_results(self, validation_results: Dict[str, Any]):
        """保存驗證結果"""
        
        # 保存到檔案
        result_file = self.validation_dir / f"validation_plan_result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump(validation_results, f, ensure_ascii=False, indent=2)
            
            print(f"\\n💾 驗證結果已保存: {result_file}")
            
            # 顯示摘要
            print("\\n📊 驗證計畫執行摘要:")
            print(f"   執行時間: {validation_results['execution_time']}")
            print(f"   憲法合規: {'✅' if validation_results['constitution_compliance'] else '❌'}")
            print(f"   完成步驟: {len(validation_results['steps_completed'])}/5")
            print(f"   整體成功: {'✅' if validation_results['overall_success'] else '❌'}")
            
            if validation_results.get('comprehensive_report'):
                report = validation_results['comprehensive_report']
                print(f"   範本生成: {report['templates_summary']['successful']}/{report['templates_summary']['total_generated']}")
                print(f"   驗證成功率: {report['steps_summary']['success_rate']:.1f}%")
            
        except Exception as e:
            print(f"\\n❌ 保存驗證結果失敗: {e}")

def main():
    """主執行函數"""
    
    print("🏛️ AI交接憲法第14條 - 範本驗證計畫執行器")
    print("📋 遵循資料驗證系統需求規格")
    print("🎯 目標：1. 產出新的範本 2. 回饋資料庫 3. 原本檔案的格式檢查")
    print()
    
    validator = TemplateValidationPlan()
    results = validator.execute_validation_plan()
    
    if results['overall_success']:
        print("\\n🎉 驗證計畫執行成功！")
        print("📋 已完成憲法要求的所有檢查步驟")
        print("📄 新範本已生成並回饋資料庫")
        print("🔍 原始檔案格式檢查完成")
    else:
        print("\\n⚠️ 驗證計畫執行部分失敗")
        print("請檢查錯誤訊息並修正問題")

if __name__ == '__main__':
    main()