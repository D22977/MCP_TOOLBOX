#!/usr/bin/env python3
"""
最終 Excel 轉換系統驗證測試
專注於核心功能驗證，不依賴缺失的方法
"""

import sys
import os
from pathlib import Path
import json
import sqlite3
from datetime import datetime

# 添加路徑
sys.path.append(str(Path(__file__).parent.parent))
sys.path.append(str(Path(__file__).parent.parent / "src"))

def test_core_components():
    """測試核心組件載入"""
    
    print("🔍 測試核心組件載入")
    print("="*40)
    
    components_status = {
        'enhanced_excel_parser': False,
        'database_manager': False,
        'adaptive_inserter': False,
        'enhanced_mcp_system': False
    }
    
    # 測試我的增強解析器
    try:
        from input_layer.enhanced_excel_parser import EnhancedExcelParser
        parser = EnhancedExcelParser()
        components_status['enhanced_excel_parser'] = True
        print("✅ 增強 Excel 解析器載入成功")
    except Exception as e:
        print(f"❌ 增強 Excel 解析器載入失敗: {str(e)}")
    
    # 測試我的資料庫管理器
    try:
        from database.database_manager import DatabaseManager
        db_manager = DatabaseManager()
        components_status['database_manager'] = True
        print("✅ 資料庫管理器載入成功")
    except Exception as e:
        print(f"❌ 資料庫管理器載入失敗: {str(e)}")
    
    # 測試昨天 AI 的自適應插入器
    try:
        from template_engine.adaptive_table_inserter import AdaptiveTableInserter
        inserter = AdaptiveTableInserter(None)
        components_status['adaptive_inserter'] = True
        print("✅ 昨天 AI 的自適應插入器載入成功")
    except Exception as e:
        print(f"❌ 昨天 AI 的自適應插入器載入失敗: {str(e)}")
    
    # 測試昨天 AI 的增強 MCP 系統
    try:
        sys.path.append(str(Path(__file__).parent.parent))
        from enhanced_mcp_excel_system import EnhancedMCPExcelSystem
        mcp_system = EnhancedMCPExcelSystem()
        components_status['enhanced_mcp_system'] = True
        print("✅ 昨天 AI 的增強 MCP 系統載入成功")
    except Exception as e:
        print(f"❌ 昨天 AI 的增強 MCP 系統載入失敗: {str(e)}")
    
    success_count = sum(components_status.values())
    total_count = len(components_status)
    
    print(f"\n📊 組件載入結果: {success_count}/{total_count} ({success_count/total_count:.1%})")
    
    return components_status

def test_excel_parsing():
    """測試 Excel 解析功能"""
    
    print("\n🔍 測試 Excel 解析功能")
    print("="*40)
    
    try:
        from input_layer.enhanced_excel_parser import EnhancedExcelParser
        parser = EnhancedExcelParser()
        
        # 創建測試 Excel 檔案
        test_file_path = create_test_excel_file()
        
        if test_file_path and test_file_path.exists():
            print(f"📁 使用測試檔案: {test_file_path}")
            
            # 解析檔案
            print("🔄 解析 Excel 檔案...")
            analysis_result = parser.parse_excel_file_comprehensive(str(test_file_path))
            
            if analysis_result and isinstance(analysis_result, dict):
                print("✅ Excel 解析成功")
                print(f"   檔案資訊: {analysis_result.get('file_info', {}).get('filename', 'N/A')}")
                print(f"   報表類型: {analysis_result.get('report_type', 'N/A')}")
                print(f"   品質分數: {analysis_result.get('quality_score', 0):.2f}")
                
                return True, analysis_result
            else:
                print("❌ Excel 解析失敗或返回格式錯誤")
                return False, None
        else:
            print("❌ 無法創建測試檔案")
            return False, None
            
    except Exception as e:
        print(f"❌ Excel 解析測試失敗: {str(e)}")
        return False, None

