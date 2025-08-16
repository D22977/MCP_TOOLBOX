# Temporary script to verify Python can load the mcp_agent adapter via MCPToolboxManager
from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager

mgr = MCPToolboxManager()
adapter = mgr.load_tool_instance('mcp_agent')
print('Loaded:', type(adapter).__name__ if adapter else None)
print('Info:', adapter.get_info() if adapter else 'adapter not loaded')
