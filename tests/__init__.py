#!/usr/bin/env python3
"""
測試套件初始化和配置文件
"""

import sys
import os
from pathlib import Path

# 確保 Python 路徑包含項目根目錄和 MCP_Toolbox
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

print(f"[TEST] 項目根目錄: {project_root}")
print(f"[TEST] MCP_Toolbox 路徑: {mcp_toolbox_path}")

# --- 測試工具函數 ---

def is_bmad_service_running(url="http://localhost:3000/status", timeout=5):
    """
    檢查 BMAD API Service 是否正在運行。
    """
    import requests
    try:
        response = requests.get(url, timeout=timeout)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False

def dispatch_bmad_agent(agent_name, task, use_llm=False, base_url="http://localhost:3000"):
    """
    向 BMAD API Service 發送 agent dispatch 請求。
    """
    import requests
    import json
    
    url = f"{base_url}/agents/dispatch"
    payload = {
        "agentName": agent_name,
        "task": task,
        "useLLM": use_llm
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"[TEST] 調用 BMAD API 失敗: {e}")
        return None

# --- 測試配置 ---

# 測試數據目錄
TEST_DATA_DIR = project_root / "tests" / "data"
TEST_DATA_DIR.mkdir(parents=True, exist_ok=True)

# 測試資料庫路徑
TEST_DB_PATH = TEST_DATA_DIR / "test_memory.db"

# BMAD API 基礎 URL
BMAD_API_BASE_URL = "http://localhost:3000"

print("[TEST] 測試套件初始化完成")