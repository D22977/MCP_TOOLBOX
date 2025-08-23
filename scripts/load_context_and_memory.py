#!/usr/bin/env python3
"""
專案啟動入口腳本
整合 Cotext7 (工具箱檢查) 和 Load Memory 功能
"""

import sys
import os
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

# 導入 MCP 工具箱
from MCP_Toolbox.setup import register_all_tools
from MCP_Toolbox.tools.mcp_memory_system import MCPMemorySystem

def check_toolbox():
    """檢查工具箱並列出所有可用工具"""
    print("=== Cotext7: 工具箱檢查 ===")
    
    # 註冊所有工具
    toolbox = register_all_tools()
    
    # 列出所有工具
    print("\n可用工具列表:")
    available_tools = toolbox.list_tools()
    for tool_id in available_tools:
        tool_instance = toolbox.get_tool(tool_id)
        status = "已初始化" if getattr(tool_instance, 'initialized', False) else "未初始化"
        print(f"   - {tool_id} ({status})")
        
    return toolbox

def load_memory():
    """載入並顯示記憶系統中的記憶"""
    print("\n=== Load Memory: 記憶系統 ===")
    
    # 創建記憶系統實例並初始化
    memory_system = MCPMemorySystem()
    if memory_system.initialize():
        print("記憶系統初始化成功")
        
        # 列出所有記憶
        memories = memory_system.list_memories()
        if memories:
            print(f"\n找到 {len(memories)} 條記憶:")
            for memory in memories:
                print(f"   - {memory['category']}/{memory['key']}")
                # 顯示元數據中的重要性
                importance = memory['metadata'].get('importance', 'N/A')
                if importance != 'N/A':
                    print(f"     重要性: {importance}")
        else:
            print("\n記憶系統中沒有記憶。")
            
        # 搜尋高重要性的記憶 (例如 importance >= 5)
        high_imp_memories = memory_system.search_memories("", min_importance=5)
        if high_imp_memories:
            print(f"\n高重要性記憶 (重要性 >= 5):")
            for memory in high_imp_memories[:5]:  # 只顯示前5條
                print(f"   - {memory['category']}/{memory['key']}: {memory['value']}")
                print(f"     重要性: {memory['metadata'].get('importance', 'N/A')}")
        else:
            print("\n沒有找到高重要性記憶。")
    else:
        print("記憶系統初始化失敗")

def main():
    """主函數"""
    print("專案啟動入口 - 整合 Cotext7 和 Load Memory")
    
    # 1. 執行 Cotext7: 工具箱檢查
    toolbox = check_toolbox()
    
    # 2. 執行 Load Memory: 記憶載入
    load_memory()
    
    print("\n=== 啟動流程完成 ===")

if __name__ == "__main__":
    main()