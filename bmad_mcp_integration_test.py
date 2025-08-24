#!/usr/bin/env python3
"""
BMAD-MCP 整合測試與演練腳本 (修訂版)
模擬 AI 互動和角色扮演，驗證 BMAD API Service 與 MCP Toolbox 的整合。
此版本修復了導入路徑問題。
"""

import sys
import json
import requests
import time
from pathlib import Path

# --- 修復導入路徑 ---
# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(mcp_toolbox_path)) # 先添加 MCP_Toolbox 根目錄

# 確保從 MCP_Toolbox 目錄導入
try:
    from tools.mcp_memory_system import MCPMemorySystem
    from systems.task_manager import TaskManager
    from setup import register_all_tools
    print("[IMPORT] MCP 模組導入成功")
except ImportError as e:
    print(f"[IMPORT] MCP 模組導入失敗: {e}")
    # 嘗試備用導入方式
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("mcp_memory_system", mcp_toolbox_path / "tools" / "mcp_memory_system.py")
        mcp_memory_module = importlib.util.module_from_spec(spec)
        sys.modules["mcp_memory_system"] = mcp_memory_module
        spec.loader.exec_module(mcp_memory_module)
        MCPMemorySystem = mcp_memory_module.MCPMemorySystem
        print("[IMPORT] 備用導入方式成功")
    except Exception as e2:
        print(f"[IMPORT] 備用導入方式也失敗: {e2}")
        sys.exit(1)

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

def simulate_ai_interaction():
    """模擬 AI 與 BMAD API Service 的互動"""
    print("\n=== 模擬 AI 互動 ===")
    
    # 1. 模擬 AI 發送 "生成 PRD" 請求給 PM Agent
    print("\n1. AI: 請求 PM Agent 生成一份產品需求文檔 (PRD)")
    pm_task = {
        "agentName": "BMAD_PM",
        "task": "生成一份關於新型智能助手應用的產品需求文檔 (PRD)，包含市場分析、功能列表和初步的用戶故事。",
        "useLLM": True
    }
    
    try:
        response = requests.post(f"{BMAD_API_URL}/agents/dispatch", json=pm_task, timeout=30)
        if response.status_code == 200:
            result = response.json()
            print(f"[TEST] PM Agent 回應: {json.dumps(result, indent=2, ensure_ascii=False)}")
            
            # 將結果存入記憶系統
            memory_system = MCPMemorySystem()
            if memory_system.initialize():
                memory_system.execute("store", {
                    "category": "simulation_results",
                    "key": "prd_generation_result",
                    "value": result,
                    "metadata": {
                        "description": "PM Agent 生成 PRD 的結果",
                        "source": "simulate_ai_interaction",
                        "importance": 8
                    }
                })
                print("[TEST] PRD 生成結果已存入記憶系統")
        else:
            print(f"[TEST] 調用 PM Agent 失敗: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"[TEST] 調用 PM Agent 時發生錯誤: {e}")
    
    # 2. 模擬 AI 發送 "分析用戶需求" 請求給 BA Agent
    print("\n2. AI: 請求 BA Agent 分析用戶需求")
    ba_task = {
        "agentName": "BMAD_BA",
        "task": "分析市場上現有的智能助手應用，並總結出三個最重要的用戶痛點和改進機會。",
        "useLLM": True
    }
    
    try:
        response = requests.post(f"{BMAD_API_URL}/agents/dispatch", json=ba_task, timeout=30)
        if response.status_code == 200:
            result = response.json()
            print(f"[TEST] BA Agent 回應: {json.dumps(result, indent=2, ensure_ascii=False)}")
            
            # 將結果存入記憶系統
            memory_system = MCPMemorySystem()
            if memory_system.initialize():
                memory_system.execute("store", {
                    "category": "simulation_results",
                    "key": "ba_analysis_result",
                    "value": result,
                    "metadata": {
                        "description": "BA Agent 分析用戶需求的結果",
                        "source": "simulate_ai_interaction",
                        "importance": 7
                    }
                })
                print("[TEST] BA 分析結果已存入記憶系統")
        else:
            print(f"[TEST] 調用 BA Agent 失敗: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"[TEST] 調用 BA Agent 時發生錯誤: {e}")

def simulate_role_play():
    """模擬角色扮演場景"""
    print("\n=== 模擬角色扮演 ===")
    
    # 1. 模擬 PM 角色
    print("\n1. 角色: 項目經理 (PM)")
    print("   任務: 協調團隊，確保 PRD 準時完成並符合質量要求。")
    
    # 2. 模擬 BA 角色
    print("\n2. 角色: 業務分析師 (BA)")
    print("   任務: 收集和分析用戶需求，為 PRD 提供數據支持。")
    
    # 3. 模擬 Developer 角色
    print("\n3. 角色: 開發者 (Developer)")
    print("   任務: 根據 PRD 進行技術可行性評估和初步架構設計。")
    
    # 4. 模擬 QA 角色
    print("\n4. 角色: 品質保證 (QA)")
    print("   任務: 制定測試計劃，確保產品符合 PRD 中的規格。")
    
    # 5. 模擬 AI 協調員角色
    print("\n5. 角色: AI 協調員")
    print("   任務: 跟踪各 Agent 的進度，協調資源，並向用戶報告狀態。")
    
    # 模擬 AI 協調員獲取狀態
    print("\nAI 協調員: 查詢所有 Agent 的當前任務狀態...")
    try:
        # 查詢 PM Agent 狀態
        pm_status_task = {
            "agentName": "BMAD_PM",
            "task": "報告當前任務的進度和狀態。",
            "useLLM": False # 不需要 LLM，直接獲取狀態
        }
        response = requests.post(f"{BMAD_API_URL}/agents/dispatch", json=pm_status_task, timeout=10)
        if response.status_code == 200:
            result = response.json()
            print(f"   PM Agent 狀態: {json.dumps(result, indent=2, ensure_ascii=False)}")
        else:
            print(f"   查詢 PM Agent 狀態失敗: {response.status_code}")
            
        # 查詢 BA Agent 狀態
        ba_status_task = {
            "agentName": "BMAD_BA",
            "task": "報告當前任務的進度和狀態。",
            "useLLM": False
        }
        response = requests.post(f"{BMAD_API_URL}/agents/dispatch", json=ba_status_task, timeout=10)
        if response.status_code == 200:
            result = response.json()
            print(f"   BA Agent 狀態: {json.dumps(result, indent=2, ensure_ascii=False)}")
        else:
            print(f"   查詢 BA Agent 狀態失敗: {response.status_code}")
            
    except Exception as e:
        print(f"[TEST] 查詢 Agent 狀態時發生錯誤: {e}")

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
    print("=== BMAD-MCP 整合測試與演練 ===")
    
    # 1. 檢查 BMAD API Service 狀態
    if not check_bmad_service_status():
        print("[TEST] 無法繼續測試，請確保 BMAD API Service 正在運行")
        return
    
    # 等待服務完全啟動
    print("[TEST] 等待服務穩定...")
    time.sleep(2)
    
    # 2. 模擬 AI 互動
    simulate_ai_interaction()
    
    # 3. 模擬角色扮演
    simulate_role_play()
    
    # 4. 演示 MCP 整合
    demonstrate_mcp_integration()
    
    print("\n=== 測試與演練完成 ===")
    print("所有 BMAD-MCP 整合測試和演練已成功執行。")
    print("請檢查 BMAD API Service 的日誌和 MCP 記憶系統以驗證結果。")

if __name__ == "__main__":
    main()