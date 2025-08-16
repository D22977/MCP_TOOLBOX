#!/usr/bin/env python3
"""
能正常工作的 MCP 伺服器
"""

import asyncio
import json
import sys
import os

# 確保能找到 MCP 模組
try:
    from mcp.server import Server
    from mcp.server.models import InitializationOptions
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent, ServerCapabilities, ToolsCapability
except ImportError as e:
    print(f"MCP 導入錯誤: {e}", file=sys.stderr)
    sys.exit(1)

# 建立伺服器
server = Server("working-excel-mcp")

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
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: dict) -> list[TextContent]:
    try:
        if name == "test_mcp_connection":
            message = arguments.get("message", "Hello MCP")
            return [TextContent(
                type="text", 
                text=json.dumps({
                    "status": "success",
                    "message": f"MCP 連接測試成功！收到訊息: {message}",
                    "server": "working-excel-mcp",
                    "timestamp": "2025-02-08"
                }, ensure_ascii=False, indent=2)
            )]
        
        elif name == "get_system_info":
            return [TextContent(
                type="text",
                text=json.dumps({
                    "python_version": sys.version,
                    "platform": sys.platform,
                    "working_directory": os.getcwd(),
                    "mcp_server": "working-excel-mcp",
                    "status": "operational"
                }, ensure_ascii=False, indent=2)
            )]
        
        else:
            return [TextContent(type="text", text=f"未知工具: {name}")]
    
    except Exception as e:
        return [TextContent(type="text", text=f"工具執行錯誤: {str(e)}")]

async def main():
    try:
        async with stdio_server() as (read_stream, write_stream):
            await server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="working-excel-mcp",
                    server_version="1.0.0",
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