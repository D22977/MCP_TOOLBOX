#!/usr/bin/env python3
"""
Ollama MCP 子模組設置腳本 (標準工具實現)
幫助用戶安裝和配置 Ollama 服務。
此版本已轉換為標準的 MCP 工具，並保留了 CLI 功能。
"""

import os
import sys
import platform
import subprocess
import time
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool

class OllamaMCPSetup(MCPStandardTool):
    """Ollama MCP Setup，實現 MCP 標準工具接口"""

    def __init__(self, name: str = "Ollama MCP Setup", description: str = "幫助用戶安裝和配置 Ollama 服務", config: dict = None):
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
        執行工具的主要功能：設置 Ollama MCP 子模組。
        
        參數:
            task (str): 要執行的任務 (此工具忽略此參數)。
            params (dict, optional): 執行參數。
                - 'action' (str): 執行動作 ('install', 'start', 'pull_default_model', 'full_setup')。默認為 'full_setup'。
                
        返回:
            dict: 包含操作結果的字典。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        try:
            # 從參數獲取動作，默認為 'full_setup'
            action = (params or {}).get('action', 'full_setup')
            
            print(f"[TOOL] === Ollama MCP 子模組設置 ({action}) ===")
            
            if action == 'install':
                return self._install_ollama()
            elif action == 'start':
                return self._start_ollama_service()
            elif action == 'pull_default_model':
                return self._pull_default_model()
            elif action == 'full_setup':
                return self._full_setup()
            else:
                return {"success": False, "error": f"不支援的動作: {action}"}
                
        except Exception as e:
            error_msg = f"設置 Ollama MCP 子模組時發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def _install_ollama(self):
        """安裝 Ollama"""
        print("[TOOL] 🔧 檢查是否已安裝 Ollama...")
        if self._check_ollama_installed():
            return {"success": True, "message": "✅ Ollama 已正確安裝"}
        
        print("[TOOL] 📥 正在安裝 Ollama...")
        system = platform.system().lower()
        
        if system == "windows":
            self._install_ollama_windows()
            return {"success": True, "message": "💡 請完成手動安裝後重新運行此腳本"}
        elif system == "darwin":  # macOS
            if not self._install_ollama_macos():
                return {"success": False, "error": "Ollama 安裝失敗"}
        elif system == "linux":
            if not self._install_ollama_linux():
                return {"success": False, "error": "Ollama 安裝失敗"}
        else:
            return {"success": False, "error": f"不支援的操作系統: {system}"}
        
        # 重新檢查安裝
        if not self._check_ollama_installed():
            return {"success": False, "error": "Ollama 安裝失敗，請手動安裝後重試"}
        
        return {"success": True, "message": "✅ Ollama 安裝成功"}

    def _start_ollama_service(self):
        """啟動 Ollama 服務"""
        print("[TOOL] 🚀 啟動 Ollama 服務...")
        try:
            # 在後台啟動 Ollama 服務
            subprocess.Popen(["ollama", "serve"], 
                            stdout=subprocess.DEVNULL, 
                            stderr=subprocess.DEVNULL)
            print("[TOOL] ✅ Ollama 服務啟動命令已發送")
            
            # 等待服務啟動
            print("[TOOL] ⏳ 等待服務啟動 (最多30秒)...")
            time.sleep(5)
            
            # 檢查服務是否運行
            for i in range(5):
                try:
                    result = subprocess.run(["ollama", "list"], 
                                          capture_output=True, text=True, timeout=5)
                    if result.returncode == 0:
                        print("[TOOL] ✅ Ollama 服務已啟動並運行")
                        return {"success": True, "message": "✅ Ollama 服務已啟動並運行"}
                except:
                    pass
                time.sleep(2)
            
            print("[TOOL] ⚠️ Ollama 服務可能仍在啟動中，請稍後再試")
            return {"success": True, "message": "⚠️ Ollama 服務可能仍在啟動中，請稍後再試"}
        except Exception as e:
            error_msg = f"啟動 Ollama 服務時發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def _pull_default_model(self):
        """拉取默認模型"""
        model = os.getenv("OLLAMA_MODEL", "llama3")
        print(f"[TOOL] 📥 拉取默認模型: {model}")
        
        try:
            print(f"[TOOL] ⏳ 正在拉取 {model} 模型，這可能需要一些時間...")
            result = subprocess.run(["ollama", "pull", model], 
                                  capture_output=True, text=True, timeout=300)
            if result.returncode == 0:
                print(f"[TOOL] ✅ {model} 模型拉取成功!")
                return {"success": True, "message": f"✅ {model} 模型拉取成功!"}
            else:
                error_msg = f"模型拉取失敗: {result.stderr}"
                print(f"[TOOL] {error_msg}")
                return {"success": False, "error": error_msg}
        except subprocess.TimeoutExpired:
            print("[TOOL] ⚠️ 模型拉取超時，但可能仍在後台進行")
            return {"success": True, "message": "⚠️ 模型拉取超時，但可能仍在後台進行"}
        except Exception as e:
            error_msg = f"模型拉取過程中發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def _full_setup(self):
        """執行完整設置流程"""
        # 1. 安裝 Ollama
        install_result = self._install_ollama()
        if not install_result["success"]:
            return install_result
        
        # 2. 啟動 Ollama 服務
        start_result = self._start_ollama_service()
        if not start_result["success"]:
            return start_result
        
        # 3. 拉取默認模型
        pull_result = self._pull_default_model()
        if not pull_result["success"]:
            return pull_result
        
        # 4. 完成設置
        return {
            "success": True,
            "message": "🎉 Ollama MCP 子模組設置完成!"
        }

    def _check_ollama_installed(self):
        """檢查是否已安裝 Ollama"""
        try:
            result = subprocess.run(["ollama", "--version"], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                print(f"[TOOL] ✅ Ollama 已安裝: {result.stdout.strip()}")
                return True
            else:
                print("[TOOL] ❌ Ollama 未安裝或無法訪問")
                return False
        except (subprocess.TimeoutExpired, FileNotFoundError):
            print("[TOOL] ❌ Ollama 未安裝或無法訪問")
            return False

    def _install_ollama_windows(self):
        """在 Windows 上安裝 Ollama"""
        print("[TOOL] 🌐 檢測到 Windows 系統")
        print("[TOOL] 💡 請手動下載並安裝 Ollama:")
        print("[TOOL]    1. 訪問 https://ollama.com/download/OllamaSetup.exe")
        print("[TOOL]    2. 下載安裝程序")
        print("[TOOL]    3. 運行安裝程序並按照提示完成安裝")
        print("[TOOL]    4. 重新啟動終端後再次運行此腳本")

    def _install_ollama_macos(self):
        """在 macOS 上安裝 Ollama"""
        print("[TOOL] 🍎 檢測到 macOS 系統")
        
        # 檢查是否安裝了 Homebrew
        try:
            subprocess.run(["brew", "--version"], 
                          capture_output=True, check=True)
            print("[TOOL] ✅ 檢測到 Homebrew，使用 Homebrew 安裝 Ollama...")
            result = subprocess.run(["brew", "install", "ollama"], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("[TOOL] ✅ Ollama 安裝成功!")
                return True
            else:
                error_msg = f"Homebrew 安裝失敗: {result.stderr}"
                print(f"[TOOL] {error_msg}")
                return False
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("[TOOL] 💡 未檢測到 Homebrew，請手動安裝 Ollama:")
            print("[TOOL]    1. 訪問 https://ollama.com")
            print("[TOOL]    2. 點擊 'Download for Mac'")
            print("[TOOL]    3. 下載並運行安裝程序")
            return False

    def _install_ollama_linux(self):
        """在 Linux 上安裝 Ollama"""
        print("[TOOL] 🐧 檢測到 Linux 系統")
        print("[TOOL] 💡 使用官方安裝腳本安裝 Ollama...")
        
        try:
            # 使用 curl 下載並運行安裝腳本
            result = subprocess.run(
                ["curl", "-fsSL", "https://ollama.com/install.sh", "|", "sh"],
                capture_output=True, text=True, shell=True
            )
            if result.returncode == 0:
                print("[TOOL] ✅ Ollama 安裝成功!")
                return True
            else:
                error_msg = f"安裝腳本執行失敗: {result.stderr}"
                print(f"[TOOL] {error_msg}")
                return False
        except Exception as e:
            error_msg = f"安裝過程中發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return False

    def cleanup(self) -> bool:
        """
        清理工具資源。
        """
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

# 為了兼容性，創建一個全局實例 (可選)
ollama_mcp_setup = OllamaMCPSetup()

# 測試入口點
if __name__ == "__main__":
    # 僅用於獨立測試此模組
    setup = OllamaMCPSetup()
    if setup.initialize():
        result = setup.execute("")
        print("測試結果:", result)
    else:
        print("工具初始化失敗")