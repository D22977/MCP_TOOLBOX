#!/usr/bin/env python3
"""
LLM Health Check 工具測試腳本 (標準工具實現)
用於測試 LLM Health Check 工具的功能。
此版本已轉換為標準的 MCP 工具，並保留了 CLI 功能。
"""

import sys
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool
from tools.llm_health_check import LLMHealthCheck

class LLMHealthCheckTester(MCPStandardTool):
    """LLM Health Check Tester，實現 MCP 標準工具接口"""

    def __init__(self, name: str = "LLM Health Check Tester", description: str = "測試 LLM Health Check 工具的功能", config: dict = None):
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
        執行工具的主要功能：測試 LLM Health Check 工具。
        
        參數:
            task (str): 要執行的任務 (此工具忽略此參數)。
            params (dict, optional): 執行參數。
                
        返回:
            dict: 包含操作結果的字典。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        try:
            print("[TOOL] === 測試 LLM Health Check 工具 ===")
            
            # 創建工具實例
            health_checker = LLMHealthCheck()
            
            # 初始化工具
            if not health_checker.initialize():
                return {"success": False, "error": "LLM Health Check 工具初始化失敗"}
            
            # 測試 Ollama
            print("[TOOL] 1. 測試 Ollama LLM")
            ollama_result = health_checker.execute("", {"llm_type": "ollama"})
            print(f"[TOOL] Ollama 測試結果: {ollama_result}")
            
            # 測試 Gemini
            print("[TOOL] 2. 測試 Gemini LLM")
            gemini_result = health_checker.execute("", {"llm_type": "gemini"})
            print(f"[TOOL] Gemini 測試結果: {gemini_result}")
            
            return {
                "success": True,
                "message": "LLM Health Check 工具測試完成",
                "data": {
                    "ollama_result": ollama_result,
                    "gemini_result": gemini_result
                }
            }
                
        except Exception as e:
            error_msg = f"測試 LLM Health Check 工具時發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def cleanup(self) -> bool:
        """
        清理工具資源。
        """
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

# 為了兼容性，創建一個全局實例 (可選)
llm_health_check_tester = LLMHealthCheckTester()

# 測試入口點
if __name__ == "__main__":
    # 僅用於獨立測試此模組
    tester = LLMHealthCheckTester()
    if tester.initialize():
        result = tester.execute("")
        print("測試結果:", result)
    else:
        print("工具初始化失敗")