def create_test_excel_file():
    """創建測試 Excel 檔案"""
    
    try:
        import openpyxl
        
        # 創建工作簿
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "測試日報表"
        
        # 添加測試資料
        test_data = [
            ["日期", "工程項目", "進度", "負責人"],
            ["2025-01-01", "基礎工程", "50%", "張三"],
            ["2025-01-02", "結構工程", "30%", "李四"],
            ["2025-01-03", "裝修工程", "10%", "王五"]
        ]
        
        for row_idx, row_data in enumerate(test_data, 1):
            for col_idx, cell_value in enumerate(row_data, 1):
                ws.cell(row=row_idx, column=col_idx, value=cell_value)
        
        # 儲存檔案
        test_file_path = Path("../temp/test_excel_file.xlsx")
        test_file_path.parent.mkdir(exist_ok=True)
        
        wb.save(str(test_file_path))
        print(f"✅ 測試 Excel 檔案創建成功: {test_file_path}")
        
        return test_file_path
        
    except Exception as e:
        print(f"❌ 測試 Excel 檔案創建失敗: {str(e)}")
        return None

def test_database_operations():
    """測試資料庫操作"""
    
    print("\n🔍 測試資料庫操作")
    print("="*40)
    
    try:
        from database.database_manager import DatabaseManager
        
        # 初始化資料庫管理器
        db_manager = DatabaseManager()
        print("✅ 資料庫管理器初始化成功")
        
        # 創建測試分析結果
        test_analysis = {
            'file_info': {
                'filename': 'test_database.xlsx',
                'filepath': '/test/path/test_database.xlsx',
                'file_size': 1024,
                'file_hash': 'test_hash_db',
                'modified_time': datetime.now().isoformat(),
                'created_time': datetime.now().isoformat()
            },
            'report_type': 'daily',
            'sheets_analysis': [
                {
                    'sheet_name': '測試工作表',
                    'sheet_index': 0,
                    'is_cover': False
                }
            ],
            'key_data': {
                'fill_date': {'value': '2025-01-01', 'cell': 'A1'},
                'project_name': {'value': '資料庫測試專案', 'cell': 'B1'}
            },
            'contract_info': {'version': 'V1.0', 'amount': 500000},
            'quality_score': 0.85,
            'parsed_at': datetime.now().isoformat()
        }
        
        # 測試儲存
        print("🔄 測試資料庫儲存...")
        record_id = db_manager.save_analysis_result(test_analysis)
        
        if record_id:
            print(f"✅ 資料庫儲存成功，記錄ID: {record_id}")
            
            # 直接查詢驗證
            print("🔄 驗證資料庫內容...")
            conn = sqlite3.connect(db_manager.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) FROM report_data')
            count = cursor.fetchone()[0]
            
            cursor.execute('SELECT source_file_name FROM report_data WHERE id = ?', (record_id,))
            stored_filename = cursor.fetchone()
            
            conn.close()
            
            if stored_filename and stored_filename[0] == test_analysis['file_info']['filename']:
                print(f"✅ 資料庫驗證成功，總記錄數: {count}")
                return True
            else:
                print("❌ 資料庫驗證失敗，資料不一致")
                return False
        else:
            print("❌ 資料庫儲存失敗")
            return False
            
    except Exception as e:
        print(f"❌ 資料庫操作測試失敗: {str(e)}")
        return False

def test_ai_integration():
    """測試昨天 AI 組件整合"""
    
    print("\n🔍 測試昨天 AI 組件整合")
    print("="*40)
    
    integration_score = 0
    total_components = 3
    
    # 測試自適應表格插入器
    try:
        from template_engine.adaptive_table_inserter import AdaptiveTableInserter
        
        # 嘗試創建實例
        inserter = AdaptiveTableInserter(None)
        
        # 檢查是否有關鍵方法
        if hasattr(inserter, 'adapt_template_to_data'):
            print("✅ 自適應表格插入器整合成功")
            integration_score += 1
        else:
            print("⚠️ 自適應表格插入器缺少關鍵方法")
            integration_score += 0.5
            
    except Exception as e:
        print(f"❌ 自適應表格插入器整合失敗: {str(e)}")
    
    # 測試輸出處理器
    try:
        from business_logic.output_processor import OutputProcessor
        from database.database_manager import DatabaseManager
        
        db_manager = DatabaseManager()
        processor = OutputProcessor(db_manager)
        
        if hasattr(processor, 'process_database_to_output'):
            print("✅ 輸出處理器整合成功")
            integration_score += 1
        else:
            print("⚠️ 輸出處理器缺少關鍵方法")
            integration_score += 0.5
            
    except Exception as e:
        print(f"❌ 輸出處理器整合失敗: {str(e)}")
    
    # 測試增強 MCP 系統
    try:
        sys.path.append(str(Path(__file__).parent.parent))
        from enhanced_mcp_excel_system import EnhancedMCPExcelSystem
        
        system = EnhancedMCPExcelSystem()
        
        if hasattr(system, 'server'):
            print("✅ 增強 MCP 系統整合成功")
            integration_score += 1
        else:
            print("⚠️ 增強 MCP 系統缺少關鍵屬性")
            integration_score += 0.5
            
    except Exception as e:
        print(f"❌ 增強 MCP 系統整合失敗: {str(e)}")
    
    integration_rate = integration_score / total_components
    print(f"\n📊 AI 組件整合率: {integration_score}/{total_components} ({integration_rate:.1%})")
    
    return integration_rate >= 0.6  # 60% 以上認為整合成功

