#!/usr/bin/env python3
"""
增強版 Excel 解析器測試系統
使用 MCP 工具協助測試和驗證
"""

import os
import json
import sys
from datetime import datetime
from typing import Dict, List, Any

# 添加專案路徑
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from input_layer.enhanced_excel_parser import EnhancedExcelParser


class EnhancedParserTestSystem:
    """增強版解析器測試系統"""
    
    def __init__(self):
        self.parser = EnhancedExcelParser()
        self.test_results = []
        self.test_session_id = f"test_{int(datetime.now().timestamp())}"
        
        print(f"🧪 Enhanced Excel Parser Test System")
        print(f"📋 Test Session ID: {self.test_session_id}")
        print("=" * 50)
    
    def run_comprehensive_tests(self) -> Dict[str, Any]:
        """執行全面測試"""
        print("🚀 Starting Comprehensive Parser Tests...")
        
        # 測試案例
        test_cases = [
            {
                'name': 'daily_report_parsing',
                'description': '測試日報表解析功能',
                'test_func': self.test_daily_report_parsing
            },
            {
                'name': 'weekly_report_parsing',
                'description': '測試週報表解析功能',
                'test_func': self.test_weekly_report_parsing
            },
            {
                'name': 'monthly_report_parsing',
                'description': '測試月報表解析功能',
                'test_func': self.test_monthly_report_parsing
            },
            {
                'name': 'field_extraction_accuracy',
                'description': '測試關鍵欄位擷取準確性',
                'test_func': self.test_field_extraction_accuracy
            },
            {
                'name': 'contract_calculation',
                'description': '測試契約版本計算',
                'test_func': self.test_contract_calculation
            },
            {
                'name': 'format_analysis',
                'description': '測試格式分析功能',
                'test_func': self.test_format_analysis
            },
            {
                'name': 'quality_scoring',
                'description': '測試品質評分系統',
                'test_func': self.test_quality_scoring
            },
            {
                'name': 'error_handling',
                'description': '測試錯誤處理機制',
                'test_func': self.test_error_handling
            }
        ]
        
        # 執行測試
        for test_case in test_cases:
            print(f"\n🔍 Running Test: {test_case['name']}")
            print(f"📝 Description: {test_case['description']}")
            
            try:
                result = test_case['test_func']()
                result['test_name'] = test_case['name']
                result['test_description'] = test_case['description']
                result['status'] = 'passed' if result.get('success', False) else 'failed'
                
                self.test_results.append(result)
                
                if result['status'] == 'passed':
                    print(f"✅ Test Passed: {result.get('message', 'Success')}")
                else:
                    print(f"❌ Test Failed: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                error_result = {
                    'test_name': test_case['name'],
                    'test_description': test_case['description'],
                    'status': 'error',
                    'success': False,
                    'error': str(e),
                    'execution_time_ms': 0
                }
                self.test_results.append(error_result)
                print(f"💥 Test Error: {str(e)}")
        
        # 生成測試報告
        test_report = self.generate_test_report()
        
        return test_report
    
    def test_daily_report_parsing(self) -> Dict[str, Any]:
        """測試日報表解析"""
        start_time = datetime.now()
        
        # 模擬日報表檔案名稱
        test_filename = "project_daily_write.xlsx"
        
        # 測試報表類型識別
        report_type = self.parser._identify_report_type(test_filename)
        
        success = report_type == 'daily'
        
        return {
            'success': success,
            'message': f'Daily report type identified correctly: {report_type}' if success else f'Expected daily, got {report_type}',
            'execution_time_ms': int((datetime.now() - start_time).total_seconds() * 1000),
            'details': {
                'filename': test_filename,
                'identified_type': report_type,
                'expected_type': 'daily'
            }
        }
    
    def test_weekly_report_parsing(self) -> Dict[str, Any]:
        """測試週報表解析"""
        start_time = datetime.now()
        
        test_filename = "工程週報表_2024_W05.xlsx"
        report_type = self.parser._identify_report_type(test_filename)
        
        success = report_type == 'weekly'
        
        return {
            'success': success,
            'message': f'Weekly report type identified correctly: {report_type}' if success else f'Expected weekly, got {report_type}',
            'execution_time_ms': int((datetime.now() - start_time).total_seconds() * 1000),
            'details': {
                'filename': test_filename,
                'identified_type': report_type,
                'expected_type': 'weekly'
            }
        }
    
    def test_monthly_report_parsing(self) -> Dict[str, Any]:
        """測試月報表解析"""
        start_time = datetime.now()
        
        test_filename = "月度工程報告_2024_01.xlsx"
        report_type = self.parser._identify_report_type(test_filename)
        
        success = report_type == 'monthly'
        
        return {
            'success': success,
            'message': f'Monthly report type identified correctly: {report_type}' if success else f'Expected monthly, got {report_type}',
            'execution_time_ms': int((datetime.now() - start_time).total_seconds() * 1000),
            'details': {
                'filename': test_filename,
                'identified_type': report_type,
                'expected_type': 'monthly'
            }
        }
    
    def test_field_extraction_accuracy(self) -> Dict[str, Any]:
        """測試關鍵欄位擷取準確性"""
        start_time = datetime.now()
        
        # 模擬儲存格資料
        mock_cell_data = {
            'A1': {'value': '填報日期', 'row': 1, 'column': 1},
            'B1': {'value': '2024-01-15', 'row': 1, 'column': 2},
            'A2': {'value': '工地負責人', 'row': 2, 'column': 1},
            'B2': {'value': '張三', 'row': 2, 'column': 2},
            'A3': {'value': '實際花費', 'row': 3, 'column': 1},
            'B3': {'value': '150000', 'row': 3, 'column': 2}
        }
        
        # 測試關鍵欄位識別
        key_fields = self.parser._identify_key_fields_in_sheet(mock_cell_data)
        
        expected_fields = ['fill_date', 'responsible_person', 'actual_cost']
        found_fields = list(key_fields.keys())
        
        success = all(field in found_fields for field in expected_fields)
        
        return {
            'success': success,
            'message': f'Found {len(found_fields)} out of {len(expected_fields)} expected fields',
            'execution_time_ms': int((datetime.now() - start_time).total_seconds() * 1000),
            'details': {
                'expected_fields': expected_fields,
                'found_fields': found_fields,
                'key_fields_data': key_fields
            }
        }
    
    def test_contract_calculation(self) -> Dict[str, Any]:
        """測試契約版本計算"""
        start_time = datetime.now()
        
        test_cases = [
            {'date': '2024-01-15', 'expected_version': 'V1'},
            {'date': '2024-04-15', 'expected_version': 'V2'},
            {'date': '2025-06-15', 'expected_version': 'V3'}
        ]
        
        results = []
        for test_case in test_cases:
            fill_date_info = {'value': test_case['date']}
            contract_info = self.parser._calculate_contract_info(fill_date_info)
            
            success = contract_info.get('version') == test_case['expected_version']
            results.append({
                'date': test_case['date'],
                'expected': test_case['expected_version'],
                'actual': contract_info.get('version'),
                'success': success
            })
        
        overall_success = all(r['success'] for r in results)
        
        return {
            'success': overall_success,
            'message': f'Contract calculation tests: {sum(r["success"] for r in results)}/{len(results)} passed',
            'execution_time_ms': int((datetime.now() - start_time).total_seconds() * 1000),
            'details': {
                'test_results': results
            }
        }
    
    def test_format_analysis(self) -> Dict[str, Any]:
        """測試格式分析功能"""
        start_time = datetime.now()
        
        # 模擬儲存格資料
        mock_cell_data = {
            'A1': {'value': '2024-01-15', 'row': 1, 'column': 1},
            'A2': {'value': '150000', 'row': 2, 'column': 1},
            'A3': {'value': '張三', 'row': 3, 'column': 1},
            'A4': {'value': '=SUM(B1:B10)', 'row': 4, 'column': 1}
        }
        
        # 測試資料模式分析
        patterns = self.parser._analyze_data_patterns(mock_cell_data)
        
        # 驗證分析結果
        checks = [
            len(patterns['date_cells']) > 0,  # 應該找到日期
            len(patterns['number_cells']) > 0,  # 應該找到數字
            len(patterns['text_cells']) > 0,  # 應該找到文字
            len(patterns['formula_cells']) > 0  # 應該找到公式
        ]
        
        success = all(checks)
        
        return {
            'success': success,
            'message': f'Format analysis completed: {sum(checks)}/{len(checks)} pattern types detected',
            'execution_time_ms': int((datetime.now() - start_time).total_seconds() * 1000),
            'details': {
                'patterns_found': patterns,
                'checks_passed': checks
            }
        }
    
    def test_quality_scoring(self) -> Dict[str, Any]:
        """測試品質評分系統"""
        start_time = datetime.now()
        
        # 模擬高品質資料
        high_quality_sheets = [{
            'cell_count': 100,
            'key_fields': {'fill_date': {}, 'responsible_person': {}, 'actual_cost': {}},
            'is_cover': False
        }]
        
        high_quality_key_data = {
            'fill_date': {'value': '2024-01-15', 'confidence': 0.9},
            'responsible_person': {'value': '張三', 'confidence': 0.8},
            'actual_cost': {'value': '150000', 'confidence': 0.9}
        }
        
        # 計算品質分數
        quality_score = self.parser._calculate_quality_score(high_quality_sheets, high_quality_key_data)
        
        # 品質分數應該較高
        success = quality_score >= 70.0
        
        return {
            'success': success,
            'message': f'Quality score calculated: {quality_score:.1f}/100',
            'execution_time_ms': int((datetime.now() - start_time).total_seconds() * 1000),
            'details': {
                'quality_score': quality_score,
                'threshold': 70.0
            }
        }
    
    def test_error_handling(self) -> Dict[str, Any]:
        """測試錯誤處理機制"""
        start_time = datetime.now()
        
        # 測試無效日期處理
        invalid_date_info = {'value': 'invalid_date'}
        contract_info = self.parser._calculate_contract_info(invalid_date_info)
        
        # 應該返回錯誤資訊
        has_error = 'error' in contract_info
        
        # 測試空資料處理
        empty_contract_info = self.parser._calculate_contract_info(None)
        has_empty_error = 'error' in empty_contract_info
        
        success = has_error and has_empty_error
        
        return {
            'success': success,
            'message': f'Error handling tests passed: {int(has_error) + int(has_empty_error)}/2',
            'execution_time_ms': int((datetime.now() - start_time).total_seconds() * 1000),
            'details': {
                'invalid_date_handled': has_error,
                'empty_data_handled': has_empty_error,
                'error_messages': [
                    contract_info.get('error'),
                    empty_contract_info.get('error')
                ]
            }
        }
    
    def generate_test_report(self) -> Dict[str, Any]:
        """生成測試報告"""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r['status'] == 'passed')
        failed_tests = sum(1 for r in self.test_results if r['status'] == 'failed')
        error_tests = sum(1 for r in self.test_results if r['status'] == 'error')
        
        avg_execution_time = sum(r.get('execution_time_ms', 0) for r in self.test_results) / max(1, total_tests)
        
        report = {
            'test_session_id': self.test_session_id,
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total_tests': total_tests,
                'passed_tests': passed_tests,
                'failed_tests': failed_tests,
                'error_tests': error_tests,
                'success_rate': passed_tests / max(1, total_tests),
                'avg_execution_time_ms': avg_execution_time
            },
            'test_results': self.test_results,
            'recommendations': self.generate_recommendations(),
            'overall_status': 'PASSED' if failed_tests == 0 and error_tests == 0 else 'FAILED'
        }
        
        return report
    
    def generate_recommendations(self) -> List[str]:
        """生成改進建議"""
        recommendations = []
        
        failed_tests = [r for r in self.test_results if r['status'] != 'passed']
        
        if failed_tests:
            recommendations.append(f"修復 {len(failed_tests)} 個失敗的測試案例")
        
        # 性能建議
        slow_tests = [r for r in self.test_results if r.get('execution_time_ms', 0) > 1000]
        if slow_tests:
            recommendations.append(f"優化 {len(slow_tests)} 個執行時間較長的測試")
        
        # 功能建議
        if not any('field_extraction' in r['test_name'] for r in self.test_results if r['status'] == 'passed'):
            recommendations.append("改進關鍵欄位擷取功能")
        
        if not recommendations:
            recommendations.append("所有測試通過，系統運行良好")
        
        return recommendations
    
    def save_test_report(self, report: Dict[str, Any], filename: str = None):
        """儲存測試報告"""
        if not filename:
            filename = f"test_report_{self.test_session_id}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"📄 Test report saved to: {filename}")


