#!/usr/bin/env python3
"""
MCP Toolbox 完整系統測試腳本
驗證所有系統組件是否正常運作
"""

import sys
import os
import json
from pathlib import Path

# 添加當前目錄到Python路徑
sys.path.insert(0, '.')

def test_mcp_toolbox_initialization():
    """測試 MCP Toolbox 初始化"""
    print("[START] 測試 MCP Toolbox 初始化...")
    
    try:
        from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager
        toolbox = MCPToolboxManager()
        
        print(f"[OK] MCP Toolbox 初始化成功")
        print(f"   工具箱版本: {toolbox.version}")
        print(f"   工具註冊數: {len(toolbox.tools_registry)}")
        print(f"   系統註冊數: {len(toolbox.systems_registry)}")
        
        return True, toolbox
    except Exception as e:
        print(f"[ERROR] MCP Toolbox 初始化失敗: {e}")
        return False, None

def test_memory_system():
    """測試記憶系統"""
    print("\n[MEMORY] 測試記憶系統...")
    
    try:
        from MCP_Toolbox.systems.mcp_memory_system import get_mcp_memory_system
        memory_system = get_mcp_memory_system()
        
        # 測試添加記憶
        test_memory = memory_system.add_memory(
            "MCP Toolbox 系統測試記憶",
            metadata={
                'type': 'system_test',
                'test_timestamp': '2025-08-16',
                'test_result': 'success'
            }
        )
        
        print(f"[OK] 記憶系統測試成功")
        print(f"   記憶ID: {test_memory.get('memory_id', 'N/A')}")
        print(f"   提供者: {test_memory.get('provider', 'N/A')}")
        
        # 測試搜尋記憶
        search_results = memory_system.search_memories("系統測試", limit=5)
        print(f"   搜尋結果: {len(search_results)} 個記憶")
        
        return True
    except Exception as e:
        print(f"[ERROR] 記憶系統測試失敗: {e}")
        return False

def test_file_lifecycle_manager():
    """測試檔案生命週期管理器"""
    print("\n[FILE] 測試檔案生命週期管理器...")
    
    try:
        from MCP_Toolbox.systems.mcp_file_lifecycle_manager import MCPFileLifecycleManager
        file_manager = MCPFileLifecycleManager()
        
        # 測試分析檔案目的
        test_file = "test_file.py"
        analysis = file_manager.analyze_file_purpose(test_file)
        
        print(f"[OK] 檔案生命週期管理器測試成功")
        print(f"   檔案: {test_file}")
        print(f"   分析結果: {analysis['purpose']} ({analysis['project']})")
        
        return True
    except Exception as e:
        print(f"[ERROR] 檔案生命週期管理器測試失敗: {e}")
        return False

def test_oxygent_integration():
    """測試 OXYGENT 整合系統"""
    print("\n[OXYGENT] 測試 OXYGENT 整合系統...")
    
    try:
        from MCP_Toolbox.systems.oxygent_mcp_integration_system import OxygentMCPIntegrationSystem
        oxygent_system = OxygentMCPIntegrationSystem()
        
        # 測試初始化
        init_result = oxygent_system.initialize_integration()
        
        if init_result:
            print(f"[OK] OXYGENT 整合系統初始化成功")
            print(f"   系統版本: {oxygent_system.version}")
            print(f"   整合狀態: {oxygent_system.integration_status}")
        else:
            print(f"[ERROR] OXYGENT 整合系統初始化失敗")
            return False
        
        # 測試執行任務
        test_query = "測試 OXYGENT 整合系統"
        task_result = oxygent_system.execute_oxygent_task(test_query)
        
        if task_result['success']:
            print(f"[OK] OXYGENT 任務執行成功")
            print(f"   查詢: {task_result['query']}")
            print(f"   結果: {str(task_result['result'])[:50]}...")
        else:
            print(f"[ERROR] OXYGENT 任務執行失敗: {task_result['error']}")
            return False
        
        return True
    except Exception as e:
        print(f"[ERROR] OXYGENT 整合系統測試失敗: {e}")
        return False

def test_tool_registry():
    """測試工具註冊表"""
    print("\n[TOOL] 測試工具註冊表...")
    
    try:
        from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager
        toolbox = MCPToolboxManager()
        
        # 列出可用工具
        tools = toolbox.list_available_tools()
        
        print(f"[OK] 工具註冊表測試成功")
        print(f"   可用工具: {len(tools)} 個")
        
        # 顯示前5個工具
        for i, tool in enumerate(tools[:5]):
            print(f"   {i+1}. {tool['name']} ({tool['category']})")
        
        return True
    except Exception as e:
        print(f"[ERROR] 工具註冊表測試失敗: {e}")
        return False

def generate_test_report(results):
    """生成測試報告"""
    print("\n" + "="*60)
    print("[REPORT] MCP Toolbox 完整系統測試報告")
    print("="*60)
    
    passed_tests = sum(1 for result in results.values() if result)
    total_tests = len(results)
    
    print(f"測試項目: {total_tests}")
    print(f"通過測試: {passed_tests}")
    print(f"失敗測試: {total_tests - passed_tests}")
    print(f"通過率: {passed_tests/total_tests*100:.1f}%")
    
    print("\n測試結果詳情:")
    for test_name, result in results.items():
        status = "[OK] 通過" if result else "[ERROR] 失敗"
        print(f"  {status} {test_name}")
    
    if passed_tests == total_tests:
        print("\n[DONE] 所有測試通過！MCP Toolbox 系統運行正常！")
        return True
    else:
        print(f"\n[WARNING] {total_tests - passed_tests} 個測試失敗，請檢查相關組件")
        return False

def main():
    """主函數 - 執行完整系統測試"""
    print("[LAUNCH] 開始 MCP Toolbox 完整系統測試")
    print("="*60)
    
    # 執行各項測試
    results = {}
    
    # 1. 測試 MCP Toolbox 初始化
    init_success, toolbox = test_mcp_toolbox_initialization()
    results["MCP Toolbox 初始化"] = init_success
    
    # 2. 測試記憶系統
    if init_success:
        results["記憶系統"] = test_memory_system()
    
    # 3. 測試檔案生命週期管理器
    results["檔案生命週期管理器"] = test_file_lifecycle_manager()
    
    # 4. 測試 OXYGENT 整合系統
    results["OXYGENT 整合系統"] = test_oxygent_integration()
    
    # 5. 測試工具註冊表
    results["工具註冊表"] = test_tool_registry()
    
    # 生成測試報告
    success = generate_test_report(results)
    
    # 記錄測試結果到記憶系統
    if init_success and toolbox:
        try:
            test_report = {
                "test_timestamp": "2025-08-16",
                "total_tests": len(results),
                "passed_tests": sum(1 for result in results.values() if result),
                "failed_tests": sum(1 for result in results.values() if not result),
                "test_results": results
            }
            
            toolbox.log_usage(
                operation="system_test",
                target="mcp_toolbox",
                status="completed",
                details=json.dumps(test_report, ensure_ascii=False, indent=2)
            )
            print("\n[MEMORY] 測試報告已記錄到記憶系統")
        except Exception as e:
            print(f"\n[WARNING] 測試報告記錄失敗: {e}")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)