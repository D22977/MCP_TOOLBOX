#!/usr/bin/env python3
"""
LLM Health Check 工具測試腳本
用於測試 LLM Health Check 工具的功能。
"""

import sys
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

from tools.llm_health_check import LLMHealthCheck

def test_llm_health_check():
    """測試 LLM Health Check 工具"""
    print("[TEST] 開始測試 LLM Health Check 工具...")
    
    # 創建工具實例
    health_checker = LLMHealthCheck()
    
    # 初始化工具
    if not health_checker.initialize():
        print("[TEST] 錯誤: LLM Health Check 工具初始化失敗")
        return
    
    # 測試 Ollama
    print("[TEST] 1. 測試 Ollama LLM")
    ollama_result = health_checker.execute("", {"llm_type": "ollama"})
    print(f"[TEST] Ollama 測試結果: {ollama_result}")
    
    # 測試 Gemini
    print("[TEST] 2. 測試 Gemini LLM")
    gemini_result = health_checker.execute("", {"llm_type": "gemini"})
    print(f"[TEST] Gemini 測試結果: {gemini_result}")
    
    print("[TEST] LLM Health Check 工具測試完成")

if __name__ == "__main__":
    test_llm_health_check()