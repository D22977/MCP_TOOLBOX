#!/usr/bin/env python3
"""
BMAD Service Manager (標準接口實現)
提供對 BMAD API Service 的生命週期管理。
"""

from core.mcp_standard_tool import MCPStandardTool
from typing import Any, Dict, Optional
import subprocess
import requests
import time
import os
import shutil
from pathlib import Path

class BMADServiceManager(MCPStandardTool):
    """BMAD Service Manager，實現標準工具接口"""

    def __init__(self, name: str = "BMAD Service Manager", description: str = "管理 BMAD API Service 的生命週期", config: Optional[Dict[str, Any]] = None):
        super().__init__(name, description, config)
        self.service_process = None
        self.service_url = self.config.get("service_url", "http://localhost:3000")
        # 修正服務目錄路徑，使其指向正確的位置
        self.service_dir = self.config.get("service_dir", "../../bmad-api-service")  # 相對於 tools 目錄
        self.service_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), self.service_dir))
        # 查找 npm 路徑
        self.npm_path = self._find_npm_path()
        print(f"[TOOL] {self.name} 已創建")
        print(f"[TOOL] 服務目錄: {self.service_dir}")
        print(f"[TOOL] 服務 URL: {self.service_url}")
        print(f"[TOOL] npm 路徑: {self.npm_path}")

    def _find_npm_path(self) -> str:
        """查找 npm 的完整路徑"""
        # 首先嘗試在 PATH 中查找
        npm_cmd = shutil.which("npm")
        if npm_cmd:
            return npm_cmd
        
        # 如果在 PATH 中找不到，嘗試常見的安裝路徑
        common_paths = [
            "C:\\Program Files\\nodejs\\npm.cmd",
            "C:\\Program Files (x86)\\nodejs\\npm.cmd",
            "/usr/local/bin/npm",
            "/usr/bin/npm"
        ]
        
        for path in common_paths:
            if os.path.exists(path):
                return path
                
        # 如果都找不到，返回 "npm" 並依賴系統 PATH
        return "npm"

    def initialize(self) -> bool:
        """
        初始化工具。
        """
        if self.initialized:
            print(f"[TOOL] {self.name} 已經初始化")
            return True
            
        # 檢查服務目錄是否存在
        if not os.path.exists(self.service_dir):
            print(f"[TOOL] 錯誤: 服務目錄不存在: {self.service_dir}")
            return False
            
        # 檢查 server.js 是否存在
        server_js_path = os.path.join(self.service_dir, "server.js")
        if not os.path.exists(server_js_path):
            print(f"[TOOL] 錯誤: 未找到 server.js: {server_js_path}")
            return False
            
        # 檢查 npm 是否可用
        try:
            subprocess.run([self.npm_path, "--version"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except (subprocess.CalledProcessError, FileNotFoundError):
            print(f"[TOOL] 錯誤: 無法執行 npm 命令 '{self.npm_path}'。請確保 Node.js 已正確安裝。")
            return False
            
        self.initialized = True
        print(f"[TOOL] {self.name} 初始化成功")
        return True

    def execute(self, task: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        執行 BMAD 服務管理相關操作。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        params = params or {}
        
        try:
            if task == "start":
                dev_mode = params.get("dev_mode", False)
                return self.start_service(dev_mode)
                
            elif task == "stop":
                return self.stop_service()
                
            elif task == "status":
                return self.check_status()
                
            elif task == "restart":
                dev_mode = params.get("dev_mode", False)
                stop_result = self.stop_service()
                if not stop_result["success"]:
                    return stop_result
                # 稍微等待服務完全停止
                time.sleep(2)
                return self.start_service(dev_mode)
                
            else:
                return {"success": False, "error": f"不支援的任務: {task}"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}

    def cleanup(self) -> bool:
        """
        清理資源，嘗試停止服務。
        """
        if self.service_process and self.service_process.poll() is None:
            print(f"[TOOL] 嘗試清理時停止服務...")
            self.stop_service()
            
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

    # --- BMAD Service Management Methods ---
    
    def start_service(self, dev_mode: bool = False) -> Dict[str, Any]:
        """啟動 BMAD API Service"""
        try:
            # 先檢查服務是否已在運行
            status = self.check_status()
            if status["success"] and status["data"]["running"]:
                return {"success": True, "message": "服務已在運行中"}
            
            # 構建命令
            if dev_mode:
                cmd = [self.npm_path, "run", "dev"]
            else:
                cmd = [self.npm_path, "start"]
                
            print(f"[TOOL] 啟動 BMAD API Service: {' '.join(cmd)}")
            
            # 啟動服務進程，確保使用正確的環境變數
            env = os.environ.copy()
            self.service_process = subprocess.Popen(
                cmd,
                cwd=self.service_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                universal_newlines=True,
                env=env  # 傳遞當前環境變數
            )
            
            # 等待一段時間檢查是否啟動成功
            timeout = 30  # 秒
            start_time = time.time()
            while time.time() - start_time < timeout:
                status = self.check_status()
                if status["success"] and status["data"]["running"]:
                    return {"success": True, "message": f"BMAD API Service 已啟動 ({'dev' if dev_mode else 'prod'} mode)"}
                time.sleep(1)
                
            # 如果超時，檢查進程是否仍在運行
            if self.service_process.poll() is None:
                # 進程仍在運行，但可能還未完全啟動
                return {"success": True, "message": f"BMAD API Service 啟動命令已執行，請稍後檢查狀態 ({'dev' if dev_mode else 'prod'} mode)"}
            else:
                # 進程已退出，讀取錯誤輸出
                stdout, stderr = self.service_process.communicate()
                error_msg = stderr or stdout
                return {"success": False, "error": f"啟動失敗: {error_msg}"}
                
        except Exception as e:
            return {"success": False, "error": f"啟動服務時發生錯誤: {e}"}

    def stop_service(self) -> Dict[str, Any]:
        """停止 BMAD API Service"""
        try:
            if not self.service_process:
                # 嘗試通過 API 請求停止服務（如果服務支持）
                try:
                    response = requests.post(f"{self.service_url}/shutdown", timeout=5)
                    if response.status_code == 200:
                        return {"success": True, "message": "服務已通過 API 請求停止"}
                except:
                    pass  # 忽略 API 請求失敗
                    
                # 如果沒有進程對象，檢查服務是否在運行
                status = self.check_status()
                if status["success"] and not status["data"]["running"]:
                    return {"success": True, "message": "服務未在運行"}
                else:
                    return {"success": False, "error": "無法找到正在運行的服務進程"}
            
            # 檢查進程是否仍在運行
            if self.service_process.poll() is not None:
                self.service_process = None
                return {"success": True, "message": "服務進程已停止"}
            
            # 嘗試優雅地終止進程
            self.service_process.terminate()
            
            # 等待進程終止
            try:
                self.service_process.wait(timeout=10)
                self.service_process = None
                return {"success": True, "message": "服務已停止"}
            except subprocess.TimeoutExpired:
                # 如果優雅終止失敗，強制殺死進程
                self.service_process.kill()
                self.service_process.wait()
                self.service_process = None
                return {"success": True, "message": "服務已強制停止"}
                
        except Exception as e:
            return {"success": False, "error": f"停止服務時發生錯誤: {e}"}

    def check_status(self) -> Dict[str, Any]:
        """檢查 BMAD API Service 狀態"""
        try:
            response = requests.get(f"{self.service_url}/status", timeout=5)
            if response.status_code == 200:
                return {
                    "success": True,
                    "data": {
                        "running": True,
                        "status_message": response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text,
                        "service_url": self.service_url
                    }
                }
            else:
                return {
                    "success": True,
                    "data": {
                        "running": False,
                        "status_message": f"收到非 200 狀態碼: {response.status_code}",
                        "service_url": self.service_url
                    }
                }
        except requests.exceptions.ConnectionError:
            return {
                "success": True,
                "data": {
                    "running": False,
                    "status_message": "無法連接到服務",
                    "service_url": self.service_url
                }
            }
        except requests.exceptions.Timeout:
            return {
                "success": True,
                "data": {
                    "running": False,
                    "status_message": "連接超時",
                    "service_url": self.service_url
                }
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"檢查狀態時發生錯誤: {e}"
            }

# 工具實例 (為了兼容舊的導入方式)
bmad_service_manager = BMADServiceManager()