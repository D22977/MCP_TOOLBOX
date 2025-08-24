#!/usr/bin/env python3
"""
MCP 工具箱模組重構任務追蹤腳本
此腳本用於追蹤模組重構計畫的進度。
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# 添加當前目錄和 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent.parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

# 動態導入 MCP 記憶系統
def get_memory_system():
    """動態獲取 MCP 記憶系統實例"""
    try:
        from tools.mcp_memory_system import MCPMemorySystem
        return MCPMemorySystem()
    except ImportError as e:
        print(f"[TASK] 無法導入 MCPMemorySystem: {e}")
        # 嘗試從 MCP_Toolbox 導入
        try:
            from MCP_Toolbox.tools.mcp_memory_system import MCPMemorySystem
            return MCPMemorySystem()
        except ImportError as e2:
            print(f"[TASK] 無法從 MCP_Toolbox 導入 MCPMemorySystem: {e2}")
            return None

def create_refactor_tasks():
    """創建模組重構相關的任務"""
    # 初始化記憶系統
    memory_system = get_memory_system()
    if not memory_system:
        print("[TASK] 無法獲取記憶系統實例")
        return
        
    if not memory_system.initialize():
        print("[TASK] 無法初始化記憶系統")
        return

    # 定義模組重構任務
    refactor_tasks = [
        {
            "description": "重構 MCPMemorySystem 模組以消除循環導入",
            "assigned_agent": "System_Architect",
            "initial_status": "pending",
            "story_points": 13,
            "priority": "high",
            "metadata": {
                "epic": "Module Refactoring",
                "subtasks": [
                    "拆分 memory_core.py",
                    "創建 memory_interface.py",
                    "創建 memory_logger.py",
                    "更新 mcp_memory_system.py",
                    "更新依賴模組"
                ]
            }
        },
        {
            "description": "標準化 AgentHost 初始化參數",
            "assigned_agent": "System_Architect",
            "initial_status": "pending",
            "story_points": 8,
            "priority": "high",
            "metadata": {
                "epic": "Module Refactoring",
                "subtasks": [
                    "定義 AgentHostConfig 資料類別",
                    "更新 AgentHost.__init__ 方法",
                    "更新 llm_query_executor.py"
                ]
            }
        },
        {
            "description": "統一 OllamaMCP 模型處理邏輯",
            "assigned_agent": "System_Architect",
            "initial_status": "pending",
            "story_points": 5,
            "priority": "medium",
            "metadata": {
                "epic": "Module Refactoring",
                "subtasks": [
                    "創建 OllamaModelInfo 資料類別",
                    "實現 extract_model_tag 函數",
                    "更新 OllamaMCP 工具"
                ]
            }
        },
        {
            "description": "建立 dependency_check.py 模組",
            "assigned_agent": "System_Architect",
            "initial_status": "pending",
            "story_points": 3,
            "priority": "medium",
            "metadata": {
                "epic": "Module Refactoring",
                "subtasks": [
                    "實現環境變數檢查",
                    "實現外部服務檢查",
                    "集成到 auto_integrate_and_test.py"
                ]
            }
        },
        {
            "description": "改進 auto_integrate_and_test.py 腳本的狀態判斷邏輯",
            "assigned_agent": "System_Architect",
            "initial_status": "pending",
            "story_points": 5,
            "priority": "medium",
            "metadata": {
                "epic": "Module Refactoring",
                "subtasks": [
                    "為每個步驟設置 step_passed 變數",
                    "在結尾加入總結判斷",
                    "加入 --verbose 和 --dry-run 模式"
                ]
            }
        }
    ]

    # 創建任務
    task_ids = []
    for i, task in enumerate(refactor_tasks):
        task_id = f"refactor_task_{i+1:03d}"
        task_data = {
            "description": task["description"],
            "status": task["initial_status"],
            "assigned_agent": task["assigned_agent"],
            "story_points": task["story_points"],
            "priority": task["priority"],
            "metadata": task["metadata"],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        success = memory_system.execute("store", {
            "category": "tasks",
            "key": task_id,
            "value": task_data
        })
        
        if success.get("success"):
            task_ids.append(task_id)
            print(f"[TASK] 已創建重構任務: {task_id}")
        else:
            print(f"[TASK] 創建重構任務失敗: {task['description']} - {success.get('error')}")

    print(f"[TASK] 總共創建了 {len(task_ids)} 個模組重構任務")

def main():
    """主函數"""
    print("[TASK] 開始創建模組重構任務...")
    create_refactor_tasks()
    print("[TASK] 模組重構任務創建完成")

if __name__ == "__main__":
    main()