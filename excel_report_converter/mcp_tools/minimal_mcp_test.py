#!/usr/bin/env python3
"""
最小可行的 MCP 伺服器測試
"""

import asyncio
import json
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# 建立最簡單的 MCP 伺服器
server = Server("minimal-test")

@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    return [
        Tool(
            name="hello_world",
            description="簡單的 Hello World 測試",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "要問候的名字"
                    }
                }
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "hello_world":
        user_name = arguments.get("name", "World")
        return [TextContent(
            type="text", 
            text=f"Hello, {user_name}! MCP 連接成功！"
        )]
    else:
        return [TextContent(type="text", text=f"未知工具: {name}")]

async def main():
    async with stdio_server() as (read_stream, write_stream):
        from mcp.types import ServerCapabilities, ToolsCapability
        
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="minimal-test",
                server_version="1.0.0",
                capabilities=ServerCapabilities(
                    tools=ToolsCapability(listChanged=False)
                )
            )
        )

if __name__ == "__main__":
    asyncio.run(main())