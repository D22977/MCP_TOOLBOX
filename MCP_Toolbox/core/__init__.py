#!/usr/bin/env python3
"""
MCP 工具箱核心管理器
統一管理所有 MCP 工具
"""

class MCPToolboxManager:
    """MCP 工具箱管理器"""
    
    def __init__(self):
        self.tools = {}
        self.initialized = True
        print("[MCP] MCP 工具箱管理器已啟動")
    
    def register_tool(self, tool_id, tool_instance):
        """註冊工具"""
        self.tools[tool_id] = tool_instance
        print(f"[MCP] 工具已註冊: {tool_id}")
    
    def get_tool(self, tool_id):
        """獲取工具實例"""
        return self.tools.get(tool_id)
    
    def list_tools(self):
        """列出所有註冊的工具"""
        return list(self.tools.keys())

# 全局工具箱實例
toolbox_manager = MCPToolboxManager()