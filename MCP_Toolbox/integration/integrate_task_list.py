#!/usr/bin/env python3
"""
整合昨日任務清單到記憶系統
"""

import sys
import os
import json
from datetime import datetime

# 添加當前目錄到 Python 路徑
sys.path.insert(0, '.')

try:
    from tools.mcp_memory_system import mcp_memory_system
    from systems.task_manager import TaskManager
    
    # 初始化記憶系統
    if not mcp_memory_system.initialized:
        mcp_memory_system.initialize()
        
    # 創建任務管理器
    task_manager = TaskManager(mcp_memory_system)
    
    print("[INTEGRATION] 開始整合昨日任務清單...")
    
    # 讀取昨日的任務清單
    # 修正文件路徑
    task_list_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'project_task_list.json')
    if not os.path.exists(task_list_path):
        raise FileNotFoundError(f"任務清單文件未找到: {task_list_path}")
        
    with open(task_list_path, 'r', encoding='utf-8') as f:
        task_data = json.load(f)
    
    print(f"[INTEGRATION] 讀取到 {len(task_data.get('tasks', []))} 個任務")
    
    # 將任務清單中的任務整合到記憶系統
    integrated_count = 0
    for task in task_data.get('tasks', []):
        task_id = task.get('id')
        if not task_id:
            print(f"[INTEGRATION] 跳過無效任務: {task}")
            continue
            
        # 檢查任務是否已存在
        existing_task = task_manager.get_task(task_id)
        if existing_task:
            print(f"[INTEGRATION] 任務 {task_id} 已存在，跳過")
            continue
            
        # 創建新任務
        try:
            # 轉換狀態
            status_mapping = {
                "todo": "pending",
                "in_progress": "in_progress",
                "completed": "completed"
            }
            initial_status = status_mapping.get(task.get('status', 'pending'), 'pending')
            
            # 準備元數據
            metadata = {
                "story_points": task.get('story_points', 0),
                "source": "project_task_list.json"
            }
            
            # 創建任務
            new_task_id = task_manager.create_task(
                task.get('title', '') + ': ' + task.get('description', ''), 
                task.get('assignee', 'unassigned'), 
                initial_status,
                metadata
            )
            
            # 如果任務已完成，更新其完成時間
            if initial_status == "completed" and task.get('completed_at'):
                # 這裡簡化處理，實際應用中可能需要額外的字段來存儲完成時間
                task_manager.update_task_status(new_task_id, "completed")
                
            print(f"[INTEGRATION] 已整合任務: {task_id} ({new_task_id})")
            integrated_count += 1
            
        except Exception as e:
            print(f"[INTEGRATION] 整合任務 {task_id} 時發生錯誤: {e}")
    
    # 記錄整合完成
    completion_log = {
        "event": "task_list_integration",
        "source": "data/project_task_list.json",
        "integrated_count": integrated_count,
        "timestamp": datetime.now().isoformat()
    }
    
    mcp_memory_system.store_memory(
        "project_logs", 
        f"task_list_integration_{datetime.now().strftime('%Y%m%d_%H%M%S')}", 
        completion_log,
        metadata={"description": "Task list integration log", "importance": 7}
    )
    
    print(f"[INTEGRATION] 任務清單整合完成，共整合 {integrated_count} 個任務")
    
except Exception as e:
    print(f"[ERROR] 整合任務清單時發生錯誤: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)