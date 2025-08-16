#!/usr/bin/env python3
"""
一個提供 git 功能的、可通過 stdio 運行的 MCP 伺服器
"""

import asyncio
import json
import sys
import os
import subprocess

# 假設 mcp 套件已通過 pip 安裝
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent, ServerCapabilities, ToolsCapability

server = Server("git-mcp-server")

@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    return [
        Tool(
            name="git",
            description="執行 Git 命令",
            inputSchema={
                "type": "object",
                "properties": {
                    "command": {"type": "string"},
                    "repo_url": {"type": "string"},
                    "local_path": {"type": "string"}
                },
                "required": ["command", "repo_url"]
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "git":
        command = arguments.get("command")
        if command == "clone":
            repo_url = arguments.get("repo_url")
            local_path = arguments.get("local_path", "temp_clone")
            result = subprocess.run(["git", "clone", repo_url, local_path], capture_output=True, text=True)
            if result.returncode == 0:
                return [TextContent(type="text", text=json.dumps({"status": "success", "message": f"成功克隆 {repo_url} 到 {local_path}"}))]
            else:
                return [TextContent(type="text", text=json.dumps({"status": "error", "message": result.stderr}))]
        else:
            return [TextContent(type="text", text=f"未知的 git 命令: {command}")]
    else:
        return [TextContent(type="text", text=f"未知工具: {name}")]

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="git-mcp-server",
                server_version="1.0.0",
                capabilities=ServerCapabilities(
                    tools=ToolsCapability(listChanged=False)
                )
            )
        )

if __name__ == "__main__":
    asyncio.run(main())