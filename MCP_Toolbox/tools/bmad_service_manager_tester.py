#!/usr/bin/env python3
"""
測試 BMAD Service Manager 工具 (標準化版本)
用於驗證 BMAD Service Manager 工具的功能。
"""

import sys
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool
from tools.bmad_service_manager import BMADServiceManager

class BMADServiceManagerTester(MCPStandardTool):
    """BMAD Service Manager 測試工具，實現 MCP 標準工具接口"""

    def __init__(self, name: str = "BMAD Service Manager 測試器", description: str = "測試 BMAD Service Manager 工具的功能", config: dict = None):
        """
        初始化工具。
        """
        super().__init__(name, description, config)
        print(f"[TOOL] {self.name} 已創建")

    def initialize(self) -> bool:
        """
        初始化工具。對於此工具，初始化總是成功。
        """
        if self.initialized:
            print(f"[TOOL] {self.name} 已經初始化")
            return True
            
        self.initialized = True
        print(f"[TOOL] {self.name} 初始化成功")
        return True

    def execute(self, task: str, params: dict = None) -> dict:
        """
        執行工具的主要功能：測試 BMAD Service Manager。
        
        參數:
            task (str): 要執行的任務 (此工具忽略此參數)。
            params (dict, optional): 執行參數。
                
        返回:
            dict: 包含測試結果的字典。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        try:
            print("[TOOL] 開始測試 BMAD Service Manager...")
            
            # 獲取 BMAD Service Manager 工具實例
            bmad_manager = BMADServiceManager()
            if not bmad_manager.initialize():
                return {"success": False, "error": "BMAD Service Manager 初始化失敗"}
            
            print("[TOOL] 1. 檢查服務狀態")
            status_result = bmad_manager.execute("status", {})
            print(f"[TOOL] 狀態檢查結果: {status_result}")
            
            # 如果服務未運行，嘗試啟動它
            if status_result["success"] and not status_result["data"]["running"]:
                print("[TOOL] 2. 啟動服務 (開發模式)")
                start_result = bmad_manager.execute("start", {"dev_mode": True})
                print(f"[TOOL] 啟動結果: {start_result}")
                
                # 等待一段時間讓服務啟動
                import time
                print("[TOOL] 等待服務啟動...")
                time.sleep(10)
                
                print("[TOOL] 3. 再次檢查服務狀態")
                status_result = bmad_manager.execute("status", {})
                print(f"[TOOL] 狀態檢查結果: {status_result}")
                
                # 如果服務已啟動，嘗試停止它
                if status_result["success"] and status_result["data"]["running"]:
                    print("[TOOL] 4. 停止服務")
                    stop_result = bmad_manager.execute("stop", {})
                    print(f"[TOOL] 停止結果: {stop_result}")
            
            print("[TOOL] BMAD Service Manager 測試完成")
            
            return {
                "success": True,
                "data": {
                    "message": "BMAD Service Manager 測試完成",
                    "status_check": status_result
                }
            }
            
        except Exception as e:
            error_msg = f"測試 BMAD Service Manager 時發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def cleanup(self) -> bool:
        """
        清理工具資源。
        """
        # 這個工具不需要特殊清理
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

# 為了兼容性，創建一個全局實例 (可選)
bmad_service_manager_tester = BMADServiceManagerTester()

# 測試入口點
if __name__ == "__main__":
    # 僅用於獨立測試此模組
    tester = BMADServiceManagerTester()
    if tester.initialize():
        result = tester.execute("")
        print("測試結果:", result)
    else:
        print("工具初始化失敗")