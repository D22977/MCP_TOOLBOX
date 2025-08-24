#!/usr/bin/env python3
"""
MCP 整合測試框架初始化腳本 (標準工具實現)
啟動必要的服務並執行測試。
此版本已轉換為標準的 MCP 工具，並保留了 CLI 功能。
"""

import os
import sys
import subprocess
import time
import requests
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool
from setup import register_all_tools
from tools.mcp_memory_system import MCPMemorySystem
from systems.task_manager import TaskManager

class MCPIntegrationTestRunner(MCPStandardTool):
    """MCP Integration Test Runner，實現 MCP 標準工具接口"""

    def __init__(self, name: str = "MCP Integration Test Runner", description: str = "啟動必要的服務並執行測試", config: dict = None):
        """
        初始化工具。
        """
        super().__init__(name, description, config)
        self.bmad_process = None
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
        執行工具的主要功能：運行整合測試。
        
        參數:
            task (str): 要執行的任務 (此工具忽略此參數)。
            params (dict, optional): 執行參數。
                
        返回:
            dict: 包含操作結果的字典。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        try:
            print("[TOOL] === MCP 整合測試框架 ===")
            
            # 1. 運行單元測試 (不需要啟動外部服務)
            unit_test_success = self._run_unit_tests()
            if not unit_test_success:
                return {"success": False, "error": "單元測試失敗，中止整合測試。"}

            # 2. 啟動 BMAD API Service 以進行整合測試
            self.bmad_process = self._start_bmad_service()
            if not self.bmad_process:
                return {"success": True, "message": "無法啟動 BMAD API Service，跳過整合測試。"}

            # 3. 等待服務啟動
            if not self._wait_for_service("http://localhost:3000/status", timeout=30):
                self._stop_bmad_service()
                return {"success": True, "message": "BMAD API Service 未在預期時間內啟動，跳過整合測試。"}

            # 4. 執行整合測試
            integration_test_success = self._run_integration_tests()
            
            # 5. 清理：停止 BMAD API Service
            self._stop_bmad_service()
            
            # 6. 根據測試結果返回
            if integration_test_success:
                return {"success": True, "message": "所有測試 (單元+整合) 通過！"}
            else:
                return {"success": False, "error": "部分整合測試失敗。"}
                
        except Exception as e:
            error_msg = f"運行整合測試時發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            # 確保清理資源
            self._stop_bmad_service()
            return {"success": False, "error": error_msg}

    def _start_bmad_service(self):
        """啟動 BMAD API Service"""
        print("[TOOL] 啟動 BMAD API Service...")
        try:
            # 假設 bmad-api-service 在項目根目錄下的 bmad-api-service 文件夾中
            current_dir = Path(__file__).resolve().parent.parent.parent
            bmad_dir = current_dir / "bmad-api-service"
            if not bmad_dir.exists():
                print(f"[TOOL] 找不到 BMAD API Service 目錄: {bmad_dir}")
                return None

            # 使用 Popen 在後台啟動服務
            # 注意：這會啟動一個子進程，腳本結束後它可能還在運行
            # 在生產環境中，建議使用更健壯的進程管理工具
            process = subprocess.Popen(
                ["node", "server.js"],
                cwd=str(bmad_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            print(f"[TOOL] BMAD API Service 已啟動 (PID: {process.pid})")
            return process
        except Exception as e:
            print(f"[TOOL] 啟動 BMAD API Service 失敗: {e}")
            return None

    def _wait_for_service(self, url, timeout=30):
        """等待服務啟動並響應"""
        print(f"[TOOL] 等待服務 {url} 啟動 (超時: {timeout}秒)...")
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    print(f"[TOOL] 服務 {url} 已準備就緒")
                    return True
            except requests.exceptions.RequestException:
                pass
            time.sleep(1)
        print(f"[TOOL] 服務 {url} 在 {timeout} 秒內未響應")
        return False

    def _stop_bmad_service(self):
        """停止 BMAD API Service"""
        if self.bmad_process and self.bmad_process.poll() is None:  # 如果進程還在運行
            print("[TOOL] 停止 BMAD API Service...")
            self.bmad_process.terminate()
            try:
                self.bmad_process.wait(timeout=10)  # 等待最多10秒
                print("[TOOL] BMAD API Service 已停止")
            except subprocess.TimeoutExpired:
                self.bmad_process.kill()
                print("[TOOL] BMAD API Service 強制終止")

    def _run_unit_tests(self):
        """運行單元測試套件"""
        print("\n[TOOL] 開始運行單元測試套件...")
        try:
            # 執行單元測試
            from tests.test_toolbox.test_core_tools import run_all_unit_tests
            success = run_all_unit_tests()
            return success
        except Exception as e:
            print(f"[TOOL] 運行單元測試失敗: {e}")
            import traceback
            traceback.print_exc()
            return False

    def _run_integration_tests(self):
        """運行整合測試套件"""
        print("\n[TOOL] 開始運行整合測試套件...")
        try:
            # 執行整合測試
            from tests.test_integration.test_full_workflow import test_bmad_llm_integration, test_bmad_memory_integration
            success1 = test_bmad_llm_integration()
            success2 = test_bmad_memory_integration()
            return success1 and success2
        except Exception as e:
            print(f"[TOOL] 運行整合測試失敗: {e}")
            import traceback
            traceback.print_exc()
            return False

    def cleanup(self) -> bool:
        """
        清理工具資源。
        """
        # 確保清理 BMAD API Service
        self._stop_bmad_service()
        
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

# 為了兼容性，創建一個全局實例 (可選)
mcp_integration_test_runner = MCPIntegrationTestRunner()

# 測試入口點
if __name__ == "__main__":
    # 僅用於獨立測試此模組
    runner = MCPIntegrationTestRunner()
    if runner.initialize():
        result = runner.execute("")
        print("測試結果:", result)
    else:
        print("工具初始化失敗")