#!/usr/bin/env python3
"""
BMAD API Service 啟動腳本 (標準工具實現)
用於手動啟動 BMAD API Service 以進行測試
"""

import subprocess
import sys
import os
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent / "MCP_Toolbox"
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool

class BMADServiceStarter(MCPStandardTool):
    """BMAD Service Starter，實現 MCP 標準工具接口"""

    def __init__(self, name: str = "BMAD Service Starter", description: str = "用於手動啟動 BMAD API Service 以進行測試", config: dict = None):
        """
        初始化工具。
        """
        super().__init__(name, description, config)
        self.service_process = None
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
        執行工具的主要功能：啟動 BMAD API Service。
        
        參數:
            task (str): 要執行的任務 (此工具忽略此參數)。
            params (dict, optional): 執行參數。
                
        返回:
            dict: 包含操作結果的字典。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        try:
            # 定義服務路徑
            service_path = Path(__file__).parent / "bmad-api-service"
            
            # 檢查服務目錄是否存在
            if not service_path.exists():
                return {"success": False, "error": f"找不到 BMAD API Service 目錄: {service_path}"}
            
            # 構造啟動命令
            cmd = ["node", "server.js"]
            
            print(f"[TOOL] 啟動 BMAD API Service...")
            print(f"[TOOL] 服務路徑: {service_path}")
            print(f"[TOOL] 執行命令: {' '.join(cmd)}")
            
            # 啟動服務
            self.service_process = subprocess.Popen(
                cmd,
                cwd=str(service_path),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # 等待一段時間以讓服務啟動
            try:
                stdout, stderr = self.service_process.communicate(timeout=10)
                return {
                    "success": True,
                    "data": {
                        "message": "服務已啟動",
                        "stdout": stdout,
                        "stderr": stderr
                    }
                }
            except subprocess.TimeoutExpired:
                # 如果超時，說明服務可能已在運行
                return {
                    "success": True,
                    "data": {
                        "message": "服務可能已在運行，請檢查 http://localhost:3000/status",
                        "pid": self.service_process.pid
                    }
                }
                
        except Exception as e:
            error_msg = f"啟動服務時發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def cleanup(self) -> bool:
        """
        清理工具資源。
        """
        if self.service_process and self.service_process.poll() is None:
            print(f"[TOOL] 停止 BMAD API Service...")
            self.service_process.terminate()
            try:
                self.service_process.wait(timeout=10)  # 等待最多10秒
                print(f"[TOOL] BMAD API Service 已停止")
            except subprocess.TimeoutExpired:
                self.service_process.kill()
                print(f"[TOOL] BMAD API Service 強制終止")
        
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

# 為了兼容性，創建一個全局實例 (可選)
bmad_service_starter = BMADServiceStarter()

# 測試入口點
if __name__ == "__main__":
    # 僅用於獨立測試此模組
    starter = BMADServiceStarter()
    if starter.initialize():
        result = starter.execute("")
        print("測試結果:", result)
    else:
        print("工具初始化失敗")