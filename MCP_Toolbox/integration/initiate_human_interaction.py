#!/usr/bin/env python3
"""
啟動與人類的互動流程 (修訂版)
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
    
    # 準備向人類展示的角色選擇提示
    role_selection_prompt = """
歡迎使用 CrewAI-MCP 整合開發環境！
為了更好地協作，請您選擇您希望在本次開發會話中擔任的角色：

1. 專案經理 (Project Manager) 
   職責: 負責整體規劃、任務分配和進度監控。

2. 系統架構師 (System Architect) 
   職責: 負責技術架構設計和技術決策。

3. 開發者 (Developer) 
   職責: 負責程式碼實現和單元測試。

4. 測試工程師 (Tester) 
   職責: 負責測試案例設計和執行。

5. 觀察者 (Observer) 
   職責: 僅觀察開發進程，不直接參與決策。

6. 自定義角色 (Custom) 
   請描述您的角色和職責。

請輸入您的選擇 (1-6): 
"""
    
    # 記錄提示信息到記憶系統
    memory_system.execute("store", {
        "category": "interaction",
        "key": "role_selection_prompt",
        "value": role_selection_prompt,
        "metadata": {
            "description": "Role selection prompt for human interaction",
            "created_by": "initiate_human_interaction.py",
            "importance": 7
        }
    })
    
    # 記錄初始化完成
    completion_log = f"""
人類互動流程初始化完成
====================
完成時間: {datetime.now().isoformat()}
狀態: 成功
詳細信息:
- 角色選擇提示已準備好並存儲到記憶系統
- 等待人類輸入選擇
"""
    
    # 存儲完成日誌
    memory_system.execute("store", {
        "category": "project",
        "key": "human_interaction_initialization_complete",
        "value": completion_log,
        "metadata": {
            "description": "Human interaction initialization completion log",
            "created_by": "initiate_human_interaction.py",
            "importance": 9
        }
    })
    
    print(completion_log)
    print("[SETUP] 人類互動流程初始化完成")
    print("\n[INTERACTION] 現在可以向人類展示以下提示:")
    print(role_selection_prompt)
    
except Exception as e:
    print(f"[ERROR] 初始化人類互動流程時發生錯誤: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)