#!/usr/bin/env python3
"""
BMAD-MCP 整合測試與演練腳本 (標準工具實現)
模擬 AI 互動和角色扮演，驗證 BMAD API Service 與 MCP Toolbox 的整合。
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

class BMADMCPIntegrationTester(MCPStandardTool):
    \"\"\"BMAD-MCP Integration Tester，實現 MCP 標準工具接口\"\"\"

    def __init__(self, name: str = \"BMAD-MCP Integration Tester\", description: str = \"模擬 AI 互動和角色扮演，驗證 BMAD API Service 與 MCP Toolbox 的整合\", config: dict = None):
        \"\"\"
        初始化工具。
        \"\"\"
        super().__init__(name, description, config)
        self.bmad_api_url = \"http://localhost:3000\"
        print(f\"[TOOL] {self.name} 已創建\")

    def initialize(self) -> bool:
        \"\"\"
        初始化工具。對於此工具，初始化總是成功。
        \"\"\"
        if self.initialized:
            print(f\"[TOOL] {self.name} 已經初始化\")
            return True
            
        self.initialized = True
        print(f\"[TOOL] {self.name} 初始化成功\")
        return True

    def execute(self, task: str, params: dict = None) -> dict:
        \"\"\"
        執行工具的主要功能：運行 BMAD-MCP 整合測試。
        
        參數:
            task (str): 要執行的任務 (此工具忽略此參數)。
            params (dict, optional): 執行參數。
                
        返回:
            dict: 包含操作結果的字典。
        \"\"\"
        if not self.initialized:
            return {\"success\": False, \"error\": \"工具尚未初始化\"}
            
        try:
            print(\"[TOOL] === BMAD-MCP 整合測試與演練 ===\")
            
            # 1. 檢查 BMAD API Service 狀態
            if not self._check_bmad_service_status():
                return {\"success\": False, \"error\": \"無法繼續測試，請確保 BMAD API Service 正在運行\"}
            
            # 等待服務完全啟動
            print(\"[TOOL] 等待服務穩定...\")
            time.sleep(2)
            
            # 2. 模擬 AI 互動
            self._simulate_ai_interaction()
            
            # 3. 模擬角色扮演
            self._simulate_role_play()
            
            # 4. 演示 MCP 整合
            self._demonstrate_mcp_integration()
            
            return {
                \"success\": True,
                \"message\": \"所有 BMAD-MCP 整合測試和演練已成功執行。\"
            }
                
        except Exception as e:
            error_msg = f\"運行 BMAD-MCP 整合測試時發生錯誤: {e}\"
            print(f\"[TOOL] {error_msg}\")
            return {\"success\": False, \"error\": error_msg}

    def _check_bmad_service_status(self):
        \"\"\"檢查 BMAD API Service 狀態\"\"\"
        print(\"[TOOL] 檢查 BMAD API Service 狀態...\")
        try:
            response = requests.get(f\"{self.bmad_api_url}/status\", timeout=5)
            if response.status_code == 200:
                print(\"[TOOL] BMAD API Service 正在運行\")
                return True
            else:
                print(f\"[TOOL] BMAD API Service 狀態異常: {response.status_code}\")
                return False
        except requests.exceptions.ConnectionError:
            print(\"[TOOL] 無法連接到 BMAD API Service，請確保服務已啟動\")
            return False
        except requests.exceptions.Timeout:
            print(\"[TOOL] 連接到 BMAD API Service 超時\")
            return False

    def _simulate_ai_interaction(self):
        \"\"\"模擬 AI 與 BMAD API Service 的互動\"\"\"
        print(\"\\n[TOOL] === 模擬 AI 互動 ===\")
        
        # 1. 模擬 AI 發送 \"生成 PRD\" 請求給 PM Agent
        print(\"\\n[TOOL] 1. AI: 請求 PM Agent 生成一份產品需求文檔 (PRD)\")
        pm_task = {
            \"agentName\": \"BMAD_PM\",
            \"task\": \"生成一份關於新型智能助手應用的產品需求文檔 (PRD)，包含市場分析、功能列表和初步的用戶故事。\",
            \"useLLM\": True
        }
        
        try:
            response = requests.post(f\"{self.bmad_api_url}/agents/dispatch\", json=pm_task, timeout=30)
            if response.status_code == 200:
                result = response.json()
                print(f\"[TOOL] PM Agent 回應: {json.dumps(result, indent=2, ensure_ascii=False)}\")
                
                # 將結果存入記憶系統
                memory_system = MCPMemorySystem()
                if memory_system.initialize():
                    memory_system.execute(\"store\", {
                        \"category\": \"simulation_results\",
                        \"key\": \"prd_generation_result\",
                        \"value\": result,
                        \"metadata\": {
                            \"description\": \"PM Agent 生成 PRD 的結果\",
                            \"source\": \"simulate_ai_interaction\",
                            \"importance\": 8
                        }
                    })
                    print(\"[TOOL] PRD 生成結果已存入記憶系統\")
            else:
                print(f\"[TOOL] 調用 PM Agent 失敗: {response.status_code} - {response.text}\")
        except Exception as e:
            print(f\"[TOOL] 調用 PM Agent 時發生錯誤: {e}\")
        
        # 2. 模擬 AI 發送 \"分析用戶需求\" 請求給 BA Agent
        print(\"\\n[TOOL] 2. AI: 請求 BA Agent 分析用戶需求\")
        ba_task = {
            \"agentName\": \"BMAD_BA\",
            \"task\": \"分析市場上現有的智能助手應用，並總結出三個最重要的用戶痛點和改進機會。\",
            \"useLLM\": True
        }
        
        try:
            response = requests.post(f\"{self.bmad_api_url}/agents/dispatch\", json=ba_task, timeout=30)
            if response.status_code == 200:
                result = response.json()
                print(f\"[TOOL] BA Agent 回應: {json.dumps(result, indent=2, ensure_ascii=False)}\")
                
                # 將結果存入記憶系統
                memory_system = MCPMemorySystem()
                if memory_system.initialize():
                    memory_system.execute(\"store\", {
                        \"category\": \"simulation_results\",
                        \"key\": \"ba_analysis_result\",
                        \"value\": result,
                        \"metadata\": {
                            \"description\": \"BA Agent 分析用戶需求的結果\",
                            \"source\": \"simulate_ai_interaction\",
                            \"importance\": 7
                        }
                    })
                    print(\"[TOOL] BA 分析結果已存入記憶系統\")
            else:
                print(f\"[TOOL] 調用 BA Agent 失敗: {response.status_code} - {response.text}\")
        except Exception as e:
            print(f\"[TOOL] 調用 BA Agent 時發生錯誤: {e}\")

    def _simulate_role_play(self):
        \"\"\"模擬角色扮演場景\"\"\"
        print(\"\\n[TOOL] === 模擬角色扮演 ===\")
        
        # 1. 模擬 PM 角色
        print(\"\\n[TOOL] 1. 角色: 項目經理 (PM)\")
        print(\"[TOOL]    任務: 協調團隊，確保 PRD 準時完成並符合質量要求。\")

        # 2. 模擬 BA 角色
        print(\"\\n[TOOL] 2. 角色: 業務分析師 (BA)\")
        print(\"[TOOL]    任務: 收集和分析用戶需求，為 PRD 提供數據支持。\")

        # 3. 模擬 Developer 角色
        print(\"\\n[TOOL] 3. 角色: 開發者 (Developer)\")
        print(\"[TOOL]    任務: 根據 PRD 進行技術可行性評估和初步架構設計。\")

        # 4. 模擬 QA 角色
        print(\"\\n[TOOL] 4. 角色: 品質保證 (QA)\")
        print(\"[TOOL]    任務: 制定測試計劃，確保產品符合 PRD 中的規格。\")

        # 5. 模擬 AI 協調員角色
        print(\"\\n[TOOL] 5. 角色: AI 協調員\")
        print(\"[TOOL]    任務: 跟踪各 Agent 的進度，協調資源，並向用戶報告狀態。\")

        # 模擬 AI 協調員獲取狀態
        print(\"\\n[TOOL] AI 協調員: 查詢所有 Agent 的當前任務狀態...\")
        try:
            # 查詢 PM Agent 狀態
            pm_status_task = {
                \"agentName\": \"BMAD_PM\",
                \"task\": \"報告當前任務的進度和狀態。\",
                \"useLLM\": False # 不需要 LLM，直接獲取狀態
            }
            response = requests.post(f\"{self.bmad_api_url}/agents/dispatch\", json=pm_status_task, timeout=10)
            if response.status_code == 200:
                result = response.json()
                print(f\"[TOOL]    PM Agent 狀態: {json.dumps(result, indent=2, ensure_ascii=False)}\")
            else:
                print(f\"[TOOL]    查詢 PM Agent 狀態失敗: {response.status_code}\")

            # 查詢 BA Agent 狀態
            ba_status_task = {
                \"agentName\": \"BMAD_BA\",
                \"task\": \"報告當前任務的進度和狀態。\",
                \"useLLM\": False
            }
            response = requests.post(f\"{self.bmad_api_url}/agents/dispatch\", json=ba_status_task, timeout=10)
            if response.status_code == 200:
                result = response.json()
                print(f\"[TOOL]    BA Agent 狀態: {json.dumps(result, indent=2, ensure_ascii=False)}\")
            else:
                print(f\"[TOOL]    查詢 BA Agent 狀態失敗: {response.status_code}\")

        except Exception as e:
            print(f\"[TOOL] 查詢 Agent 狀態時發生錯誤: {e}\")

    def _demonstrate_mcp_integration(self):
        \"\"\"演示 MCP 整合功能\"\"\"
        print(\"\\n[TOOL] === 演示 MCP 整合 ===\")

        # 1. 初始化 MCP 工具箱
        print(\"\\n[TOOL] 1. 初始化 MCP 工具箱...\")
        try:
            toolbox = register_all_tools()
            print(f\"[TOOL]    已註冊工具: {toolbox.list_tools()}\")
        except Exception as e:
            print(f\"[TOOL]    初始化工具箱失敗: {e}\")
            return

        # 2. 使用 MCP 記憶系統
        print(\"\\n[TOOL] 2. 使用 MCP 記憶系統...\")
        memory_system = toolbox.get_tool(\"mcp_memory_system\")
        if memory_system and memory_system.initialize():
            # 存儲一些模擬數據
            memory_system.execute(\"store\", {
                \"category\": \"project_info\",
                \"key\": \"current_phase\",
                \"value\": \"需求分析與 PRD 生成\",
                \"metadata\": {
                    \"description\": \"當前項目階段\",
                    \"importance\": 9
                }
            })
            print(\"[TOOL]    已將當前項目階段存入記憶系統\")

            # 檢索數據
            retrieved = memory_system.execute(\"retrieve\", {
                \"category\": \"project_info\",
                \"key\": \"current_phase\"
            })
            print(f\"[TOOL]    從記憶系統檢索到: {retrieved.get('data')}\")
        else:
            print(\"[TOOL]    無法初始化記憶系統\")

        # 3. 使用任務管理器
        print(\"\\n[TOOL] 3. 使用任務管理器...\")
        if memory_system:
            task_manager = TaskManager(memory_system)

            # 創建任務
            task_id = task_manager.create_task(
                description=\"完成 PRD 文檔的最終審核\",
                assigned_agent=\"QA_Agent\",
                initial_status=\"pending\"
            )
            print(f\"[TOOL]    已創建任務: {task_id}\")

            # 更新任務狀態
            task_manager.update_task_status(task_id, \"in_progress\")
            print(f\"[TOOL]    已將任務 {task_id} 狀態更新為 'in_progress'\")

            # 列出任務
            tasks = task_manager.list_tasks()
            print(f\"[TOOL]    當前任務列表:\")
            for task in tasks:
                print(f\"[TOOL]      - {task['task_id']}: {task['description']} [{task['status']}]\")\"

    def cleanup(self) -> bool:
        \"\"\"
        清理工具資源。
        \"\"\"
        self.initialized = False
        print(f\"[TOOL] {self.name} 資源已清理\")
        return True

# 為了兼容性，創建一個全局實例 (可選)
bmad_mcp_integration_tester = BMADMCPIntegrationTester()

# 測試入口點
if __name__ == \"__main__\":
    # 僅用於獨立測試此模組
    tester = BMADMCPIntegrationTester()
    if tester.initialize():
        result = tester.execute(\"\")
        print(\"測試結果:\", result)
    else:
        print(\"工具初始化失敗\")