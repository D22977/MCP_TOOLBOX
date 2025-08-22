#!/usr/bin/env python3
"""
CrewAI 與 MCP Toolbox 整合專案初始化腳本 (直接導入版)
"""

import sys
import os
from datetime import datetime

# 添加當前目錄和 MCP_Toolbox 到 Python 路徑
sys.path.insert(0, '.')
sys.path.insert(0, './MCP_Toolbox')

try:
    # 直接導入必要的模組
    from MCP_Toolbox.tools.mcp_memory_system import MCPMemorySystem
    from MCP_Toolbox.core.mcp_standard_tool import MCPStandardTool
    
    print("[SETUP] 成功導入 MCP Toolbox 核心模組")
    
    # 初始化記憶系統
    memory_system = MCPMemorySystem()
    # 確保初始化
    memory_system.initialize()
    print("[SETUP] MCPMemorySystem 初始化成功")
    
    # 創建專案啟動日誌
    startup_log = f"""
CrewAI-MCP 整合專案初始化報告
================================
初始化時間: {datetime.now().isoformat()}
狀態: 成功
細節:
- MCP Toolbox 核心模組已加載
- 記憶系統已初始化

下一步:
1. 初始化記憶資料庫結構
2. 創建核心 Agent 角色定義
3. 啟動與人類的互動流程
"""
    
    # 記錄到記憶系統
    result = memory_system.execute("store", {
        "category": "project",
        "key": "initialization_report",
        "value": startup_log
    })
    
    if result.get("success"):
        print("[MEMORY] 專案初始化報告已記錄到 MCP Toolbox 記憶系統")
    else:
        print(f"[MEMORY] 無法記錄初始化報告: {result.get('error')}")
    
    print(startup_log)
    
    # 保存到本地文件作為備份
    with open("PROJECT_INITIALIZATION_REPORT.md", "w", encoding="utf-8") as f:
        f.write(startup_log)
    print("[LOCAL] 專案初始化報告已保存到本地文件: PROJECT_INITIALIZATION_REPORT.md")
    
except Exception as e:
    print(f"[ERROR] 初始化過程中發生錯誤: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)