#!/usr/bin/env python3
"""
測試 MCP 連接的簡化版本
"""

import asyncio
import json
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# 建立簡單的 MCP 伺服器
server = Server("test-excel-converter")

@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    """列出可用工具"""
    return [
        Tool(
            name="test_connection",
            description="測試 MCP 連接",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: dict) -> list[TextContent]:
    """處理工具調用"""
    if name == "test_connection":
        return [TextContent(
            type="text", 
            text=json.dumps({
                "status": "success",
                "message": "MCP 連接測試成功！",
                "server": "test-excel-converter"
            }, ensure_ascii=False, indent=2)
        )]
    else:
        return [TextContent(type="text", text=f"未知工具: {name}")]

async def main():
    """主程式入口"""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="test-excel-converter",
                server_version="1.0.0"
            )
        )

if __name__ == "__main__":
    asyncio.run(main())