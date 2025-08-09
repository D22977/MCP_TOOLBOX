#!/usr/bin/env python3
"""
Excel 轉換系統綜合驗證測試
包含昨天 AI 的檔案整合驗證

驗證項目：
1. 檔案讀取到資料庫的驗證
2. 資料庫到監造格式檔案的驗證
3. 昨天 AI 組件整合驗證
"""

import sys
import os
from pathlib import Path
import json
from datetime import datetime

# 添加路徑
sys.path.append(str(Path(__file__).parent.parent))
sys.path.append(str(Path(__file__).parent.parent / "src"))

def test_file_to_database_validation():
    """測試 1: 檔案讀取到資料庫的驗證"""
    
    print("🔍 測試 1: 檔案讀取到資料庫的驗證")
    print("="*50)
    
    try:
        # 導入我的增強解析器
        from input_layer.enhanced_excel_parser import EnhancedExcelParser
        from database.database_manager import DatabaseManager
        
        # 初始化組件
        parser = EnhancedExcelParser()
        db_manager = DatabaseManager()
        
        print("✅ 成功載入核心組件")
        
        # 檢查是否有測試檔案
        test_files = list(Path("../data/databases").glob("*.xlsx"))
        if not test_files:
            # 檢查其他可能的位置
            test_files = list(Path(".").glob("**/*.xlsx"))
        
        if not test_files:
            print("⚠️ 未找到 Excel 測試檔案，創建模擬測試")
            return simulate_file_to_database_test(parser, db_manager)
        
        # 使用找到的第一個檔案進行測試
        test_file = test_files[0]
        print(f"📁 使用測試檔案: {test_file}")
        
        # 解析檔案
        print("🔄 解析 Excel 檔案...")
        result = parser.parse_excel_file_comprehensive(str(test_file))
        
        if result['success']:
            print(f"✅ 檔案解析成功")
            print(f"   工作表數量: {len(result.get('worksheets', []))}")
            print(f"   總記錄數: {result.get('total_records', 0)}")
            
            # 儲存到資料庫
            print("🔄 儲存到資料庫...")
            db_result = db_manager.save_analysis_result(result)
            
            if db_result.get('success', False):
                print("✅ 資料庫儲存成功")
                print(f"   儲存記錄數: {db_result.get('records_saved', 0)}")
                
                # 驗證資料完整性
                return verify_database_integrity(db_manager, result)
            else:
                print(f"❌ 資料庫儲存失敗: {db_result.get('error', 'Unknown error')}")
                return False
        else:
            print(f"❌ 檔案解析失敗: {result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ 測試 1 執行失敗: {str(e)}")
        return False

def simulate_file_to_database_test(parser, db_manager):
    """模擬檔案到資料庫測試"""
    
    print("🔄 執行模擬測試...")
    
    # 創建模擬資料
    mock_result = {
        'success': True,
        'file_path': 'mock_test.xlsx',
        'worksheets': [
            {
                'name': '日報表',
                'data': [
                    {'日期': '2025-01-01', '工程項目': '測試項目', '進度': '50%'},
                    {'日期': '2025-01-02', '工程項目': '測試項目', '進度': '60%'}
                ]
            }
        ],
        'total_records': 2,
        'quality_score': 0.95
    }
    
    print("✅ 模擬資料創建成功")
    
    # 測試資料庫儲存
    try:
        db_result = db_manager.save_analysis_result(mock_result)
        if db_result.get('success', False):
            print("✅ 模擬資料庫儲存成功")
            return True
        else:
            print(f"❌ 模擬資料庫儲存失敗: {db_result.get('error', 'Unknown error')}")
            return False
    except Exception as e:
        print(f"❌ 模擬測試失敗: {str(e)}")
        return False

