#!/usr/bin/env python3
"""
專案啟動入口腳本 (增強版)
整合 Cotext7 (工具箱檢查)、Load Memory 功能，並增加記憶檢索和工具調用示例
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

def load_and_search_memory():
    """載入並顯示記憶系統中的記憶，並進行搜尋"""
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
            
        # 搜尋特定關鍵字的記憶
        project_memories = memory_system.search_memories("project")
        if project_memories:
            print(f"\n與 'project' 相關的記憶:")
            for memory in project_memories:
                print(f"   - {memory['category']}/{memory['key']}: {memory['value']}")
        else:
            print("\n沒有找到與 'project' 相關的記憶。")
            
        return memory_system
    else:
        print("記憶系統初始化失敗")
        return None

def demonstrate_tool_usage(toolbox, memory_system):
    """演示工具調用和記憶檢索"""
    print("\n=== 工具調用和記憶檢索示例 ===")
    
    # 1. 使用記憶系統工具檢索特定記憶
    print("\n1. 檢索特定記憶 'project/name':")
    result = memory_system.execute("retrieve", {"category": "project", "key": "name"})
    if result["success"]:
        print(f"   專案名稱: {result['data']}")
    else:
        print(f"   檢索失敗: {result.get('error')}")
        
    # 2. 使用工具箱獲取記憶工具並檢索
    print("\n2. 通過工具箱獲取記憶工具並檢索 'project/version':")
    mcp_memory_tool = toolbox.get_tool("mcp_memory_system")
    if mcp_memory_tool and mcp_memory_tool.initialize():
        result = mcp_memory_tool.execute("retrieve", {"category": "project", "key": "version"})
        if result["success"]:
            print(f"   專案版本: {result['data']}")
        else:
            print(f"   檢索失敗: {result.get('error')}")
    else:
        print("   記憶工具不可用或初始化失敗")
        
    # 3. 使用記憶系統搜尋
    print("\n3. 搜尋 'agent' 相關記憶:")
    result = memory_system.execute("search", {"query": "agent"})
    if result["success"]:
        print(f"   找到 {len(result['data'])} 條與 'agent' 相關的記憶")
        for item in result['data'][:3]:  # 只顯示前3條
            print(f"     - {item['category']}/{item['key']}")
    else:
        print(f"   搜尋失敗: {result.get('error')}")

def main():
    """主函數"""
    print("專案啟動入口 - 整合 Cotext7 和 Load Memory (增強版)")
    
    # 1. 執行 Cotext7: 工具箱檢查
    toolbox = check_toolbox()
    
    # 2. 執行 Load Memory: 記憶載入和搜尋
    memory_system = load_and_search_memory()
    
    # 3. 演示工具調用和記憶檢索
    if memory_system:
        demonstrate_tool_usage(toolbox, memory_system)
    
    print("\n=== 啟動流程完成 ===")

if __name__ == "__main__":
    main()