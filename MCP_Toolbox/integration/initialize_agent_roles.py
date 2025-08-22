#!/usr/bin/env python3
"""
創建核心 Agent 角色定義 (修訂版)
"""

import sys
import os
from datetime import datetime

# 添加當前目錄和 MCP_Toolbox 到 Python 路徑
sys.path.insert(0, '.')
sys.path.insert(0, './MCP_Toolbox')

try:
    from MCP_Toolbox.tools.mcp_memory_system import MCPMemorySystem
    
    # 初始化記憶系統
    memory_system = MCPMemorySystem()
    memory_system.initialize()
    
    # 定義核心 Agent 角色
    core_agents = {
        "ProjectManagerAgent": {
            "name": "ProjectManagerAgent",
            "description": "負責整體專案規劃、任務分配和進度監控",
            "responsibilities": [
                "讀取和理解整體開發計畫和目標",
                "創建、優先排序和分配任務給其他 Agent",
                "監控整體進度",
                "識別瓶頸和風險，並觸發相應的行動",
                "與人類進行高層次的溝通，報告進度、請求批准或輸入"
            ],
            "tools_needed": ["mcp_memory_system", "database_manager"],
            "interaction_mode": "high"
        },
        "ArchitectAgent": {
            "name": "ArchitectAgent",
            "description": "負責技術架構和設計",
            "responsibilities": [
                "撰寫和更新架構設計文檔",
                "確保開發遵循既定的架構原則",
                "參與複雜任務的設計階段",
                "審查由其他 Agent 提出的重大技術變更"
            ],
            "tools_needed": ["mcp_memory_system", "template_engine"],
            "interaction_mode": "medium"
        },
        "DeveloperAgent": {
            "name": "DeveloperAgent",
            "description": "執行 TDD 和程式碼實現的主要角色",
            "responsibilities": [
                "查詢分配給自己的任務",
                "閱讀任務定義",
                "執行 TDD 循環 (編寫測試、實現程式碼、重構)",
                "使用 MCP 工具來完成任務",
                "將程式碼和測試結果寫入文件系統或記憶庫",
                "更新任務狀態"
            ],
            "tools_needed": ["mcp_memory_system", "database_manager", "template_engine"],
            "interaction_mode": "low"
        },
        "TesterAgent": {
            "name": "TesterAgent",
            "description": "負責執行測試和品質保證",
            "responsibilities": [
                "執行由 DeveloperAgent 或計畫中定義的測試任務",
                "使用測試工具執行單元、整合和端到端測試",
                "將測試結果記錄到記憶庫",
                "根據測試結果更新相關任務的狀態"
            ],
            "tools_needed": ["mcp_memory_system", "database_manager"],
            "interaction_mode": "low"
        },
        "DocumentationAgent": {
            "name": "DocumentationAgent",
            "description": "負責文件的同步和管理",
            "responsibilities": [
                "持續監聽程式碼倉庫中的變化和記憶庫的更新",
                "同步記憶庫和實體文件",
                "根據記憶庫中的結構化數據生成易於閱讀的報告",
                "提供查詢接口讓其他 Agent 或用戶查詢記憶庫中的信息"
            ],
            "tools_needed": ["mcp_memory_system", "template_engine"],
            "interaction_mode": "low"
        }
    }
    
    # 將角色定義存儲到記憶系統
    for agent_id, agent_data in core_agents.items():
        result = memory_system.execute("store", {
            "category": "agents",
            "key": f"definitions/{agent_id}",
            "value": agent_data,
            "metadata": {
                "description": f"Definition for core agent {agent_id}",
                "created_by": "initialize_agent_roles.py",
                "importance": 8
            }
        })
        
        if result.get("success"):
            print(f"[MEMORY] 成功創建核心 Agent 角色定義: {agent_id}")
        else:
            print(f"[MEMORY] 無法創建核心 Agent 角色定義 '{agent_id}': {result.get('error')}")
    
    # 記錄初始化完成
    completion_log = f"""
核心 Agent 角色定義創建完成
========================
完成時間: {datetime.now().isoformat()}
狀態: 成功
詳細信息:
- ProjectManagerAgent 定義已建立
- ArchitectAgent 定義已建立
- DeveloperAgent 定義已建立
- TesterAgent 定義已建立
- DocumentationAgent 定義已建立
"""
    
    # 存儲完成日誌
    memory_system.execute("store", {
        "category": "project",
        "key": "agent_roles_initialization_complete",
        "value": completion_log,
        "metadata": {
            "description": "Core agent roles initialization completion log",
            "created_by": "initialize_agent_roles.py",
            "importance": 9
        }
    })
    
    print(completion_log)
    print("[SETUP] 核心 Agent 角色定義創建完成")
    
except Exception as e:
    print(f"[ERROR] 創建核心 Agent 角色定義時發生錯誤: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)