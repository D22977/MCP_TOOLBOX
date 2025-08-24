#!/usr/bin/env python3
"""
測試 BMAD Service Manager 工具
"""

import sys
import os
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

# 導入核心模組
from setup import register_all_tools

def test_bmad_service_manager():
    """測試 BMAD Service Manager"""
    print("[TEST] 測試 BMAD Service Manager...")
    
    # 初始化工具箱
    toolbox = register_all_tools()
    
    # 獲取 BMAD Service Manager 工具實例
    bmad_manager = toolbox.get_tool("bmad_service_manager")
    if not bmad_manager:
        print("[TEST] 錯誤: 找不到 BMAD Service Manager 工具")
        return
    
    if not bmad_manager.initialized and not bmad_manager.initialize():
        print("[TEST] 錯誤: BMAD Service Manager 初始化失敗")
        return
    
    print("[TEST] 1. 檢查服務狀態")
    status_result = bmad_manager.execute("status", {})
    print(f"[TEST] 狀態檢查結果: {status_result}")
    
    # 如果服務未運行，嘗試啟動它
    if status_result["success"] and not status_result["data"]["running"]:
        print("[TEST] 2. 啟動服務 (開發模式)")
        start_result = bmad_manager.execute("start", {"dev_mode": True})
        print(f"[TEST] 啟動結果: {start_result}")
        
        # 等待一段時間讓服務啟動
        import time
        print("[TEST] 等待服務啟動...")
        time.sleep(10)
        
        print("[TEST] 3. 再次檢查服務狀態")
        status_result = bmad_manager.execute("status", {})
        print(f"[TEST] 狀態檢查結果: {status_result}")
        
        # 如果服務已啟動，嘗試停止它
        if status_result["success"] and status_result["data"]["running"]:
            print("[TEST] 4. 停止服務")
            stop_result = bmad_manager.execute("stop", {})
            print(f"[TEST] 停止結果: {stop_result}")
    
    print("[TEST] BMAD Service Manager 測試完成")

if __name__ == "__main__":
    test_bmad_service_manager()