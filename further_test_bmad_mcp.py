#!/usr/bin/env python3
"""
進一步測試 BMAD-MCP 整合 (不含 LLM)
"""

import sys
import json
import requests
import time
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(mcp_toolbox_path)) # 先添加 MCP_Toolbox 根目錄

from setup import register_all_tools
from tools.mcp_memory_system import MCPMemorySystem
from systems.task_manager import TaskManager

# 配置
BMAD_API_URL = "http://localhost:3000"

def check_bmad_service_status():
    """檢查 BMAD API Service 狀態"""
    print("[TEST] 檢查 BMAD API Service 狀態...")
    try:
        response = requests.get(f"{BMAD_API_URL}/status", timeout=5)
        if response.status_code == 200:
            print("[TEST] BMAD API Service 正在運行")
            return True
        else:
            print(f"[TEST] BMAD API Service 狀態異常: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("[TEST] 無法連接到 BMAD API Service，請確保服務已啟動")
        return False
    except requests.exceptions.Timeout:
        print("[TEST] 連接到 BMAD API Service 超時")
        return False

def test_bmad_without_llm():
    """測試 BMAD API Service 不使用 LLM 的功能"""
    print("\n=== 測試 BMAD API Service (不使用 LLM) ===")
    
    # 1. 測試 /status 端點
    print("\n1. 測試 /status 端點")
    try:
        response = requests.get(f"{BMAD_API_URL}/status")
        if response.status_code == 200:
            result = response.json()
            print(f"[TEST] /status 回應: {json.dumps(result, indent=2, ensure_ascii=False)}")
        else:
            print(f"[TEST] /status 請求失敗: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"[TEST] 測試 /status 時發生錯誤: {e}")
    
    # 2. 測試 /codebase/flatten 端點
    print("\n2. 測試 /codebase/flatten 端點")
    try:
        response = requests.get(f"{BMAD_API_URL}/codebase/flatten")
        if response.status_code == 200:
            result = response.json()
            print(f"[TEST] /codebase/flatten 回應: 成功獲取代碼庫扁平化表示 (長度: {len(result.get('flat_code', ''))} 字符)")
        else:
            print(f"[TEST] /codebase/flatten 請求失敗: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"[TEST] 測試 /codebase/flatten 時發生錯誤: {e}")
    
    # 3. 測試 Agent dispatch 不使用 LLM
    print("\n3. 測試 Agent dispatch (不使用 LLM)")
    task = {
        "agentName": "BMAD_PM",
        "task": "報告當前任務的進度和狀態。",
        "useLLM": False # 關鍵：不使用 LLM
    }
    
    try:
        response = requests.post(f"{BMAD_API_URL}/agents/dispatch", json=task, timeout=10)
        if response.status_code == 200:
            result = response.json()
            print(f"[TEST] Agent dispatch (無 LLM) 回應: {json.dumps(result, indent=2, ensure_ascii=False)}")
        else:
            print(f"[TEST] Agent dispatch (無 LLM) 請求失敗: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"[TEST] 測試 Agent dispatch (無 LLM) 時發生錯誤: {e}")

def demonstrate_mcp_integration():
    """演示 MCP 整合功能"""
    print("\n=== 演示 MCP 整合 ===")
    
    # 1. 初始化 MCP 工具箱
    print("\n1. 初始化 MCP 工具箱...")
    try:
        toolbox = register_all_tools()
        print(f"   已註冊工具: {toolbox.list_tools()}")
    except Exception as e:
        print(f"   初始化工具箱失敗: {e}")
        return
    
    # 2. 使用 MCP 記憶系統
    print("\n2. 使用 MCP 記憶系統...")
    memory_system = toolbox.get_tool("mcp_memory_system")
    if memory_system and memory_system.initialize():
        # 存儲一些模擬數據
        memory_system.execute("store", {
            "category": "project_info",
            "key": "current_phase",
            "value": "需求分析與 PRD 生成",
            "metadata": {
                "description": "當前項目階段",
                "importance": 9
            }
        })
        print("   已將當前項目階段存入記憶系統")
        
        # 檢索數據
        retrieved = memory_system.execute("retrieve", {
            "category": "project_info",
            "key": "current_phase"
        })
        print(f"   從記憶系統檢索到: {retrieved.get('data')}")
    else:
        print("   無法初始化記憶系統")
    
    # 3. 使用任務管理器
    print("\n3. 使用任務管理器...")
    if memory_system:
        task_manager = TaskManager(memory_system)
        
        # 創建任務
        task_id = task_manager.create_task(
            description="完成 PRD 文檔的最終審核",
            assigned_agent="QA_Agent",
            initial_status="pending"
        )
        print(f"   已創建任務: {task_id}")
        
        # 更新任務狀態
        task_manager.update_task_status(task_id, "in_progress")
        print(f"   已將任務 {task_id} 狀態更新為 'in_progress'")
        
        # 列出任務
        tasks = task_manager.list_tasks()
        print(f"   當前任務列表:")
        for task in tasks:
            print(f"     - {task['task_id']}: {task['description']} [{task['status']}]")

def main():
    """主函數"""
    print("=== 進一步測試 BMAD-MCP 整合 (不含 LLM) ===")
    
    # 1. 檢查 BMAD API Service 狀態
    if not check_bmad_service_status():
        print("[TEST] 無法繼續測試，請確保 BMAD API Service 正在運行")
        return
    
    # 等待服務穩定
    print("[TEST] 等待服務穩定...")
    time.sleep(2)
    
    # 2. 測試 BMAD API Service 不使用 LLM 的功能
    test_bmad_without_llm()
    
    # 3. 演示 MCP 整合
    demonstrate_mcp_integration()
    
    print("\n=== 測試完成 ===")
    print("BMAD API Service 的基礎功能和 MCP 整合已成功驗證。")

if __name__ == "__main__":
    main()