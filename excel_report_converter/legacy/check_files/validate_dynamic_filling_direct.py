#!/usr/bin/env python3
"""
直接驗證動態填入功能 - 不依賴資料庫
直接從Excel檔案讀取資料進行驗證
"""

import openpyxl
from pathlib import Path
import json
from datetime import datetime
from dynamic_content_reorganizer import DynamicContentReorganizer

class DirectDynamicFillingValidator:
    """直接動態填入驗證器"""
    
    def __init__(self):
        self.reorganizer = DynamicContentReorganizer()
        self.construction_file = Path("excel_report_converter/file_convert/營造日周月報表/日報表/111.12/2022-12-01_2022-12-31(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx")
        
        print("🔧 直接動態填入驗證器初始化完成")
    
    def read_construction_data_from_file(self, sheet_name: str) -> dict:
        """直接從檔案讀取營造資料"""
        
        if not self.construction_file.exists():
            print(f"  ❌ 檔案不存在: {self.construction_file}")
            return {}
        
        try:
            wb = openpyxl.load_workbook(self.construction_file, read_only=True)
            
            if sheet_name not in wb.sheetnames:
                print(f"  ❌ 工作表不存在: {sheet_name}")
                wb.close()
                return {}
            
            ws = wb[sheet_name]
            
            # 讀取關鍵儲存格
            construction_data = {}
            key_cells = ['A10', 'A11', 'A12', 'A13', 'A14', 'A15', 'A25']
            
            for cell_ref in key_cells:
                try:
                    value = ws[cell_ref].value
                    construction_data[cell_ref] = value if value is not None else ''
                except:
                    construction_data[cell_ref] = ''
            
            wb.close()
            
            print(f"  ✅ 成功讀取 {sheet_name} 的營造資料")
            return construction_data
            
        except Exception as e:
            print(f"  ❌ 讀取失敗: {e}")
            return {}
    
    def validate_dynamic_filling(self) -> dict:
        """驗證動態填入功能"""
        
        print("🧪 直接驗證動態填入功能")
        print("=" * 50)
        
        validation_results = {
            'test_cases': [],
            'overall_score': 0.0,
            'timestamp': datetime.now().isoformat()
        }
        
        # 測試案例
        test_cases = [
            {
                'date': '2022-12-17',
                'sheet_name': '2022-12-17(星期六)',
                'expected_pattern': 'basic_pattern',
                'description': '基礎模式 - A12、A13空白'
            },
            {
                'date': '2022-12-25', 
                'sheet_name': '2022-12-25(星期日)',
                'expected_pattern': 'expanded_pattern',
                'description': '擴展模式 - A12、A13有內容'
            }
        ]
        
        successful_tests = 0
        
        for test_case in test_cases:
            print(f"\n📅 測試 {test_case['date']} ({test_case['description']})")
            
            # 1. 讀取營造資料
            construction_data = self.read_construction_data_from_file(test_case['sheet_name'])
            
            if not construction_data:
                test_result = {
                    'date': test_case['date'],
                    'success': False,
                    'error': '無法讀取營造資料',
                    'score': 0.0
                }
                validation_results['test_cases'].append(test_result)
                continue
            
            # 2. 顯示關鍵儲存格內容
            print("    🔍 關鍵儲存格內容:")
            for cell, value in construction_data.items():
                display_value = str(value)[:30] + "..." if len(str(value)) > 30 else str(value)
                if value:
                    print(f"      {cell}: {display_value}")
                else:
                    print(f"      {cell}: (空白)")
            
            # 3. 分析內容模式
            detected_pattern = self.reorganizer.analyze_content_pattern(construction_data)
            pattern_match = detected_pattern == test_case['expected_pattern']
            
            print(f"    📊 檢測模式: {detected_pattern}")
            print(f"    🎯 預期模式: {test_case['expected_pattern']}")
            print(f"    ✅ 模式匹配: {'是' if pattern_match else '否'}")
            
            # 4. 執行動態重組
            try:
                reorganized_content = self.reorganizer.reorganize_construction_content(construction_data)
                reorganization_success = True
                print(f"    🔄 動態重組: 成功")
            except Exception as e:
                reorganization_success = False
                print(f"    ❌ 動態重組失敗: {e}")
            
            # 5. 測試範本創建
            try:
                template = self.reorganizer.create_reorganized_template(test_case['date'], construction_data)
                template_success = template is not None
                print(f"    🏗️ 範本創建: {'成功' if template_success else '失敗'}")
                
                if template_success:
                    # 儲存測試範本
                    output_file = f"excel_report_converter/output/動態填入驗證_{test_case['date']}.xlsx"
                    template.save(output_file)
                    print(f"    💾 測試範本已儲存: {Path(output_file).name}")
                
            except Exception as e:
                template_success = False
                print(f"    ❌ 範本創建失敗: {e}")
            
            # 6. 計算測試得分
            score_components = {
                'data_reading': 1.0 if construction_data else 0.0,
                'pattern_detection': 1.0 if pattern_match else 0.0,
                'reorganization': 1.0 if reorganization_success else 0.0,
                'template_creation': 1.0 if template_success else 0.0
            }
            
            test_score = sum(score_components.values()) / len(score_components) * 100
            
            print(f"    📊 測試得分: {test_score:.1f}%")
            
            if test_score >= 75.0:  # 75%以上算成功
                successful_tests += 1
                print(f"    ✅ 測試通過")
            else:
                print(f"    ❌ 測試失敗")
            
            # 記錄測試結果
            test_result = {
                'date': test_case['date'],
                'success': test_score >= 75.0,
                'score': test_score,
                'pattern_detected': detected_pattern,
                'pattern_expected': test_case['expected_pattern'],
                'pattern_match': pattern_match,
                'score_components': score_components,
                'construction_data': construction_data
            }
            
            validation_results['test_cases'].append(test_result)
        
        # 計算總體得分
        if validation_results['test_cases']:
            total_score = sum(test['score'] for test in validation_results['test_cases'])
            validation_results['overall_score'] = total_score / len(validation_results['test_cases'])
        
        validation_results['successful_tests'] = successful_tests
        validation_results['total_tests'] = len(test_cases)
        
        print(f"\n📊 驗證總結:")
        print(f"  成功測試: {successful_tests}/{len(test_cases)} 個案例")
        print(f"  總體得分: {validation_results['overall_score']:.1f}%")
        
        if validation_results['overall_score'] >= 75.0:
            print(f"  ✅ 動態填入功能驗證通過")
        else:
            print(f"  ❌ 動態填入功能需要改進")
        
        return validation_results
    
    def save_validation_report(self, validation_results: dict) -> str:
        """儲存驗證報告"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"excel_report_converter/output/direct_dynamic_filling_validation_{timestamp}.json"
        
        # 確保輸出目錄存在
        Path(report_file).parent.mkdir(parents=True, exist_ok=True)
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(validation_results, f, ensure_ascii=False, indent=2, default=str)
        
        print(f"📄 驗證報告已儲存: {Path(report_file).name}")
        return report_file

def main():
    """主函數"""
    
    print("🚀 啟動直接動態填入驗證")
    print("不依賴資料庫，直接從Excel檔案讀取資料")
    print("=" * 50)
    
    validator = DirectDynamicFillingValidator()
    
    try:
        # 執行驗證
        validation_results = validator.validate_dynamic_filling()
        
        # 儲存報告
        report_file = validator.save_validation_report(validation_results)
        
        print(f"\n✅ 驗證完成！")
        print(f"📁 驗證報告: {Path(report_file).name}")
        print(f"📊 總體得分: {validation_results['overall_score']:.1f}%")
        
        return validation_results
        
    except Exception as e:
        print(f"❌ 驗證失敗: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == '__main__':
    main()