# Update: Added Fast Agent integration (2025-08-14)

- Added adapter: `MCP_Toolbox/tools/fast_agent_adapter.py`
- Registered plan: expose as `fast_agent` tool via MCPToolboxManager
- Docs: `docs/integrations/fast_agent_integration.md`
- Tests: `MCP_Toolbox/tests/test_fast_agent_adapter.py`

Notes:
- Adapter provides local discovery, installation helper (git clone), and placeholders for service/run integration.
- In restricted environments without network or git, adapter still loads and reports next actions.