def main():
    """主程式 - 執行增強版解析器測試"""
    test_system = EnhancedParserTestSystem()
    
    # 執行全面測試
    test_report = test_system.run_comprehensive_tests()
    
    # 顯示測試結果
    print(f"\n🎊 TEST EXECUTION COMPLETE!")
    print("=" * 50)
    print(f"📊 Test Summary:")
    print(f"  Total Tests: {test_report['summary']['total_tests']}")
    print(f"  ✅ Passed: {test_report['summary']['passed_tests']}")
    print(f"  ❌ Failed: {test_report['summary']['failed_tests']}")
    print(f"  💥 Errors: {test_report['summary']['error_tests']}")
    print(f"  📈 Success Rate: {test_report['summary']['success_rate']:.1%}")
    print(f"  ⏱️  Avg Execution Time: {test_report['summary']['avg_execution_time_ms']:.1f}ms")
    print(f"  🏆 Overall Status: {test_report['overall_status']}")
    
    # 顯示建議
    if test_report['recommendations']:
        print(f"\n💡 Recommendations:")
        for i, rec in enumerate(test_report['recommendations'], 1):
            print(f"  {i}. {rec}")
    
    # 儲存報告
    test_system.save_test_report(test_report)
    
    return test_report['overall_status'] == 'PASSED'


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)