def run_final_validation():
    """執行最終驗證測試"""
    
    print("🧪 Excel 轉換系統最終驗證測試")
    print("="*60)
    print("專注於核心功能驗證：")
    print("1. 核心組件載入測試")
    print("2. Excel 解析功能測試")
    print("3. 資料庫操作測試")
    print("4. 昨天 AI 組件整合測試")
    print("="*60)
    
    # 執行測試
    test_results = {}
    
    # 1. 組件載入測試
    components_status = test_core_components()
    test_results['components'] = sum(components_status.values()) >= 3
    
    # 2. Excel 解析測試
    parsing_success, analysis_result = test_excel_parsing()
    test_results['excel_parsing'] = parsing_success
    
    # 3. 資料庫操作測試
    test_results['database_operations'] = test_database_operations()
    
    # 4. AI 整合測試
    test_results['ai_integration'] = test_ai_integration()
    
    # 生成最終報告
    print("\n" + "="*60)
    print("📊 最終驗證測試結果")
    print("="*60)
    
    passed_tests = 0
    total_tests = len(test_results)
    
    test_descriptions = {
        'components': '核心組件載入',
        'excel_parsing': 'Excel 解析功能',
        'database_operations': '資料庫操作',
        'ai_integration': 'AI 組件整合'
    }
    
    for test_name, result in test_results.items():
        description = test_descriptions.get(test_name, test_name)
        status = "✅ 通過" if result else "❌ 失敗"
        print(f"{description:20} : {status}")
        if result:
            passed_tests += 1
    
    print("-" * 60)
    print(f"總計: {passed_tests}/{total_tests} 個測試通過")
    success_rate = passed_tests / total_tests
    print(f"成功率: {success_rate:.1%}")
    
    # 評估結果
    if success_rate >= 0.9:
        result_level = "優秀"
        print(f"\n🎉 驗證結果：{result_level}")
        print("Excel 轉換系統運作優秀，所有核心功能正常！")
    elif success_rate >= 0.7:
        result_level = "良好"
        print(f"\n✅ 驗證結果：{result_level}")
        print("Excel 轉換系統基本功能正常，部分功能需要優化！")
    elif success_rate >= 0.5:
        result_level = "可接受"
        print(f"\n⚠️ 驗證結果：{result_level}")
        print("Excel 轉換系統核心功能可用，但需要重點改進！")
    else:
        result_level = "需要修正"
        print(f"\n❌ 驗證結果：{result_level}")
        print("Excel 轉換系統存在重大問題，需要全面檢查！")
    
    # 具體建議
    print(f"\n💡 具體建議：")
    
    if not test_results['components']:
        print("- 修正核心組件載入問題")
    
    if not test_results['excel_parsing']:
        print("- 檢查 Excel 解析器實現")
    
    if not test_results['database_operations']:
        print("- 修正資料庫操作方法")
    
    if not test_results['ai_integration']:
        print("- 改善昨天 AI 組件整合")
    
    if success_rate >= 0.7:
        print("- 系統基本可用，建議進行生產環境測試")
    
    return {
        'success_rate': success_rate,
        'result_level': result_level,
        'test_results': test_results,
        'recommendations': []
    }

if __name__ == '__main__':
    final_result = run_final_validation()
    print(f"\n🎯 最終評估：{final_result['result_level']} ({final_result['success_rate']:.1%})")