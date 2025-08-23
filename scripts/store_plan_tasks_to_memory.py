#!/usr/bin/env python3
"""
將詳細計畫中的任務存儲到 MCP 記憶系統的腳本
"""

import sys
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

from MCP_Toolbox.tools.mcp_memory_system import MCPMemorySystem

# 詳細的任務列表 (從計畫文件中提取)
TASKS = [
    {
        "key": "task_memory_query_builder",
        "value": {
            "name": "實現複雜查詢構建器",
            "description": "開發 QueryBuilder 類，提供 Fluent API 來構建複雜的記憶查詢。",
            "milestone": "Milestone 1",
            "status": "todo"
        },
        "metadata": {"importance": 8, "assigned_to": "Developer"}
    },
    {
        "key": "task_memory_events",
        "value": {
            "name": "實現事件驅動機制",
            "description": "在 EnhancedMCPMemorySystem 中實現觀察者模式，當記憶變更時發布事件。",
            "milestone": "Milestone 1",
            "status": "todo"
        },
        "metadata": {"importance": 7, "assigned_to": "Developer"}
    },
    {
        "key": "task_memory_transactions",
        "value": {
            "name": "實現事務支持",
            "description": "為 EnhancedMCPMemorySystem 添加事務方法。",
            "milestone": "Milestone 1",
            "status": "todo"
        },
        "metadata": {"importance": 6, "assigned_to": "Developer"}
    },
    {
        "key": "task_role_template_schema",
        "value": {
            "name": "設計角色模板數據結構",
            "description": "定義角色模板的 JSON Schema。",
            "milestone": "Milestone 2",
            "status": "todo"
        },
        "metadata": {"importance": 9, "assigned_to": "System Architect"}
    },
    {
        "key": "task_role_template_manager",
        "value": {
            "name": "實現 RoleTemplateManager 工具",
            "description": "開發 RoleTemplateManager 工具，實現存儲、檢索、驗證功能。",
            "milestone": "Milestone 2",
            "status": "todo"
        },
        "metadata": {"importance": 8, "assigned_to": "Developer"}
    },
    {
        "key": "task_role_behaviors",
        "value": {
            "name": "實現角色行為定義",
            "description": "在角色模板中定義基於記憶狀態的動態行為規則。",
            "milestone": "Milestone 2",
            "status": "todo"
        },
        "metadata": {"importance": 7, "assigned_to": "Developer"}
    },
    {
        "key": "task_role_executor",
        "value": {
            "name": "實現 RoleExecutor 核心邏輯",
            "description": "開發 RoleExecutor，實現實例化、上下文注入、工具調用。",
            "milestone": "Milestone 3",
            "status": "todo"
        },
        "metadata": {"importance": 9, "assigned_to": "Developer"}
    },
    {
        "key": "task_context_injection",
        "value": {
            "name": "實現上下文注入邏輯",
            "description": "開發從記憶系統檢索並注入上下文的邏輯。",
            "milestone": "Milestone 3",
            "status": "todo"
        },
        "metadata": {"importance": 8, "assigned_to": "Developer"}
    },
    {
        "key": "task_dynamic_behavior",
        "value": {
            "name": "實現動態行為調整",
            "description": "在 RoleExecutor 中實現根據記憶狀態調整行為的邏輯。",
            "milestone": "Milestone 3",
            "status": "todo"
        },
        "metadata": {"importance": 7, "assigned_to": "Developer"}
    },
    {
        "key": "task_multi_agent_coordinator",
        "value": {
            "name": "實現 MultiAgentCoordinator",
            "description": "開發 MultiAgentCoordinator，與 BMAD API Service 集成。",
            "milestone": "Milestone 4",
            "status": "todo"
        },
        "metadata": {"importance": 9, "assigned_to": "System Architect"}
    },
    {
        "key": "task_task_routing",
        "value": {
            "name": "實現任務路由邏輯",
            "description": "根據任務描述和記憶中的上下文，智能選擇角色。",
            "milestone": "Milestone 4",
            "status": "todo"
        },
        "metadata": {"importance": 8, "assigned_to": "Developer"}
    },
    {
        "key": "task_multi_role_collaboration",
        "value": {
            "name": "實現多角色協作流程",
            "description": "定義和實現多個角色協同完成複雜任務的流程。",
            "milestone": "Milestone 4",
            "status": "todo"
        },
        "metadata": {"importance": 8, "assigned_to": "Developer"}
    },
    {
        "key": "task_test_memory_enhancements",
        "value": {
            "name": "為增強記憶系統編寫單元測試",
            "description": "為 EnhancedMCPMemorySystem 的新功能編寫單元測試。",
            "milestone": "Milestone 5",
            "status": "todo"
        },
        "metadata": {"importance": 6, "assigned_to": "QA Engineer"}
    },
    {
        "key": "task_test_role_system",
        "value": {
            "name": "為角色模板系統編寫單元測試",
            "description": "為 RoleTemplateManager 和 RoleExecutor 編寫單元測試。",
            "milestone": "Milestone 5",
            "status": "todo"
        },
        "metadata": {"importance": 6, "assigned_to": "QA Engineer"}
    },
    {
        "key": "task_test_integration",
        "value": {
            "name": "編寫整合測試",
            "description": "編寫測試用例，驗證角色系統與記憶系統、BMAD 系統的整合。",
            "milestone": "Milestone 5",
            "status": "todo"
        },
        "metadata": {"importance": 7, "assigned_to": "QA Engineer"}
    }
]

def main():
    """主函數"""
    print("=== 將詳細計畫任務存儲到 MCP 記憶系統 ===")
    
    # 創建記憶系統實例並初始化
    memory_system = MCPMemorySystem()
    if not memory_system.initialize():
        print("記憶系統初始化失敗")
        sys.exit(1)
        
    print("記憶系統初始化成功")
    
    # 存儲所有任務
    category = "project/tasks"
    success_count = 0
    for task in TASKS:
        success = memory_system.store_memory(
            category=category,
            key=task["key"],
            value=task["value"],
            metadata=task["metadata"]
        )
        if success:
            print(f"  [OK] 已存儲任務: {task['value']['name']}")
            success_count += 1
        else:
            print(f"  [ERROR] 存儲任務失敗: {task['value']['name']}")
            
    print(f"\n總共存儲了 {success_count}/{len(TASKS)} 個任務。")

if __name__ == "__main__":
    main()