# Fast Agent Integration (evalstate/fast-agent)

This document describes how the MCP Toolbox integrates the `fast-agent` project.

## Overview
- Repository: https://github.com/evalstate/fast-agent
- Adapter: MCP_Toolbox/tools/fast_agent_adapter.py
- Registration: via MCPToolboxManager (tool id: `fast_agent`)

## Capabilities
- Discovery: check if `fast-agent` repo is installed locally
- Installation helper: clone repository into `MCP_Toolbox/external/fast-agent`
- Placeholders for service startup and prompt execution

## Usage
```python
from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager

manager = MCPToolboxManager()
fast = manager.load_tool_instance('fast_agent')
print(fast.get_info())

# Optional: install repo (requires network and git)
# result = fast.install()
# print(result)
```

## Next Steps
- Once cloned, wire `start_service` and `run` to fast-agent's CLI/API
- If fast-agent exposes an MCP server, add it to `MCP_Toolbox/config/mcp_config.json`
- Add tests covering adapter discovery and install path computation