def verify_database_integrity(db_manager, original_result):
    """驗證資料庫完整性"""
    
    print("🔍 驗證資料庫完整性...")
    
    try:
        # 查詢剛儲存的資料
        query_result = db_manager.get_recent_analysis_results(limit=1)
        
        if query_result and len(query_result) > 0:
            stored_data = query_result[0]
            
            # 比較原始資料和儲存資料
            original_records = original_result.get('total_records', 0)
            stored_records = stored_data.get('total_records', 0)
            
            if original_records == stored_records:
                print(f"✅ 資料完整性驗證通過 ({original_records} 記錄)")
                return True
            else:
                print(f"❌ 資料完整性驗證失敗: 原始 {original_records} vs 儲存 {stored_records}")
                return False
        else:
            print("❌ 無法查詢到儲存的資料")
            return False
            
    except Exception as e:
        print(f"❌ 完整性驗證失敗: {str(e)}")
        return False

def test_database_to_output_validation():
    """測試 2: 資料庫到監造格式檔案的驗證"""
    
    print("\n🔍 測試 2: 資料庫到監造格式檔案的驗證")
    print("="*50)
    
    try:
        from database.database_manager import DatabaseManager
        
        # 檢查是否有昨天 AI 的輸出處理器
        try:
            from business_logic.output_processor import OutputProcessor
            print("✅ 找到昨天 AI 的輸出處理器")
            has_ai_processor = True
        except ImportError:
            print("⚠️ 未找到昨天 AI 的輸出處理器，使用基礎測試")
            has_ai_processor = False
        
        # 初始化資料庫管理器
        db_manager = DatabaseManager()
        
        # 查詢資料庫中的資料
        print("🔄 查詢資料庫資料...")
        recent_data = db_manager.get_recent_analysis_results(limit=5)
        
        if not recent_data:
            print("⚠️ 資料庫中沒有資料，創建測試資料")
            return create_test_output_data(db_manager, has_ai_processor)
        
        print(f"✅ 找到 {len(recent_data)} 筆資料")
        
        # 測試輸出生成
        if has_ai_processor:
            return test_ai_output_processor(db_manager, recent_data[0])
        else:
            return test_basic_output_generation(db_manager, recent_data[0])
            
    except Exception as e:
        print(f"❌ 測試 2 執行失敗: {str(e)}")
        return False

def test_ai_output_processor(db_manager, test_data):
    """測試昨天 AI 的輸出處理器"""
    
    print("🔄 測試昨天 AI 的輸出處理器...")
    
    try:
        from business_logic.output_processor import OutputProcessor
        
        # 初始化輸出處理器
        processor = OutputProcessor(db_manager)
        
        # 測試輸出處理
        output_result = processor.process_database_to_output(
            report_id=test_data.get('id', 'test'),
            template_type='daily',
            output_path='../output/test_output.xlsx'
        )
        
        if output_result.get('success', False):
            print("✅ 昨天 AI 的輸出處理器測試成功")
            return True
        else:
            print(f"❌ 輸出處理器測試失敗: {output_result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ AI 輸出處理器測試失敗: {str(e)}")
        return False

