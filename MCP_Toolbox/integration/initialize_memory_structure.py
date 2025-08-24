#!/usr/bin/env python3
"""
初始化記憶資料庫結構 (修訂版)
"""

import sys
import os
from datetime import datetime

# 添加當前目錄到 Python 路徑
sys.path.insert(0, '.')

try:
    from tools.mcp_memory_system import MCPMemorySystem
    
    # 初始化記憶系統
    memory_system = MCPMemorySystem()
    if not memory_system.initialize():
        raise Exception("記憶系統初始化失敗")
    
    # 定義記憶資料庫的初始結構
    initial_structure = {
        "project_info": {
            "name": "MCP Toolbox Project",
            "version": "1.0.0",
            "description": "MCP Toolbox 專案"
        },
        "design": {
            "architecture": {},
            "tdd_plan": {},
            "test_plan": {}
        },
        "development": {
            "sprints": {},
            "current_sprint": None
        },
        "tasks": {
            "definitions": {},
            "status": {},
            "history": {},
            "backlog": [],
            "sprint_X": []  # X 將被替換為實際的 Sprint 編號
        },
        "agents": {
            "definitions": {},
            "status": {}
        },
        "tools": {
            "registry": {},
            "integration_status": {}
        },
        "testing": {
            "reports": {
                "latest": None
            },
            "coverage": {}
        },
        "deployment": {
            "stages": {
                "dev": {"status": "planning"},
                "prod": {"status": "planning"}
            }
        },
        "indexes": {
            "tasks_by_status": {},
            "tasks_by_assignee": {},
            "docs_by_type": {}
        }
    }
    
    # 將初始結構存儲到記憶系統
    for category, data in initial_structure.items():
        result = memory_system.execute("store", {
            "category": "memory_structure",
            "key": category,
            "value": data,
            "metadata": {
                "description": f"Initial structure for {category}",
                "created_by": "initialization_script",
                "importance": 10
            }
        })
        
        if result.get("success"):
            print(f"[MEMORY] 成功初始化記憶結構: {category}")
        else:
            print(f"[MEMORY] 無法初始化記憶結構 '{category}': {result.get('error')}")
    
    # 記錄初始化完成
    completion_log = f"""
記憶資料庫結構初始化完成
========================
完成時間: {datetime.now().isoformat()}
狀態: 成功
詳細信息:
- 專案基本信息已建立
- 設計文檔結構已建立
- 開發流程結構已建立
- 任務管理結構已建立
- Agent 管理結構已建立
- 工具管理結構已建立
- 測試管理結構已建立
- 部署管理結構已建立
- 索引結構已建立
"""
    
    # 存儲完成日誌
    result = memory_system.execute("store", {
        "category": "project",
        "key": "memory_initialization_complete",
        "value": completion_log,
        "metadata": {
            "description": "Memory database structure initialization completion log",
            "created_by": "initialize_memory_structure.py",
            "importance": 9
        }
    })
    
    if result.get("success"):
        print(completion_log)
        print("[SETUP] 記憶資料庫結構初始化完成")
    else:
        print(f"[SETUP] 無法存儲初始化完成日誌: {result.get('error')}")
    
except Exception as e:
    print(f"[ERROR] 初始化記憶資料庫結構時發生錯誤: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)