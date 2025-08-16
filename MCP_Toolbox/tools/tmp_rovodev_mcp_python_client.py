#!/usr/bin/env python3
"""
Minimal MCP client to call the run_python_code tool from @pydantic/mcp-run-python.
- Uses stdio transport, launches deno server as a subprocess
- Returns the tool result text to stdout

Usage:
  python MCP_Toolbox/tools/tmp_rovodev_mcp_python_client.py "print(1+2)"

Optionally set ROVODEV_DENO to override `deno` command.
"""
from __future__ import annotations

import asyncio
import os
import sys
from typing import Any

from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters


async def run_code(python_code: str) -> str:
    deno_cmd = os.environ.get('ROVODEV_DENO', 'deno')
    args = [
        'run',
        '-N',
        '-R=node_modules',
        '-W=node_modules',
        '--node-modules-dir=auto',
        'jsr:@pydantic/mcp-run-python',
        'stdio',
    ]
    server_params = StdioServerParameters(command=deno_cmd, args=args)
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool('run_python_code', {'python_code': python_code})
            if not result.content:
                return ''
            text = result.content[0]
            try:
                # mcp.types.TextContent on success
                return text.text  # type: ignore[attr-defined]
            except Exception:
                return str(text)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print('Usage: python tmp_rovodev_mcp_python_client.py "print(42)"', file=sys.stderr)
        return 2
    code = argv[1]
    out = asyncio.run(run_code(code))
    print(out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
