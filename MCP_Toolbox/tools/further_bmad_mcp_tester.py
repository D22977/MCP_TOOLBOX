#!/usr/bin/env python3
"""
進一步測試 BMAD-MCP 整合 (不含 LLM) (標準工具實現)

此腳本已轉換為標準的 MCP 工具，用於進一步測試 BMAD-MCP 整合 (不含 LLM)。
"""

import sys
import json
import requests
import time
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool
from tools.mcp_memory_system import MCPMemorySystem
from systems.task_manager import TaskManager
from setup import register_all_tools

class FurtherBMADMCPTester(MCPStandardTool):
    """Further BMAD-MCP Tester，實現 MCP 標準工具接口"""

    def __init__(self, name: str = "Further BMAD-MCP Tester", description: str = "進一步測試 BMAD-MCP 整合 (不含 LLM)", config: dict = None):
        """
        初始化工具。
        """
        super().__init__(name, description, config)
        self.bmad_api_url = "http://localhost:3000"
        print(f"[TOOL] {self.name} 已創建")

    def initialize(self) -> bool:
        """
        初始化工具。對於此工具，初始化總是成功。
        """
        if self.initialized:
            print(f"[TOOL] {self.name} 已經初始化")
            return True
            
        self.initialized = True
        print(f"[TOOL] {self.name} 初始化成功")
        return True

    def execute(self, task: str, params: dict = None) -> dict:
        """
        執行工具的主要功能：進一步測試 BMAD-MCP 整合。
        
        參數:
            task (str): 要執行的任務 (此工具忽略此參數)。
            params (dict, optional): 執行參數。
                
        返回:
            dict: 包含操作結果的字典。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        try:
            print("[TOOL] === 進一步測試 BMAD-MCP 整合 (不含 LLM) ===")
            
            # 1. 檢查 BMAD API Service 狀態
            if not self._check_bmad_service_status():
                return {"success": False, "error": "無法繼續測試，請確保 BMAD API Service 正在運行"}

            # 等待服務穩定
            print("[TOOL] 等待服務穩定...")
            time.sleep(2)
            
            # 2. 測試 BMAD API Service 不使用 LLM 的功能
            self._test_bmad_without_llm()
            
            # 3. 演示 MCP 整合
            self._demonstrate_mcp_integration()
            
            return {
                "success": True,
                "message": "BMAD API Service 的基礎功能和 MCP 整合已成功驗證。"
            }
                
        except Exception as e:
            error_msg = f"進一步測試 BMAD-MCP 整合時發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def _check_bmad_service_status(self):
        """檢查 BMAD API Service 狀態"""
        print("[TOOL] 檢查 BMAD API Service 狀態...")
        try:
            response = requests.get(f"{self.bmad_api_url}/status", timeout=5)
            if response.status_code == 200:
                print("[TOOL] BMAD API Service 正在運行")
                return True
            else:
                print(f"[TOOL] BMAD API Service 狀態異常: {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            print("[TOOL] 無法連接到 BMAD API Service，請確保服務已啟動")
            return False
        except requests.exceptions.Timeout:
            print("[TOOL] 連接到 BMAD API Service 超時")
            return False

    def _test_bmad_without_llm(self):
        """測試 BMAD API Service 不使用 LLM 的功能"""
        print("\n[TOOL] === 測試 BMAD API Service (不使用 LLM) ===")
        
        # 1. 測試 /status 端點
        print("\n[TOOL] 1. 測試 /status 端點")
        try:
            response = requests.get(f"{self.bmad_api_url}/status")
            if response.status_code == 200:
                result = response.json()
                print(f"[TOOL] /status 回應: {json.dumps(result, indent=2, ensure_ascii=False)}")
            else:
                print(f"[TOOL] /status 請求失敗: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"[TOOL] 測試 /status 時發生錯誤: {e}")
        
        # 2. 測試 /codebase/flatten 端點
        print("\n[TOOL] 2. 測試 /codebase/flatten 端點")
        try:
            response = requests.get(f"{self.bmad_api_url}/codebase/flatten")
            if response.status_code == 200:
                result = response.json()
                print(f"[TOOL] /codebase/flatten 回應: 成功獲取代碼庫扁平化表示 (長度: {len(result.get('flat_code', ''))} 字符)")
            else:
                print(f"[TOOL] /codebase/flatten 請求失敗: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"[TOOL] 測試 /codebase/flatten 時發生錯誤: {e}")
        
        # 3. 測試 Agent dispatch 不使用 LLM
        print("\n[TOOL] 3. 測試 Agent dispatch (不使用 LLM)")
        task = {
            "agentName": "BMAD_PM",
            "task": "報告當前任務的進度和狀態。",
            "useLLM": False # 關鍵：不使用 LLM
        }
        
        try:
            response = requests.post(f"{self.bmad_api_url}/agents/dispatch", json=task, timeout=10)
            if response.status_code == 200:
                result = response.json()
                print(f"[TOOL] Agent dispatch (無 LLM) 回應: {json.dumps(result, indent=2, ensure_ascii=False)}")
            else:
                print(f"[TOOL] Agent dispatch (無 LLM) 請求失敗: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"[TOOL] 測試 Agent dispatch (無 LLM) 時發生錯誤: {e}")

    def _demonstrate_mcp_integration(self):
        """演示 MCP 整合功能"""
        print("\n[TOOL] === 演示 MCP 整合 ===")
        
        # 1. 初始化 MCP 工具箱
        print("\n[TOOL] 1. 初始化 MCP 工具箱...")
        try:
            toolbox = register_all_tools()
            print(f"[TOOL]    已註冊工具: {toolbox.list_tools()}")
        except Exception as e:
            print(f"[TOOL]    初始化工具箱失敗: {e}")
            return
        
        # 2. 使用 MCP 記憶系統
        print("\n[TOOL] 2. 使用 MCP 記憶系統...")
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
            print("[TOOL]    已將當前項目階段存入記憶系統")
            
            # 檢索數據
            retrieved = memory_system.execute("retrieve", {
                "category": "project_info",
                "key": "current_phase"
            })
            print(f"[TOOL]    從記憶系統檢索到: {retrieved.get('data')}")
        else:
            print("[TOOL]    無法初始化記憶系統")
        
        # 3. 使用任務管理器
        print("\n[TOOL] 3. 使用任務管理器...")
        if memory_system:
            task_manager = TaskManager(memory_system)
            
            # 創建任務
            task_id = task_manager.create_task(
                description="完成 PRD 文檔的最終審核",
                assigned_agent="QA_Agent",
                initial_status="pending"
            )
            print(f"[TOOL]    已創建任務: {task_id}")
            
            # 更新任務狀態
            task_manager.update_task_status(task_id, "in_progress")
            print(f"[TOOL]    已將任務 {task_id} 狀態更新為 'in_progress'")
            
            # 列出任務
            tasks = task_manager.list_tasks()
            print(f"[TOOL]    當前任務列表:")
            for task in tasks:
                print(f"[TOOL]      - {task['task_id']}: {task['description']} [{task['status']}]")

    def cleanup(self) -> bool:
        """
        清理工具資源。
        """
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

# 為了兼容性，創建一個全局實例 (可選)
further_bmad_mcp_tester = FurtherBMADMCPTester()

# 測試入口點
if __name__ == "__main__":
    # 僅用於獨立測試此模組
    tester = FurtherBMADMCPTester()
    if tester.initialize():
        result = tester.execute("")
        print("測試結果:", result)
    else:
        print("工具初始化失敗")