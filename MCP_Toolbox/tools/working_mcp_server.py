#!/usr/bin/env python3
"""
能正常工作的 MCP 伺服器
"""

import asyncio
import json
import sys
import os

# 假設此腳本從 C:\dev 執行，將 MCP_Toolbox 的父目錄加入 sys.path
# 這樣可以確保 `from MCP_Toolbox.systems...` 能夠成功
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

# 確保能找到 MCP 模組
try:
    from mcp.server import Server
    from mcp.server.models import InitializationOptions
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent, ServerCapabilities, ToolsCapability
    from MCP_Toolbox.systems.mcp_memory_system import get_mcp_memory_system
except ImportError as e:
    print(f"MCP 或相關模組導入錯誤: {e}", file=sys.stderr)
    sys.exit(1)

# 建立伺服器和記憶體系統實例
server = Server("working-excel-mcp")
memory_system = get_mcp_memory_system()

@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    return [
        Tool(
            name="test_mcp_connection",
            description="測試 MCP 連接是否正常",
            inputSchema={
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string",
                        "description": "測試訊息",
                        "default": "Hello MCP"
                    }
                }
            }
        ),
        Tool(
            name="get_system_info",
            description="獲取系統資訊",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="add_memory",
            description="新增一條記憶到 MCP 記憶系統",
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {"type": "string", "description": "記憶的內容"},
                    "user_id": {"type": "string", "description": "用戶 ID", "default": "mcp_system"},
                    "metadata": {"type": "object", "description": "元數據"}
                },
                "required": ["content"]
            }
        ),
        Tool(
            name="search_memories",
            description="從 MCP 記憶系統中搜尋記憶",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "要搜尋的關鍵字"},
                    "user_id": {"type": "string", "description": "用戶 ID", "default": "mcp_system"},
                    "limit": {"type": "integer", "description": "返回結果的數量限制", "default": 10}
                },
                "required": ["query"]
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: dict) -> list[TextContent]:
    try:
        result_data = {}
        if name == "test_mcp_connection":
            message = arguments.get("message", "Hello MCP")
            result_data = {
                "status": "success",
                "message": f"MCP 連接測試成功！收到訊息: {message}",
                "server": "working-excel-mcp",
                "timestamp": "2025-02-08"
            }
        
        elif name == "get_system_info":
            result_data = {
                "python_version": sys.version,
                "platform": sys.platform,
                "working_directory": os.getcwd(),
                "mcp_server": "working-excel-mcp",
                "status": "operational"
            }
        
        elif name == "add_memory":
            content = arguments.get("content")
            user_id = arguments.get("user_id", "mcp_system")
            metadata = arguments.get("metadata")
            result_data = memory_system.add_memory(content=content, user_id=user_id, metadata=metadata)

        elif name == "search_memories":
            query = arguments.get("query")
            user_id = arguments.get("user_id", "mcp_system")
            limit = arguments.get("limit", 10)
            result_data = memory_system.search_memories(query=query, user_id=user_id, limit=limit)

        else:
            result_data = {"status": "error", "message": f"未知工具: {name}"}

        return [TextContent(type="text", text=json.dumps(result_data, ensure_ascii=False, indent=2))]
    
    except Exception as e:
        error_data = {"status": "error", "message": f"工具 '{name}' 執行錯誤: {str(e)}"}
        return [TextContent(type="text", text=json.dumps(error_data, ensure_ascii=False, indent=2))]

async def main():
    try:
        async with stdio_server() as (read_stream, write_stream):
            await server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="working-excel-mcp",
                    server_version="1.1.0", # Version bump
                    capabilities=ServerCapabilities(
                        tools=ToolsCapability(listChanged=False)
                    )
                )
            )
    except Exception as e:
        print(f"伺服器啟動錯誤: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
