# lastmile-ai/mcp-agent Integration

Adapter and registration for integrating `https://github.com/lastmile-ai/mcp-agent` with the MCP Toolbox.

## Overview
- Repository: https://github.com/lastmile-ai/mcp-agent
- Adapter: MCP_Toolbox/tools/mcp_agent_adapter.py
- Registration: MCP_Toolbox/core/mcp_toolbox_manager.py (tool id: `mcp_agent`)

## Capabilities
- Discovery: get_info(), status()
- Installation helper: clone to `MCP_Toolbox/external/mcp-agent`
- Placeholders: start_service(), run() for future wiring to real entrypoints

## Usage
```python
from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager

mgr = MCPToolboxManager()
mcp_agent = mgr.load_tool_instance('mcp_agent')
print(mcp_agent.get_info())

# Optional: install (requires git + network)
# result = mcp_agent.install()
# print(result)
```

## Next Steps
- Wire start_service()/run() once the project entrypoints are defined for local execution
- If the project exposes an MCP server, add its definition to `config/mcp_config.json`
- Add integration tests to validate adapter behavior
