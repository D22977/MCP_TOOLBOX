#!/usr/bin/env python3
"""
Qwen CLI 問題解決方案實施腳本
"""

import sys
import os
from datetime import datetime
from pathlib import Path

# 添加當前目錄到Python路徑
sys.path.insert(0, '.')

try:
    # 導入 MCP Toolbox
    from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager
    
    # 創建工具箱實例
    toolbox = MCPToolboxManager()
    
    # 解決方案實施報告
    solution_report = f"""
Qwen CLI 問題解決方案實施報告
==========================
報告時間: {datetime.now().isoformat()}

問題:
----
執行 qwen CLI 時自動跳出 taskkill /IM node.exe /F，立即終止所有 Node.js 程序。

已實施的解決方案:
--------------
1. 創建了 registry.yaml 配置文件，確保沒有不當的 fallback 指令
2. 創建了 .qwen 目錄和基本配置文件 (settings.json)
3. 在配置中啟用了 debug 模式

實施細節:
--------
1. registry.yaml:
   - 移除了任何可能導致自動清理的 fallback 指令
   - 添加了 BMAD API Service 的基本配置

2. .qwen/settings.json:
   - 啟用了 CLI debug 模式
   - 配置了 bmad-mcp-plugin 和 bmad-api-service

下一步建議:
----------
1. 嘗試使用 qwen CLI 的 debug 模式運行:
   qwen --debug

2. 如果仍有問題，檢查系統進程管理器確認是否有殘留的 node.exe 程序

3. 如果問題持續，嘗試重新安裝 Qwen CLI:
   npm uninstall -g qwen-code
   npm install -g qwen-code

4. 檢查環境變量設置，特別是與 Node.js 和 MCP 相關的變量

預期結果:
--------
通過移除不當的 fallback 指令並啟用 debug 模式，應該能夠:
1. 避免自動執行 taskkill /IM node.exe /F
2. 獲取更詳細的錯誤信息以便進一步診斷
"""

    # 儲存到記憶系統
    toolbox.log_usage(
        operation="qwen_cli_solution_implementation",
        target="system_diagnostics",
        status="completed",
        details=solution_report
    )
    
    print("[MEMORY] Qwen CLI 問題解決方案實施報告已記錄到 MCP Toolbox 記憶系統")
    print(f"[TIME] 記錄時間: {datetime.now().isoformat()}")
    print("\n解決方案實施報告:")
    print(solution_report)
    
    # 保存到本地文件
    with open("qwen_cli_solution_report.txt", "w", encoding="utf-8") as f:
        f.write(f"Qwen CLI 問題解決方案實施報告 - {datetime.now().isoformat()}\n")
        f.write(solution_report)
    print("[LOCAL] 已在本地創建報告文件: qwen_cli_solution_report.txt")
    
except Exception as e:
    print(f"[ERROR] 執行過程中發生錯誤: {e}")