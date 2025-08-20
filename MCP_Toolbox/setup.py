#!/usr/bin/env python3
"""
MCP 工具註冊器
註冊所有 MCP 工具到工具箱，並確保它們實現了標準接口。
"""

import sys
import os
from pathlib import Path

# 添加路徑
sys.path.insert(0, str(Path(__file__).parent))

# 導入工具箱管理器
from core import toolbox_manager

# 導入工具 (確保它們都實現了標準接口)
from tools.excel_processor import excel_processor
from tools.database_manager import database_manager
from tools.mcp_memory_system import mcp_memory_system
from tools.template_engine import template_engine
from tools.ollama_mcp import ollama_mcp

def register_all_tools():
    """註冊所有工具"""
    print("[SETUP] 開始註冊 MCP 工具...")
    
    # 註冊工具 (使用新的標準接口工具實例)
    toolbox_manager.register_tool("excel_processor", excel_processor)
    toolbox_manager.register_tool("database_manager", database_manager)
    toolbox_manager.register_tool("mcp_memory_system", mcp_memory_system)
    toolbox_manager.register_tool("template_engine", template_engine)
    toolbox_manager.register_tool("ollama_mcp", ollama_mcp)
    
    # 注意：舊的 memory_system 已被 mcp_memory_system 取代
    # 如果需要，可以額外註冊舊的實例以保持兼容性，但建議遷移到新的
    # toolbox_manager.register_tool("memory_system", mcp_memory_system) 
    
    print(f"[SETUP] 已註冊 {len(toolbox_manager.list_tools())} 個工具")
    return toolbox_manager

if __name__ == "__main__":
    register_all_tools()