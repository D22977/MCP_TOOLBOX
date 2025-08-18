#!/usr/bin/env python3
"""
記錄 Qwen CLI 問題到 MCP Toolbox 記憶系統
"""

import sys
import os
from datetime import datetime

# 添加當前目錄到Python路徑
sys.path.insert(0, '.')

try:
    # 導入 MCP Toolbox
    from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager
    
    # 創建工具箱實例
    toolbox = MCPToolboxManager()
    
    # 記錄問題到記憶系統
    problem_description = """
Qwen CLI 問題記錄:
- 問題: 執行 qwen CLI 時自動跳出 taskkill /IM node.exe /F
- 症狀: CLI 執行後立即終止所有 Node.js 程序
- 可能原因: 
  1. 某個 plugin 或 agent crash 觸發了 fallback 機制
  2. registry.yaml 中配置了自動清理指令
  3. Node.js 程序資源衝突
- 已採取行動:
  1. 檢查了 bmad-api-service 和 bmad-mcp-plugin 的配置
  2. 檢查了 package.json 中的腳本
  3. 檢查了 agentController 的實現
  4. 嘗試查找 registry.yaml 或類似配置文件但未找到
  5. 檢查了 qwen CLI 的安裝位置
- 待解決問題:
  1. 未找到 .qwen 設置目錄
  2. 無法確認是否有殘留的 node.exe 程序
  3. 需要進一步排查 plugin 配置
  4. 需要確定是哪個具體的 plugin 或 agent 觸發了這個行為
"""

    # 儲存到記憶系統
    toolbox.log_usage(
        operation="qwen_cli_issue",
        target="system_diagnostics",
        status="recorded",
        details=problem_description
    )
    
    print("[MEMORY] Qwen CLI 問題已記錄到 MCP Toolbox 記憶系統")
    print(f"[TIME] 記錄時間: {datetime.now().isoformat()}")
    
except Exception as e:
    print(f"[ERROR] 無法記錄到記憶系統: {e}")
    # 即使用不了工具箱，也至少在本地留下記錄
    with open("qwen_cli_issue_log.txt", "w", encoding="utf-8") as f:
        f.write(f"Qwen CLI 問題記錄 - {datetime.now().isoformat()}\\n")
        f.write(f"錯誤: {str(e)}\\n")
        f.write(problem_description)
    print("[LOCAL] 已在本地創建備份記錄文件: qwen_cli_issue_log.txt")