#!/usr/bin/env python3
"""
Copilot Bridge 腳本 (初版)
將來自 Copilot 的自然語言指令轉換為對 BMAD API Service 或 MCP 工具的調用。

使用方式:
1. Copilot 通過 CLI 調用此腳本，並傳入自然語言指令:
   `python copilot_bridge.py "請讓 Dev agent 執行白板任務 task_003"`

2. 此腳本將指令解析為結構化數據，然後調用 BMAD API。

注意: 這是一個非常基礎的版本，僅供示範。
實際應用中，解析邏輯會更複雜，可能需要調用 LLM。
"""

import sys
import json
import requests
import argparse
import os
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

# 導入 MCP 工具箱 (如果需要直接調用工具)
# from MCP_Toolbox.setup import register_all_tools

# --- 配置 ---
BMAD_API_URL = os.getenv("BMAD_API_URL", "http://localhost:3000")
# --- 配置結束 ---


def simple_parse_nl(nl_input):
    """
    一個非常簡單的自然語言解析器 (僅供示範)。
    實際應用中應使用更強大的方法 (如 LLM)。
    """
    print(f"[BRIDGE] 嘗試解析自然語言指令: '{nl_input}'")
    
    # 非常基礎的關鍵字匹配
    if "dev agent" in nl_input.lower() and "白板任務" in nl_input:
        # 嘗試提取任務 ID (非常基礎的方式)
        import re
        task_id_match = re.search(r'task_(\w+)', nl_input)
        task_id = task_id_match.group(1) if task_id_match else "unknown_task"
        
        return {
            "agent": "BMAD_PM", # 暫時固定為 PM，實際應根據 "dev agent" 解析
            "task": f"執行白板任務 {task_id}",
            "use_llm": True # 假設需要 LLM 能力
        }
    elif "pm agent" in nl_input.lower() and "生成" in nl_input and "prd" in nl_input.lower():
        return {
            "agent": "BMAD_PM",
            "task": "生成一份產品需求文檔 (PRD)",
            "use_llm": True
        }
    elif "ba agent" in nl_input.lower() and "分析" in nl_input:
        return {
            "agent": "BMAD_BA",
            "task": "分析用戶需求",
            "use_llm": True
        }
    else:
        # 無法解析，作為通用任務發送給 PM
        return {
            "agent": "BMAD_PM",
            "task": nl_input, # 直接將原始指令作為任務描述
            "use_llm": True
        }

def dispatch_to_bmad_api(parsed_command):
    """
    將解析後的指令發送到 BMAD API Service。
    """
    print(f"[BRIDGE] 正在向 BMAD API 發送請求: {parsed_command}")
    
    url = f"{BMAD_API_URL}/agents/dispatch"
    payload = {
        "agentName": parsed_command["agent"],
        "task": parsed_command["task"],
        "useLLM": parsed_command.get("use_llm", False)
    }
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        result = response.json()
        print(f"[BRIDGE] BMAD API 請求成功。")
        return result
    except requests.exceptions.RequestException as e:
        error_msg = f"[BRIDGE] 調用 BMAD API 失敗: {e}"
        print(error_msg)
        return {"error": error_msg}
    except json.JSONDecodeError as e:
        error_msg = f"[BRIDGE] 解析 BMAD API 響應失敗: {e}"
        print(error_msg)
        return {"error": error_msg}

def main():
    """
    主函數。
    """
    parser = argparse.ArgumentParser(description="Copilot Bridge: 將自然語言指令轉換為對 BMAD API 的調用。")
    parser.add_argument("nl_command", nargs='?', default="", help="來自 Copilot 的自然語言指令")
    parser.add_argument("--input-file", help="從文件讀取指令 (而非命令行參數)")
    
    args = parser.parse_args()
    
    nl_input = args.nl_command
    
    # 如果提供了文件，則從文件讀取指令
    if args.input_file:
        try:
            with open(args.input_file, 'r', encoding='utf-8') as f:
                nl_input = f.read().strip()
        except Exception as e:
            print(f"[BRIDGE] 讀取輸入文件失敗: {e}")
            sys.exit(1)
            
    if not nl_input:
        print("[BRIDGE] 錯誤: 沒有提供指令。請通過命令行參數或 --input-file 提供指令。")
        sys.exit(1)
        
    # 1. 解析自然語言指令
    parsed_command = simple_parse_nl(nl_input)
    
    # 2. 調度到 BMAD API
    result = dispatch_to_bmad_api(parsed_command)
    
    # 3. 輸出結果 (供 Copilot 讀取)
    print("--- Copilot Bridge 結果 ---")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # 退出碼可以反映執行狀態
    if "error" in result:
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()