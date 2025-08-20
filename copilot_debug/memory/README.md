Copilot Debug Project Memory

- Memory DB: mcp_memory.db (SQLite). If MCP memory system is unavailable, we store a local backup in copilot-debug/memory/project_memory_backup.json
- Progress log: copilot-debug/memory/progress_log.md

Usage:
- Initialize project memory
  python copilot_debug/memory/update_project_memory.py

- Append a progress update (example inside script)
  You can import functions and call main_progress_update(summary, details)

Notes:
- The script prefers MCP memory system (MCP_Toolbox/tools/mcp_memory_system.py). If not importable, it falls back to local JSON backup.
