#!/usr/bin/env python3
"""
更新任務列表腳本
根據已完成的工作更新任務列表。
"""

import sys
import json
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

from tools.mcp_memory_system import MCPMemorySystem
from systems.task_manager import TaskManager

def update_task_list():
    """更新任務列表"""
    print("[UPDATE] 更新任務列表...")
    
    # 初始化記憶系統
    memory_system = MCPMemorySystem()
    if not memory_system.initialize():
        print("[UPDATE] 無法初始化記憶系統")
        return
    
    # 初始化任務管理器
    task_manager = TaskManager(memory_system)
    
    # 獲取所有任務
    all_tasks = task_manager.list_tasks()
    
    # 定義已完成的任務 (根據我們的進展)
    completed_tasks = [
        "task_002", # 設計 Project Initializer 模組
        "task_005", # 實現任務管理與狀態追蹤機制
    ]
    
    # 定義進行中的任務
    in_progress_tasks = [
        "task_003", # 開發 Tool Search API 服務
        "task_004", # 整合記憶系統審計功能
    ]
    
    # 更新任務狀態
    for task in all_tasks:
        task_id = task['task_id']
        if task_id in completed_tasks:
            task_manager.update_task_status(task_id, "completed")
            print(f"[UPDATE] 任務 {task_id} 已標記為完成")
        elif task_id in in_progress_tasks:
            task_manager.update_task_status(task_id, "in_progress")
            print(f"[UPDATE] 任務 {task_id} 已標記為進行中")
    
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
    print(f"[UPDATE] 已創建新完成的任務: {new_completed_task_id}")
    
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
    print(f"[UPDATE] 已創建新的進行中任務: {new_in_progress_task_id}")
    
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
    print(f"[UPDATE] 已創建新的待辦任務: {new_todo_task_id}")
    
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
    print(f"[UPDATE] 已創建新的 CLI 相關任務: {new_cli_task_id}")
    
    print("[UPDATE] 任務列表更新完成")

def main():
    """主函數"""
    print("[UPDATE] 開始更新任務列表...")
    update_task_list()
    print("[UPDATE] 任務列表更新結束")

if __name__ == "__main__":
    main()