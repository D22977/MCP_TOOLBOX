#!/usr/bin/env python3
"""
將系統合併計畫，作為一個新的專案記憶，記錄到 MCP_Toolbox 中
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# 假設我們在 c:\dev 下執行
sys.path.insert(0, str(Path(__file__).parent))

from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager

def main():
    """主函數"""
    print("📝 正在記錄新的架構決策...")
    
    toolbox = MCPToolboxManager()
    
    merge_plan_memory = {
        "memory_type": "architecture_decision",
        "decision_id": f"decision_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "summary": "將 OxyGent MAS 整合到 EnhancedDatabaseSystem 中，實現統一入口",
        "details": {
            "core_principle": "EnhancedDatabaseSystem 作為根容器，OxyGent MAS 作為其內部的、可被調用的智能執行器。",
            "action_plan": [
                "1. 移除所有獨立的、用於啟動 OxyGent 的橋接腳本。",
                "2. 修改 EnhancedDatabaseSystem，在其中初始化並管理一個 MAS 的實例。",
                "3. 在 EnhancedDatabaseSystem 的互動式選單中，添加一個新的選項，用來觸發 MAS 的 chat_with_agent 方法。",
                "4. 確保所有的系統交互，都通過 EnhancedDatabaseSystem 這個唯一的入口來進行。"
            ],
            "expected_outcome": "一個統一的、單一入口的、功能完備的『人類監督下的自主代理系統』。"
        }
    }
    
    # 我們需要一個方法來存儲這種結構化的記憶。
    # 假設有一個名為 store_memory 的方法。
    # toolbox.store_memory("architecture", "system_merge_plan", merge_plan_memory)
    
    # 由於沒有現成的 store_memory 方法，我們將使用 log_usage 來間接地記錄。
    toolbox.log_usage(
        operation="record_architecture_decision",
        target="SYSTEM_MERGE_PLAN",
        status="success",
        details=json.dumps(merge_plan_memory, ensure_ascii=False, indent=2)
    )
    
    print("✅ 架構決策已成功記錄！")

if __name__ == "__main__":
    main()