#!/usr/bin/env python3
"""
列出所有記憶的簡單腳本
"""

import sys
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

from MCP_Toolbox.tools.mcp_memory_system import MCPMemorySystem

def main():
    ms = MCPMemorySystem()
    if ms.initialize():
        memories = ms.list_memories()
        print('Memories:', [f"{m['category']}/{m['key']}" for m in memories])
    else:
        print("Failed to initialize memory system")
        sys.exit(1)

if __name__ == "__main__":
    main()