# MCP Sandbox Quickstart (Lazy Mode)

This project is configured to run Python safely in a sandbox (Deno + Pyodide) via the Model Context Protocol.

What you get:
- No dependence on system Python for code execution
- One-click/start scripts and a tiny client to call `run_python_code`

## Quick start

Option 1 — Double-click (no terminals):
- `RovoDev_Workspace/start_mcp_python_sandbox.cmd`
  - Warmup then start SSE server at http://127.0.0.1:3333

Option 2 — CLI (stdio):
- `rd mcppy warmup`
- `rd mcppy stdio`

Option 3 — Pure Python launcher:
- `python -m MCP_Toolbox.core.mcp_server_launcher --start run-python`

## Minimal client (call run_python_code)
- File: `MCP_Toolbox/tools/tmp_rovodev_mcp_python_client.py`
- Usage:
```
python MCP_Toolbox/tools/tmp_rovodev_mcp_python_client.py "print(1+2)"
```

## Memory loader in sandbox
- File: `MCP_Toolbox/tools/mcp_load_memory.py`
- Reads key memory files and summarizes them in the sandbox (no host script execution)
- Usage:
```
python MCP_Toolbox/tools/mcp_load_memory.py
```

## Notes
- Requires `deno` on PATH.
- The sandbox supports dependency installation with PEP 723 in code blocks (micropip in Pyodide).
- Local `.py` execution via `rd py` is disabled by default to avoid crashes; use `rd mcppy`.
