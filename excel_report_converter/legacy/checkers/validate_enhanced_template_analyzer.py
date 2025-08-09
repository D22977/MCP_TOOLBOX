#!/usr/bin/env python3
"""
增強型範本分析器驗證腳本
驗證基於 MCP 工具箱的改進是否正常工作
"""

import sys
import os
from pathlib import Path
from datetime import datetime

# 添加路徑
sys.path.append('.')
sys.path.append('MCP_Toolbox')

def validate_enhanced_template_analyzer():
    """驗證增強型範本分析器"""
    print("🧪 開始驗證增強型範本分析器")
    print("=" * 60)
    
    validation_results = {
        "timestamp": datetime.now().isoformat(),
        "tests": {},
        "overall_status": "unknown"
    }
    
    # 測試 1: 檢查配置檔案
    print("\n📋 測試 1: 檢查配置檔案...")
    config_path = Path("excel_report_converter/config/template_config.json")
    if config_path.exists():
        try:
            import json
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            required_sections = ["paths", "field_mappings", "template_definitions"]
            missing_sections = [s for s in required_sections if s not in config]
            
            if not missing_sections:
                validation_results["tests"]["config_file"] = {
                    "status": "✅ 通過",
                    "details": f"配置檔案完整，包含 {len(config)} 個主要區段"
                }
                print(f"✅ 配置檔案驗證通過")
                print(f"   包含區段: {list(config.keys())}")
            else:
                validation_results["tests"]["config_file"] = {
                    "status": "❌ 失敗",
                    "details": f"缺少區段: {missing_sections}"
                }
                print(f"❌ 配置檔案缺少區段: {missing_sections}")
                
        except Exception as e:
            validation_results["tests"]["config_file"] = {
                "status": "❌ 錯誤",
                "details": str(e)
            }
            print(f"❌ 配置檔案讀取錯誤: {e}")
    else:
        validation_results["tests"]["config_file"] = {
            "status": "❌ 不存在",
            "details": "配置檔案不存在"
        }
        print(f"❌ 配置檔案不存在: {config_path}")
    
    # 測試 2: 檢查增強型範本分析器檔案
    print("\n🔧 測試 2: 檢查增強型範本分析器檔案...")
    analyzer_path = Path("excel_report_converter/src/analysis/enhanced_template_analyzer.py")
    if analyzer_path.exists():
        try:
            # 嘗試導入
            sys.path.append(str(analyzer_path.parent.parent))
            from analysis.enhanced_template_analyzer import EnhancedTemplateAnalyzer
            
            validation_results["tests"]["analyzer_import"] = {
                "status": "✅ 通過",
                "details": "成功導入 EnhancedTemplateAnalyzer"
            }
            print("✅ 增強型範本分析器導入成功")
            
            # 測試初始化
            try:
                analyzer = EnhancedTemplateAnalyzer()
                validation_results["tests"]["analyzer_init"] = {
                    "status": "✅ 通過",
                    "details": f"分析器版本: {analyzer.version}"
                }
                print(f"✅ 分析器初始化成功，版本: {analyzer.version}")
                
            except Exception as e:
                validation_results["tests"]["analyzer_init"] = {
                    "status": "❌ 錯誤",
                    "details": str(e)
                }
                print(f"❌ 分析器初始化失敗: {e}")
                
        except Exception as e:
            validation_results["tests"]["analyzer_import"] = {
                "status": "❌ 錯誤",
                "details": str(e)
            }
            print(f"❌ 增強型範本分析器導入失敗: {e}")
    else:
        validation_results["tests"]["analyzer_import"] = {
            "status": "❌ 不存在",
            "details": "分析器檔案不存在"
        }
        print(f"❌ 分析器檔案不存在: {analyzer_path}")
    
    # 測試 3: 檢查 MCP 工具箱整合
    print("\n🧠 測試 3: 檢查 MCP 工具箱整合...")
    try:
        from MCP_Toolbox.core.unified_memory_startup import unified_memory_startup
        startup_system = unified_memory_startup()
        
        if startup_system:
            validation_results["tests"]["mcp_integration"] = {
                "status": "✅ 通過",
                "details": f"MCP 記憶系統已連接，總記憶數: {len(startup_system.memory_system.get_all_memories()) if startup_system.memory_system else 0}"
            }
            print("✅ MCP 工具箱整合成功")
            
            # 檢查工具註冊表
            if hasattr(startup_system, 'project_tools_registry'):
                tools_count = len(startup_system.project_tools_registry.get('tools', []))
                print(f"   工具註冊表: {tools_count} 個工具")
            
        else:
            validation_results["tests"]["mcp_integration"] = {
                "status": "❌ 失敗",
                "details": "MCP 統一記憶系統啟動失敗"
            }
            print("❌ MCP 統一記憶系統啟動失敗")
            
    except Exception as e:
        validation_results["tests"]["mcp_integration"] = {
            "status": "❌ 錯誤",
            "details": str(e)
        }
        print(f"❌ MCP 工具箱整合錯誤: {e}")
    
    # 測試 4: 檢查 MCP 工具可用性
    print("\n🔍 測試 4: 檢查 MCP 工具可用性...")
    mcp_tools_status = {}
    
    try:
        from MCP_Toolbox.tools.template_detector import TemplateDetector
        detector = TemplateDetector()
        mcp_tools_status["TemplateDetector"] = "✅ 可用"
        print("✅ TemplateDetector 可用")
    except Exception as e:
        mcp_tools_status["TemplateDetector"] = f"❌ 錯誤: {str(e)}"
        print(f"❌ TemplateDetector 錯誤: {e}")
    
    try:
        from MCP_Toolbox.tools.real_data_analyzer import RealDataAnalyzer
        analyzer = RealDataAnalyzer()
        mcp_tools_status["RealDataAnalyzer"] = "✅ 可用"
        print("✅ RealDataAnalyzer 可用")
    except Exception as e:
        mcp_tools_status["RealDataAnalyzer"] = f"❌ 錯誤: {str(e)}"
        print(f"❌ RealDataAnalyzer 錯誤: {e}")
    
    validation_results["tests"]["mcp_tools"] = {
        "status": "✅ 部分通過" if any("✅" in status for status in mcp_tools_status.values()) else "❌ 失敗",
        "details": mcp_tools_status
    }
    
    # 測試 5: 檢查資料目錄
    print("\n📁 測試 5: 檢查資料目錄...")
    data_directory = Path("excel_report_converter/file_convert")
    if data_directory.exists():
        excel_files = list(data_directory.glob("**/*.xlsx")) + list(data_directory.glob("**/*.xls"))
        validation_results["tests"]["data_directory"] = {
            "status": "✅ 通過",
            "details": f"發現 {len(excel_files)} 個 Excel 檔案"
        }
        print(f"✅ 資料目錄存在，包含 {len(excel_files)} 個 Excel 檔案")
    else:
        validation_results["tests"]["data_directory"] = {
            "status": "❌ 不存在",
            "details": "資料目錄不存在"
        }
        print(f"❌ 資料目錄不存在: {data_directory}")
    
    # 計算總體狀態
    passed_tests = sum(1 for test in validation_results["tests"].values() if "✅" in test["status"])
    total_tests = len(validation_results["tests"])
    
    if passed_tests == total_tests:
        validation_results["overall_status"] = "✅ 全部通過"
    elif passed_tests > total_tests // 2:
        validation_results["overall_status"] = "⚠️ 部分通過"
    else:
        validation_results["overall_status"] = "❌ 多數失敗"
    
    # 顯示總結
    print("\n" + "=" * 60)
    print("📊 驗證結果總結")
    print("=" * 60)
    print(f"總體狀態: {validation_results['overall_status']}")
    print(f"通過測試: {passed_tests}/{total_tests}")
    print(f"驗證時間: {validation_results['timestamp']}")
    
    for test_name, result in validation_results["tests"].items():
        print(f"  {test_name}: {result['status']}")
    
    # 儲存驗證結果
    result_file = Path("excel_report_converter/validation_results.json")
    try:
        import json
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(validation_results, f, ensure_ascii=False, indent=2)
        print(f"\n📄 驗證結果已儲存: {result_file}")
    except Exception as e:
        print(f"\n⚠️ 驗證結果儲存失敗: {e}")
    
    return validation_results

def main():
    """主函數"""
    try:
        results = validate_enhanced_template_analyzer()
        
        # 根據結果設定退出碼
        if "✅ 全部通過" in results["overall_status"]:
            exit_code = 0
        elif "⚠️ 部分通過" in results["overall_status"]:
            exit_code = 1
        else:
            exit_code = 2
        
        print(f"\n🎯 驗證完成，退出碼: {exit_code}")
        return exit_code
        
    except Exception as e:
        print(f"❌ 驗證過程發生錯誤: {e}")
        import traceback
        traceback.print_exc()
        return 3

if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)