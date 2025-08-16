#!/usr/bin/env python3
"""
Sandbox self-test for @pydantic/mcp-run-python.
- Warmup is handled externally; this script just verifies basic execution and PEP 723 deps.
- Uses stdio transport to start the Deno server.

Usage:
  python MCP_Toolbox/tools/tmp_rovodev_sandbox_selftest.py
"""
from __future__ import annotations

import asyncio
import os
from typing import Tuple

from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters


async def _connect() -> Tuple[ClientSession, any, any]:  # type: ignore[valid-type]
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
    client = await stdio_client(server_params).__aenter__()
    return client


async def run_test() -> int:
    (read, write) = await _connect()  # type: ignore[misc]
    async with ClientSession(read, write) as session:
        await session.initialize()

        # Test 1: simple print
        code1 = "print('OK')"
        r1 = await session.call_tool('run_python_code', {'python_code': code1})
        t1 = r1.content[0].text if r1.content else ''  # type: ignore[attr-defined]
        print('--- Test 1: print OK ---')
        print(t1)

        # Test 2: PEP 723 dependency (numpy)
        code2 = (
            "# /// script\n"
            "# dependencies = [\"numpy\"]\n"
            "# ///\n"
            "import numpy as np\n"
            "print(np.arange(3).tolist())\n"
        )
        r2 = await session.call_tool('run_python_code', {'python_code': code2})
        t2 = r2.content[0].text if r2.content else ''  # type: ignore[attr-defined]
        print('--- Test 2: numpy ---')
        print(t2)

    return 0


def main() -> int:
    return asyncio.run(run_test())


if __name__ == '__main__':
    raise SystemExit(main())
