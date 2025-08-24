#!/usr/bin/env python3
"""
更新任務列表腳本 (標準工具實現)
根據已完成的工作更新任務列表。
"""

import sys
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool
from tools.mcp_memory_system import MCPMemorySystem
from systems.task_manager import TaskManager

class TaskListUpdater(MCPStandardTool):
    """任務列表更新工具，實現 MCP 標準工具接口"""

    def __init__(self, name: str = "任務列表更新器", description: str = "根據已完成的工作更新任務列表", config: dict = None):
        """
        初始化工具。
        """
        super().__init__(name, description, config)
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
        執行工具的主要功能：更新任務列表。
        
        參數:
            task (str): 要執行的任務 (此工具忽略此參數)。
            params (dict, optional): 執行參數。
                - 'completed_tasks' (list): 已完成的任務 ID 列表。
                - 'in_progress_tasks' (list): 進行中的任務 ID 列表。
                
        返回:
            dict: 包含操作結果的字典。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        try:
            # 從參數獲取任務列表
            completed_tasks = (params or {}).get('completed_tasks', [])
            in_progress_tasks = (params or {}).get('in_progress_tasks', [])
            
            print("[TOOL] 更新任務列表...")
            
            # 初始化記憶系統
            memory_system = MCPMemorySystem()
            if not memory_system.initialize():
                return {"success": False, "error": "無法初始化記憶系統"}
            
            # 初始化任務管理器
            task_manager = TaskManager(memory_system)
            
            # 獲取所有任務
            all_tasks = task_manager.list_tasks()
            
            # 更新任務狀態
            updated_count = 0
            for task_item in all_tasks:
                task_id = task_item['task_id']
                if task_id in completed_tasks:
                    if task_manager.update_task_status(task_id, "completed"):
                        print(f"[TOOL] 任務 {task_id} 已標記為完成")
                        updated_count += 1
                elif task_id in in_progress_tasks:
                    if task_manager.update_task_status(task_id, "in_progress"):
                        print(f"[TOOL] 任務 {task_id} 已標記為進行中")
                        updated_count += 1
            
            # 創建新完成的任務
            new_completed_task_id = task_manager.create_task(
                "修復 BMAD API Service 的 LLM 腳本導入問題",
                "Developer_Agent",
                "completed",
                {
                    "story_points": 3,
                    "related_issue": "llm_query_executor.py import error"
                }
            )
            print(f"[TOOL] 已創建新完成的任務: {new_completed_task_id}")
            
            # 創建新的進行中任務
            new_in_progress_task_id = task_manager.create_task(
                "實現 AgentHost 類以提供強大的 LLM 代理功能",
                "System_Agent",
                "in_progress",
                {
                    "story_points": 8,
                    "dependencies": ["task_004"]
                }
            )
            print(f"[TOOL] 已創建新的進行中任務: {new_in_progress_task_id}")
            
            # 創建新的待辦任務
            new_todo_task_id = task_manager.create_task(
                "開發 Tool Search API 服務以實現工具的服務化發現與調用",
                "Backend_Agent",
                "pending",
                {
                    "story_points": 13,
                    "priority": "high"
                }
            )
            print(f"[TOOL] 已創建新的待辦任務: {new_todo_task_id}")
            
            # 創建新的待辦任務 (CLI 相關)
            new_cli_task_id = task_manager.create_task(
                "完善 MCP CLI 功能，增加調用已註冊工具的命令",
                "Developer_Agent",
                "pending",
                {
                    "story_points": 5,
                    "dependencies": ["task_003"]
                }
            )
            print(f"[TOOL] 已創建新的 CLI 相關任務: {new_cli_task_id}")
            
            return {
                "success": True,
                "data": {
                    "message": f"任務列表更新完成，共更新 {updated_count} 個任務",
                    "new_tasks": [
                        new_completed_task_id,
                        new_in_progress_task_id,
                        new_todo_task_id,
                        new_cli_task_id
                    ]
                }
            }
            
        except Exception as e:
            error_msg = f"更新任務列表時發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def cleanup(self) -> bool:
        """
        清理工具資源。
        """
        # 這個工具不需要特殊清理
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

# 為了兼容性，創建一個全局實例 (可選)
task_list_updater = TaskListUpdater()

# 測試入口點
if __name__ == "__main__":
    # 僅用於獨立測試此模組
    updater = TaskListUpdater()
    if updater.initialize():
        result = updater.execute("")
        print("測試結果:", result)
    else:
        print("工具初始化失敗")