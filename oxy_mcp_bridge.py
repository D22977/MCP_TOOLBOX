#!/usr/bin/env python3
"""
使用 OxyGent 和 git-mcp 伺服器來克隆倉庫
"""

import asyncio
import os
import socket
from contextlib import closing
from oxygent import MAS, Config, OxyFactory

async def main():
    """主函數"""
    print("🚀 正在使用 OxyGent 和 git-mcp 伺服器克隆 OxyGent 倉庫...")

    # 加載外部設定檔
    Config.load_from_json()

    # 假設我們在 .oxy_venv 虛擬環境中運行
    python_executable = ".\\.oxy_venv\\Scripts\\python.exe"

    oxy_space = [
        OxyFactory.create_oxy(
            "HttpLLM",
            name="default_llm",
            api_key=os.getenv("DEFAULT_LLM_API_KEY"),
            base_url=os.getenv("DEFAULT_LLM_BASE_URL", "http://localhost:11434/api/chat"),
            model_name=os.getenv("DEFAULT_LLM_MODEL_NAME", "ollama/llama3"),
        ),
        OxyFactory.create_oxy(
            "StdioMCPClient",
            name="git_mcp_server",
            params={
                "command": python_executable,
                "args": ["git_mcp_server.py"],
                "env": {"PYTHONIOENCODING": "utf-8"}
            }
        ),
        OxyFactory.create_oxy(
            "StdioMCPClient",
            name="text_editor_mcp_server",
            params={
                "command": python_executable,
                "args": ["-m", "mcp_text_editor.server"],
                "env": {"PYTHONIOENCODING": "utf-8"}
            }
        ),
        OxyFactory.create_oxy(
            "ReActAgent",
            name="master_agent",
            is_master=True,
            llm_model="default_llm",
            tools=["git_mcp_server", "text_editor_mcp_server"]
        )
    ]

def find_available_port(start_port=8080):
    """查找一個可用的 TCP 連接埠"""
    with closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as s:
        for port in range(start_port, 65535):
            try:
                s.bind(('', port))
                return port
            except OSError:
                continue
    raise IOError("找不到可用的連接埠")

async def main():
    """主函數"""
    print("🚀 正在使用 OxyGent 和 git-mcp 伺服器克隆 OxyGent 倉庫...")

    # 加載外部設定檔
    Config.load_from_json()

    # 假設我們在 .oxy_venv 虛擬環境中運行
    python_executable = ".\\.oxy_venv\\Scripts\\python.exe"

    oxy_space = [
        OxyFactory.create_oxy(
            "HttpLLM",
            name="default_llm",
            api_key=os.getenv("DEFAULT_LLM_API_KEY"),
            base_url=os.getenv("DEFAULT_LLM_BASE_URL", "http://localhost:11434/api/chat"),
            model_name=os.getenv("DEFAULT_LLM_MODEL_NAME", "ollama/llama3"),
        ),
        OxyFactory.create_oxy(
            "StdioMCPClient",
            name="git_mcp_server",
            params={
                "command": python_executable,
                "args": ["git_mcp_server.py"],
                "env": {"PYTHONIOENCODING": "utf-8"}
            }
        ),
        OxyFactory.create_oxy(
            "ReActAgent",
            name="master_agent",
            is_master=True,
            llm_model="default_llm",
            tools=["git_mcp_server"]
        )
    ]

    async with MAS(oxy_space=oxy_space) as mas:
        await mas.start_web_service(
            first_query="""
            請使用 git 工具，克隆 https://github.com/jd-opensource/OxyGent.git 到 temp_oxygent_final 目錄。
            
            請注意，你必須嚴格地按照以下 JSON 格式，來調用 git 工具：
            {
                "tool_name": "git_mcp_server.git",
                "arguments": {
                    "command": "clone",
                    "repo_url": "https://github.com/jd-opensource/OxyGent.git",
                    "local_path": "temp_oxygent_final"
                }
            }
            """
        )

if __name__ == "__main__":
    asyncio.run(main())