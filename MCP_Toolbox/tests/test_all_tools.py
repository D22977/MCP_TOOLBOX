#!/usr/bin/env python3
"""
MCP 工具箱測試套件
用於測試 MCP 工具箱中的各種工具。
"""

import sys
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_path))

def test_all_tools():
    """測試所有工具"""
    print("=== MCP 工具箱測試套件 ===")
    
    # 測試 LLM Health Check 工具
    try:
        from tools.llm_health_check import LLMHealthCheck
        print("\n1. 測試 LLM Health Check 工具")
        checker = LLMHealthCheck()
        if checker.initialize():
            result = checker.execute("", {"llm_type": "ollama"})
            print(f"   結果: {result['success']}")
        else:
            print("   錯誤: 工具初始化失敗")
    except Exception as e:
        print(f"   錯誤: {e}")
    
    # 測試 Task List Updater 工具
    try:
        from tools.task_list_updater import TaskListUpdater
        print("\n2. 測試 Task List Updater 工具")
        updater = TaskListUpdater()
        if updater.initialize():
            result = updater.execute("")
            print(f"   結果: {result['success']}")
        else:
            print("   錯誤: 工具初始化失敗")
    except Exception as e:
        print(f"   錯誤: {e}")
    
    # 測試 BMAD Service Manager 工具
    try:
        from tools.bmad_service_manager import BMADServiceManager
        print("\n3. 測試 BMAD Service Manager 工具")
        manager = BMADServiceManager()
        if manager.initialize():
            result = manager.execute("status", {})
            print(f"   結果: {result['success']}")
        else:
            print("   錯誤: 工具初始化失敗")
    except Exception as e:
        print(f"   錯誤: {e}")
    
    print("\n=== 測試套件執行完成 ===")

if __name__ == "__main__":
    test_all_tools()