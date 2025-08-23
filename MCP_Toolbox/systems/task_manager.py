#!/usr/bin/env python3
"""
任務管理器 (基於 MCPMemorySystem)
"""

import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
from tools.mcp_memory_system import MCPMemorySystem

class TaskManager:
    """基於 MCPMemorySystem 的任務管理器"""

    def __init__(self, memory_system: MCPMemorySystem):
        """
        初始化任務管理器
        :param memory_system: MCPMemorySystem 實例
        """
        self.memory_system = memory_system
        if not self.memory_system.initialized:
            raise Exception("記憶系統尚未初始化")
        
        # 確保任務索引結構存在
        self._initialize_task_indexes()

    def _initialize_task_indexes(self):
        """初始化任務索引結構"""
        # 檢查並創建 tasks_by_status 索引
        index_key = "indexes/tasks_by_status"
        if not self.memory_system.retrieve_memory("indexes", "tasks_by_status"):
            self.memory_system.store_memory("indexes", "tasks_by_status", {}, 
                                          metadata={"description": "Task index by status", "importance": 8})
        
        # 檢查並創建 tasks_by_assignee 索引
        index_key = "indexes/tasks_by_assignee"
        if not self.memory_system.retrieve_memory("indexes", "tasks_by_assignee"):
            self.memory_system.store_memory("indexes", "tasks_by_assignee", {}, 
                                          metadata={"description": "Task index by assignee", "importance": 8})

    def create_task(self, description: str, assigned_agent: str = "unassigned", 
                   initial_status: str = "pending", metadata: Optional[Dict] = None) -> str:
        """
        創建一個新任務
        :param description: 任務描述
        :param assigned_agent: 分配的 Agent (預設: unassigned)
        :param initial_status: 初始狀態 (預設: pending)
        :param metadata: 額外的元數據
        :return: 任務 ID
        """
        task_id = f"task_{uuid.uuid4().hex[:8]}"  # 使用較短的 ID
        created_at = datetime.now().isoformat()
        
        task_data = {
            "task_id": task_id,
            "description": description,
            "status": initial_status,
            "assigned_agent": assigned_agent,
            "created_at": created_at,
            "updated_at": created_at
        }
        
        # 合併額外的元數據
        if metadata:
            task_data.update(metadata)
            
        # 儲存任務
        success = self.memory_system.store_memory("tasks", task_id, task_data,
                                                metadata={"description": f"Task: {description}", 
                                                         "importance": 5})
        
        if success:
            # 更新索引
            self._update_task_index_on_create(task_id, initial_status, assigned_agent)
            print(f"[TASK] 任務已創建: {task_id}")
            return task_id
        else:
            raise Exception(f"創建任務失敗: {task_id}")

    def _update_task_index_on_create(self, task_id: str, status: str, assignee: str):
        """創建任務時更新索引"""
        # 更新 status 索引
        status_index = self.memory_system.retrieve_memory("indexes", "tasks_by_status") or {}
        if status not in status_index:
            status_index[status] = []
        status_index[status].append(task_id)
        self.memory_system.store_memory("indexes", "tasks_by_status", status_index)
        
        # 更新 assignee 索引
        assignee_index = self.memory_system.retrieve_memory("indexes", "tasks_by_assignee") or {}
        if assignee not in assignee_index:
            assignee_index[assignee] = []
        assignee_index[assignee].append(task_id)
        self.memory_system.store_memory("indexes", "tasks_by_assignee", assignee_index)

    def update_task_status(self, task_id: str, new_status: str) -> bool:
        """
        更新任務狀態
        :param task_id: 任務 ID
        :param new_status: 新狀態
        :return: 更新成功返回 True，否則返回 False
        """
        task_data = self.memory_system.retrieve_memory("tasks", task_id)
        if not task_data:
            print(f"[TASK] 未找到任務: {task_id}")
            return False
            
        old_status = task_data.get("status")
        task_data["status"] = new_status
        task_data["updated_at"] = datetime.now().isoformat()
        
        success = self.memory_system.store_memory("tasks", task_id, task_data)
        if success:
            # 更新索引
            self._update_task_index_on_status_change(task_id, old_status, new_status)
            print(f"[TASK] 任務狀態已更新: {task_id} ({old_status} -> {new_status})")
            return True
        else:
            print(f"[TASK] 更新任務狀態失敗: {task_id}")
            return False

    def _update_task_index_on_status_change(self, task_id: str, old_status: str, new_status: str):
        """任務狀態變更時更新索引"""
        # 更新 status 索引
        status_index = self.memory_system.retrieve_memory("indexes", "tasks_by_status") or {}
        
        # 從舊狀態列表中移除
        if old_status in status_index and task_id in status_index[old_status]:
            status_index[old_status].remove(task_id)
            if not status_index[old_status]:  # 如果列表為空，刪除鍵
                del status_index[old_status]
                
        # 添加到新狀態列表
        if new_status not in status_index:
            status_index[new_status] = []
        status_index[new_status].append(task_id)
        
        self.memory_system.store_memory("indexes", "tasks_by_status", status_index)

    def assign_task(self, task_id: str, new_assignee: str) -> bool:
        """
        分配任務給 Agent
        :param task_id: 任務 ID
        :param new_assignee: 新的分配者
        :return: 分配成功返回 True，否則返回 False
        """
        task_data = self.memory_system.retrieve_memory("tasks", task_id)
        if not task_data:
            print(f"[TASK] 未找到任務: {task_id}")
            return False
            
        old_assignee = task_data.get("assigned_agent")
        task_data["assigned_agent"] = new_assignee
        task_data["updated_at"] = datetime.now().isoformat()
        
        success = self.memory_system.store_memory("tasks", task_id, task_data)
        if success:
            # 更新索引
            self._update_task_index_on_assignee_change(task_id, old_assignee, new_assignee)
            print(f"[TASK] 任務已分配: {task_id} ({old_assignee} -> {new_assignee})")
            return True
        else:
            print(f"[TASK] 分配任務失敗: {task_id}")
            return False

    def _update_task_index_on_assignee_change(self, task_id: str, old_assignee: str, new_assignee: str):
        """任務分配者變更時更新索引"""
        # 更新 assignee 索引
        assignee_index = self.memory_system.retrieve_memory("indexes", "tasks_by_assignee") or {}
        
        # 從舊分配者列表中移除
        if old_assignee in assignee_index and task_id in assignee_index[old_assignee]:
            assignee_index[old_assignee].remove(task_id)
            if not assignee_index[old_assignee]:  # 如果列表為空，刪除鍵
                del assignee_index[old_assignee]
                
        # 添加到新分配者列表
        if new_assignee not in assignee_index:
            assignee_index[new_assignee] = []
        assignee_index[new_assignee].append(task_id)
        
        self.memory_system.store_memory("indexes", "tasks_by_assignee", assignee_index)

    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        獲取任務信息
        :param task_id: 任務 ID
        :return: 任務數據，如果未找到則返回 None
        """
        return self.memory_system.retrieve_memory("tasks", task_id)

    def list_tasks(self, status_filter: Optional[str] = None, 
                  assignee_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        列出任務
        :param status_filter: 狀態過濾器
        :param assignee_filter: 分配者過濾器
        :return: 任務列表
        """
        if status_filter:
            # 使用索引快速查找
            status_index = self.memory_system.retrieve_memory("indexes", "tasks_by_status") or {}
            task_ids = status_index.get(status_filter, [])
        elif assignee_filter:
            # 使用索引快速查找
            assignee_index = self.memory_system.retrieve_memory("indexes", "tasks_by_assignee") or {}
            task_ids = assignee_index.get(assignee_filter, [])
        else:
            # 獲取所有任務
            task_metas = self.memory_system.list_memories("tasks")
            task_ids = [meta['key'] for meta in task_metas]
            
        # 獲取完整的任務數據
        tasks = []
        for task_id in task_ids:
            task_data = self.get_task(task_id)
            if task_data:
                tasks.append(task_data)
                
        return tasks

    def delete_task(self, task_id: str) -> bool:
        """
        刪除任務
        :param task_id: 任務 ID
        :return: 刪除成功返回 True，否則返回 False
        """
        task_data = self.memory_system.retrieve_memory("tasks", task_id)
        if not task_data:
            print(f"[TASK] 未找到任務: {task_id}")
            return False
            
        success = self.memory_system.delete_memory("tasks", task_id)
        if success:
            # 更新索引
            self._update_task_index_on_delete(task_id, task_data)
            print(f"[TASK] 任務已刪除: {task_id}")
            return True
        else:
            print(f"[TASK] 刪除任務失敗: {task_id}")
            return False

    def _update_task_index_on_delete(self, task_id: str, task_data: Dict[str, Any]):
        """刪除任務時更新索引"""
        status = task_data.get("status")
        assignee = task_data.get("assigned_agent")
        
        # 更新 status 索引
        status_index = self.memory_system.retrieve_memory("indexes", "tasks_by_status") or {}
        if status in status_index and task_id in status_index[status]:
            status_index[status].remove(task_id)
            if not status_index[status]:
                del status_index[status]
            self.memory_system.store_memory("indexes", "tasks_by_status", status_index)
        
        # 更新 assignee 索引
        assignee_index = self.memory_system.retrieve_memory("indexes", "tasks_by_assignee") or {}
        if assignee in assignee_index and task_id in assignee_index[assignee]:
            assignee_index[assignee].remove(task_id)
            if not assignee_index[assignee]:
                del assignee_index[assignee]
            self.memory_system.store_memory("indexes", "tasks_by_assignee", assignee_index)

# 為了向後兼容，創建一個全局實例工廠
def get_task_manager(memory_system: MCPMemorySystem) -> TaskManager:
    """獲取 TaskManager 實例"""
    return TaskManager(memory_system)