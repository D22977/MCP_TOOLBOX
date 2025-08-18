#!/usr/bin/env python3
"""
MCP 工具註冊器
註冊所有 MCP 工具到工具箱
"""

import sys
import os
from pathlib import Path

# 添加路徑
sys.path.insert(0, str(Path(__file__).parent))

# 導入工具
from core import toolbox_manager
from tools.excel_processor import excel_processor
from tools.database_manager import database_manager
from tools.memory_system import memory_system
from tools.template_engine import template_engine

def register_all_tools():
    """註冊所有工具"""
    print("[SETUP] 開始註冊 MCP 工具...")
    
    # 註冊工具
    toolbox_manager.register_tool("excel_processor", excel_processor)
    toolbox_manager.register_tool("database_manager", database_manager)
    toolbox_manager.register_tool("memory_system", memory_system)
    toolbox_manager.register_tool("template_engine", template_engine)
    
    print(f"[SETUP] 已註冊 {len(toolbox_manager.list_tools())} 個工具")
    return toolbox_manager

if __name__ == "__main__":
    register_all_tools()