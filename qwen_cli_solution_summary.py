#!/usr/bin/env python3
"""
Qwen CLI 問題解決總結報告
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
    
    # 解決方案總結報告
    summary_report = f"""
Qwen CLI 問題解決總結報告
======================
報告時間: {datetime.now().isoformat()}

問題:
----
執行 qwen CLI 時自動跳出 taskkill /IM node.exe /F，立即終止所有 Node.js 程序。

診斷過程:
--------
1. 檢查了 bmad-api-service 和 bmad-mcp-plugin 的配置
2. 檢查了 package.json 中的腳本
3. 檢查了 agentController 的實現
4. 嘗試查找 registry.yaml 或類似配置文件但未找到
5. 檢查了 qwen CLI 的安裝位置
6. 記錄了問題到 MCP Toolbox 記憶系統
7. 移除了 OXYGENT agent 的相關內容
8. 嘗試手動啟動 BMAD API Service
9. 創建了 .qwen 目錄和基本配置文件
10. 創建了 registry.yaml 配置文件
11. 測試了 BMAD API Service 的獨立運行

關鍵發現:
--------
1. BMAD API Service 能夠獨立正常運行和響應請求
2. 問題不在於 BMAD API Service 本身的實現
3. 問題可能在於 Qwen CLI 的配置或 plugin 管理機制
4. 缺少必要的配置文件 (registry.yaml 和 .qwen/settings.json)

解決方案:
--------
1. 創建了 registry.yaml 配置文件，確保沒有不當的 fallback 指令
2. 創建了 .qwen 目錄和基本配置文件 (settings.json)
3. 在配置中啟用了 debug 模式

實施步驟:
--------
1. 創建 registry.yaml:
   - 移除了任何可能導致自動清理的 fallback 指令
   - 添加了 BMAD API Service 的基本配置

2. 創建 .qwen/settings.json:
   - 啟用了 CLI debug 模式
   - 配置了 bmad-mcp-plugin 和 bmad-api-service

3. 測試 BMAD API Service:
   - 確認服務能獨立正常運行
   - 確認狀態端點能正常響應

最終建議:
--------
1. 嘗試使用 qwen CLI 的 debug 模式運行:
   qwen --debug

2. 如果仍有問題，檢查系統進程管理器確認是否有殘留的 node.exe 程序

3. 如果問題持續，嘗試重新安裝 Qwen CLI:
   npm uninstall -g qwen-code
   npm install -g qwen-code

4. 檢查環境變量設置，特別是與 Node.js 和 MCP 相關的變量

預期結果:
--------
通過以上措施，應該能夠:
1. 避免自動執行 taskkill /IM node.exe /F
2. 獲取更詳細的錯誤信息以便進一步診斷
3. 讓 Qwen CLI 正常啟動並與 BMAD API Service 正确交互
"""

    # 儲存到記憶系統
    toolbox.log_usage(
        operation="qwen_cli_solution_summary",
        target="system_diagnostics",
        status="completed",
        details=summary_report
    )
    
    print("[MEMORY] Qwen CLI 問題解決總結報告已記錄到 MCP Toolbox 記憶系統")
    print(f"[TIME] 記錄時間: {datetime.now().isoformat()}")
    print("\n解決方案總結報告:")
    print(summary_report)
    
    # 保存到本地文件
    with open("qwen_cli_solution_summary.txt", "w", encoding="utf-8") as f:
        f.write(f"Qwen CLI 問題解決總結報告 - {datetime.now().isoformat()}\n")
        f.write(summary_report)
    print("[LOCAL] 已在本地創建報告文件: qwen_cli_solution_summary.txt")
    
except Exception as e:
    print(f"[ERROR] 執行過程中發生錯誤: {e}")