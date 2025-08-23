#!/usr/bin/env python3
"""
任務管理器測試腳本 (修訂版)
"""

import sys
import os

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
    
    print("[TEST] 開始測試任務管理器...")
    
    # 1. 創建任務
    print("\n1. 創建任務...")
    task1_id = task_manager.create_task(
        "實現 ProjectInitializer 模組", 
        "Developer_Agent", 
        "pending",
        {"priority": "high", "story_points": 5}
    )
    print(f"創建任務 1: {task1_id}")
    
    task2_id = task_manager.create_task(
        "開發 Tool Search API 服務", 
        "Backend_Agent", 
        "in_progress",
        {"priority": "medium", "story_points": 8}
    )
    print(f"創建任務 2: {task2_id}")
    
    task3_id = task_manager.create_task(
        "強化記憶系統審計功能", 
        "System_Agent", 
        "pending",
        {"priority": "high", "story_points": 3}
    )
    print(f"創建任務 3: {task3_id}")
    
    # 2. 獲取任務
    print("\n2. 獲取任務...")
    task1 = task_manager.get_task(task1_id)
    print(f"獲取任務 1: {task1}")
    
    # 3. 更新任務狀態
    print("\n3. 更新任務狀態...")
    task_manager.update_task_status(task1_id, "in_progress")
    
    # 4. 分配任務
    print("\n4. 分配任務...")
    task_manager.assign_task(task3_id, "DevOps_Agent")
    
    # 5. 列出任務
    print("\n5. 列出任務...")
    all_tasks = task_manager.list_tasks()
    print(f"所有任務 ({len(all_tasks)}):")
    for task in all_tasks:
        # 確保 task 是一個字典且包含必要的鍵
        if isinstance(task, dict) and 'task_id' in task:
            print(f"  - {task['task_id']}: {task.get('description', 'No description')} [{task.get('status', 'No status')}]")
        else:
            print(f"  - Invalid task data: {task}")
        
    pending_tasks = task_manager.list_tasks(status_filter="pending")
    print(f"\n待處理任務 ({len(pending_tasks)}):")
    for task in pending_tasks:
        if isinstance(task, dict) and 'task_id' in task:
            print(f"  - {task['task_id']}: {task.get('description', 'No description')}")
        
    in_progress_tasks = task_manager.list_tasks(status_filter="in_progress")
    print(f"\n進行中任務 ({len(in_progress_tasks)}):")
    for task in in_progress_tasks:
        if isinstance(task, dict) and 'task_id' in task:
            print(f"  - {task['task_id']}: {task.get('description', 'No description')}")
        
    assigned_tasks = task_manager.list_tasks(assignee_filter="Backend_Agent")
    print(f"\n分配給 Backend_Agent 的任務 ({len(assigned_tasks)}):")
    for task in assigned_tasks:
        if isinstance(task, dict) and 'task_id' in task:
            print(f"  - {task['task_id']}: {task.get('description', 'No description')}")
    
    # 6. 完成任務
    print("\n6. 完成任務...")
    task_manager.update_task_status(task2_id, "completed")
    
    # 7. 再次列出任務
    print("\n7. 更新後的任務列表...")
    completed_tasks = task_manager.list_tasks(status_filter="completed")
    print(f"已完成任務 ({len(completed_tasks)}):")
    for task in completed_tasks:
        if isinstance(task, dict) and 'task_id' in task:
            print(f"  - {task['task_id']}: {task.get('description', 'No description')}")
        
    print("\n[TEST] 任務管理器測試完成。")
    
except Exception as e:
    print(f"[ERROR] 測試任務管理器時發生錯誤: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)