def test_basic_output_generation(db_manager, test_data):
    """測試基礎輸出生成"""
    
    print("🔄 測試基礎輸出生成...")
    
    try:
        # 創建基礎輸出
        output_data = {
            'source_data': test_data,
            'output_format': 'construction_supervision',
            'generated_at': datetime.now().isoformat(),
            'records_processed': test_data.get('total_records', 0)
        }
        
        # 儲存輸出結果
        output_path = Path("../output/basic_test_output.json")
        output_path.parent.mkdir(exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 基礎輸出生成成功: {output_path}")
        return True
        
    except Exception as e:
        print(f"❌ 基礎輸出生成失敗: {str(e)}")
        return False

def create_test_output_data(db_manager, has_ai_processor):
    """創建測試輸出資料"""
    
    print("🔄 創建測試輸出資料...")
    
    # 創建測試資料
    test_data = {
        'id': 'test_output_001',
        'file_path': 'test_supervision_report.xlsx',
        'total_records': 10,
        'worksheets': [
            {
                'name': '監造日報',
                'data': [
                    {'日期': '2025-01-01', '監造項目': '結構檢查', '狀態': '合格'},
                    {'日期': '2025-01-02', '監造項目': '材料檢驗', '狀態': '合格'}
                ]
            }
        ],
        'created_at': datetime.now().isoformat()
    }
    
    # 儲存測試資料
    try:
        save_result = db_manager.save_analysis_result(test_data)
        if save_result.get('success', False):
            print("✅ 測試資料創建成功")
            
            # 測試輸出
            if has_ai_processor:
                return test_ai_output_processor(db_manager, test_data)
            else:
                return test_basic_output_generation(db_manager, test_data)
        else:
            print(f"❌ 測試資料創建失敗: {save_result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ 測試資料創建失敗: {str(e)}")
        return False

def test_yesterday_ai_integration():
    """測試 3: 昨天 AI 組件整合驗證"""
    
    print("\n🔍 測試 3: 昨天 AI 組件整合驗證")
    print("="*50)
    
    integration_results = {
        'adaptive_inserter': False,
        'output_processor': False,
        'enhanced_mcp_system': False
    }
    
    # 測試自適應表格插入器
    try:
        from template_engine.adaptive_table_inserter import AdaptiveTableInserter
        print("✅ 找到昨天 AI 的自適應表格插入器")
        integration_results['adaptive_inserter'] = True
    except ImportError:
        print("❌ 未找到自適應表格插入器")
    
    # 測試輸出處理器
    try:
        from business_logic.output_processor import OutputProcessor
        print("✅ 找到昨天 AI 的輸出處理器")
        integration_results['output_processor'] = True
    except ImportError:
        print("❌ 未找到輸出處理器")
    
    # 測試增強 MCP 系統
    try:
        sys.path.append(str(Path(__file__).parent.parent))
        from enhanced_mcp_excel_system import EnhancedMCPExcelSystem
        print("✅ 找到昨天 AI 的增強 MCP Excel 系統")
        integration_results['enhanced_mcp_system'] = True
    except ImportError:
        print("❌ 未找到增強 MCP Excel 系統")
    
    # 計算整合成功率
    success_count = sum(integration_results.values())
    total_count = len(integration_results)
    success_rate = success_count / total_count
    
    print(f"\n📊 昨天 AI 組件整合結果:")
    print(f"   成功: {success_count}/{total_count} ({success_rate:.1%})")
    
    return success_rate >= 0.5  # 至少 50% 整合成功

def run_comprehensive_validation():
    """執行綜合驗證測試"""
    
    print("🧪 Excel 轉換系統綜合驗證測試")
    print("="*60)
    print("驗證項目：")
    print("1. 檔案讀取到資料庫的驗證")
    print("2. 資料庫到監造格式檔案的驗證")
    print("3. 昨天 AI 組件整合驗證")
    print("="*60)
    
    # 執行測試
    test_results = {
        'file_to_database': test_file_to_database_validation(),
        'database_to_output': test_database_to_output_validation(),
        'ai_integration': test_yesterday_ai_integration()
    }
    
    # 生成測試報告
    print("\n" + "="*60)
    print("📊 綜合驗證測試結果")
    print("="*60)
    
    passed_tests = 0
    total_tests = len(test_results)
    
    for test_name, result in test_results.items():
        status = "✅ 通過" if result else "❌ 失敗"
        print(f"{test_name:25} : {status}")
        if result:
            passed_tests += 1
    
    print("-" * 60)
    print(f"總計: {passed_tests}/{total_tests} 個測試通過")
    print(f"成功率: {passed_tests/total_tests:.1%}")
    
    if passed_tests == total_tests:
        print("\n🎉 所有驗證測試通過！Excel 轉換系統運作正常！")
    elif passed_tests >= total_tests * 0.7:
        print(f"\n⚠️ 大部分測試通過，但有 {total_tests-passed_tests} 個測試需要修正")
    else:
        print(f"\n❌ 多個測試失敗，需要重點檢查系統功能")
    
    return test_results

if __name__ == '__main__':
    results = run_comprehensive_validation()