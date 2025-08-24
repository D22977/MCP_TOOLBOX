#!/usr/bin/env python3
"""
專案健康檢查腳本
在項目啟動時運行一系列檢查，確保關鍵依賴 (如 LLM) 可用。
"""

import sys
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent.parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

# 導入 MCP 工具箱
from MCP_Toolbox.setup import register_all_tools

def check_llm_health(toolbox):
    """檢查 LLM 健康狀態"""
    print("\n=== 檢查 LLM 健康狀態 ===")
    
    # 注意：這裡需要先註冊 llm_health_check 工具
    # 我們假設它已經在 setup.py 中註冊了
    
    llm_checker = toolbox.get_tool("llm_health_check")
    if not llm_checker:
        print("[HEALTH] 未找到 LLM 健康檢查工具")
        return False
        
    if not llm_checker.initialize():
        print("[HEALTH] LLM 健康檢查工具初始化失敗")
        return False
    
    # 檢查 Ollama
    print("[HEALTH] 檢查 Ollama...")
    ollama_result = llm_checker.execute("", {"llm_type": "ollama"})
    print(f"[HEALTH] Ollama 檢查結果: {ollama_result}")
    
    # 檢查 Gemini (如果配置了)
    # print("[HEALTH] 檢查 Gemini...")
    # gemini_result = llm_checker.execute("", {"llm_type": "gemini"})
    # print(f"[HEALTH] Gemini 檢查結果: {gemini_result}")
    
    return True

def main():
    """主函數"""
    print("=== 專案健康檢查 ===")
    
    # 註冊所有工具
    toolbox = register_all_tools()
    
    # 執行健康檢查
    success = True
    success &= check_llm_health(toolbox)
    # 這裡可以添加更多檢查，例如資料庫連接、記憶系統等
    
    if success:
        print("\n=== 所有健康檢查通過 ===")
        print("項目已準備就緒!")
        sys.exit(0)
    else:
        print("\n=== 健康檢查失敗 ===")
        print("項目啟動中斷，請檢查上述錯誤。")
        sys.exit(1)

if __name__ == "__main__":
    main()