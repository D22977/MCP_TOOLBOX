#!/usr/bin/env python3
"""
MCP 工具箱模組重構任務追蹤腳本 (獨立版本)
此腳本用於追蹤模組重構計畫的進度，不依賴於 MCP_Toolbox 的記憶系統。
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

# 定義任務資料結構
class Task:
    """任務資料結構"""
    def __init__(self, task_id: str, description: str, assigned_agent: str = "unassigned", 
                 initial_status: str = "pending", story_points: int = 0, priority: str = "medium", 
                 metadata: dict = None):
        self.task_id = task_id
        self.description = description
        self.assigned_agent = assigned_agent
        self.status = initial_status
        self.story_points = story_points
        self.priority = priority
        self.metadata = metadata or {}
        self.created_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()

    def to_dict(self):
        """轉換為字典"""
        return {
            "task_id": self.task_id,
            "description": self.description,
            "assigned_agent": self.assigned_agent,
            "status": self.status,
            "story_points": self.story_points,
            "priority": self.priority,
            "metadata": self.metadata,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

    @classmethod
    def from_dict(cls, data: dict):
        """從字典創建任務實例"""
        task = cls(
            task_id=data["task_id"],
            description=data["description"],
            assigned_agent=data.get("assigned_agent", "unassigned"),
            initial_status=data.get("status", "pending"),
            story_points=data.get("story_points", 0),
            priority=data.get("priority", "medium"),
            metadata=data.get("metadata")
        )
        task.created_at = data.get("created_at", task.created_at)
        task.updated_at = data.get("updated_at", task.updated_at)
        return task

# 任務管理器 (簡化版，使用 JSON 文件存儲)
class SimpleTaskManager:
    """簡單的任務管理器"""
    
    def __init__(self, storage_file: str = "refactor_tasks.json"):
        self.storage_file = Path(storage_file)
        self.tasks = {}
        self._load_tasks()

    def _load_tasks(self):
        """從文件加載任務"""
        if self.storage_file.exists():
            try:
                with open(self.storage_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for task_id, task_data in data.items():
                        self.tasks[task_id] = Task.from_dict(task_data)
                print(f"[TASK] 從 {self.storage_file} 加載了 {len(self.tasks)} 個任務")
            except Exception as e:
                print(f"[TASK] 加載任務失敗: {e}")
        else:
            print(f"[TASK] 任務存儲文件 {self.storage_file} 不存在，將創建新文件")

    def _save_tasks(self):
        """將任務保存到文件"""
        try:
            data = {task_id: task.to_dict() for task_id, task in self.tasks.items()}
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"[TASK] 任務已保存到 {self.storage_file}")
        except Exception as e:
            print(f"[TASK] 保存任務失敗: {e}")

    def create_task(self, task: Task) -> bool:
        """創建任務"""
        if task.task_id in self.tasks:
            print(f"[TASK] 任務 {task.task_id} 已存在")
            return False
        
        self.tasks[task.task_id] = task
        self._save_tasks()
        print(f"[TASK] 已創建任務: {task.task_id}")
        return True

    def update_task_status(self, task_id: str, new_status: str) -> bool:
        """更新任務狀態"""
        if task_id not in self.tasks:
            print(f"[TASK] 任務 {task_id} 不存在")
            return False
        
        self.tasks[task_id].status = new_status
        self.tasks[task_id].updated_at = datetime.now().isoformat()
        self._save_tasks()
        print(f"[TASK] 任務 {task_id} 狀態已更新為 {new_status}")
        return True

    def list_tasks(self, status_filter: str = None, priority_filter: str = None) -> list:
        """列出任務"""
        tasks = list(self.tasks.values())
        
        if status_filter:
            tasks = [t for t in tasks if t.status == status_filter]
        
        if priority_filter:
            tasks = [t for t in tasks if t.priority == priority_filter]
            
        return tasks

    def get_task(self, task_id: str) -> Task:
        """獲取任務"""
        return self.tasks.get(task_id)

def create_refactor_tasks():
    """創建模組重構相關的任務"""
    # 初始化任務管理器
    task_manager = SimpleTaskManager("data/refactor_tasks.json")
    
    # 定義模組重構任務
    refactor_tasks_data = [
        {
            "task_id": "refactor_task_001",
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
            "task_id": "refactor_task_002",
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
            "task_id": "refactor_task_003",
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
            "task_id": "refactor_task_004",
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
            "task_id": "refactor_task_005",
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
    created_count = 0
    for task_data in refactor_tasks_data:
        task = Task(
            task_id=task_data["task_id"],
            description=task_data["description"],
            assigned_agent=task_data["assigned_agent"],
            initial_status=task_data["initial_status"],
            story_points=task_data["story_points"],
            priority=task_data["priority"],
            metadata=task_data["metadata"]
        )
        
        if task_manager.create_task(task):
            created_count += 1

    print(f"[TASK] 總共創建了 {created_count} 個模組重構任務")

def list_refactor_tasks():
    """列出所有模組重構任務"""
    task_manager = SimpleTaskManager("data/refactor_tasks.json")
    
    print("\n=== 模組重構任務列表 ===")
    tasks = task_manager.list_tasks()
    
    if not tasks:
        print("  (無任務)")
        return
        
    for task in tasks:
        print(f"  - {task.task_id}: {task.description} [{task.status}] (優先級: {task.priority}, 故事點: {task.story_points})")
        if task.metadata.get("subtasks"):
            print(f"    子任務: {', '.join(task.metadata['subtasks'][:3])}{'...' if len(task.metadata['subtasks']) > 3 else ''}")

def main():
    """主函數"""
    print("[TASK] 開始處理模組重構任務...")
    
    # 創建任務
    create_refactor_tasks()
    
    # 列出任務
    list_refactor_tasks()
    
    print("[TASK] 模組重構任務處理完成")

if __name__ == "__main__":
    main()