# Integration of BMAD API Service with MCP Toolbox's Unified Connection Module

This document outlines how the BMAD API Service can leverage the new Unified Connection Module (`MCP_Toolbox/core/network/mcp_proxy.py`) to manage all its outbound network communications when interacting with Python scripts.

## Objective

To ensure that all external API calls made by Python scripts executed by the BMAD API Service (e.g., `llm_query_executor.py`) go through the `MCPProxy`. This centralizes network management, enhances security for API keys, and provides consistent logging and error handling.

## Current State

- The `llm_query_executor.py` script currently relies on `services/tool_search_api/agent_host.py`.
- `agent_host.py` directly uses `langchain_google_genai`, which in turn uses the standard `requests` library.
- API keys (`GOOGLE_API_KEY`) are passed via environment variables from the Node.js process.

## Updated Architecture

```
+---------------------+
|  BMAD API Service   | (Node.js)
|  (server.js)        |
+----------+----------+
           |
           | 1. Executes Python script
           |    with env vars (incl. API keys)
           v
+---------------------+
| Python Script       | (e.g., llm_query_executor.py)
|                     |
| 2. Uses PYTHONPATH  |
|    to find MCP_Toolbox
| 3. Imports and uses |
|    MCP_Toolbox      |
|    modules, incl.   |
|    mcp_proxy.py     |
+----------+----------+
           |
           | 4. Outbound calls
           |    routed through
           v
+---------------------+
| MCPProxy            | (MCP_Toolbox/core/network/mcp_proxy.py)
|                     |
| - Manages API keys  |
|   (from env vars)   |
| - Applies config    |
|   (timeouts, etc.)  |
| - Handles retries   |
| - Logs requests     |
+----------+----------+
           |
           | 5. Actual HTTP request
           v
+---------------------+
| External API        | (e.g., Google Gemini, GitHub)
+---------------------+
```

## Implementation Steps

### 1. Configure API Keys for MCPProxy

- The `MCPProxy` looks for API keys using the naming convention `MCP_API_KEY_<SERVICE_NAME_UPPERCASE>`.
- The BMAD API Service's `server.js` already passes `GOOGLE_API_KEY` to the Python environment.
- **Action**: Modify `server.js` to *also* pass the key under the `MCPProxy`'s expected name.

  **In `server.js`, find the `runMcpScript` helper function. Update the `envVars` section:**

  ```javascript
  // Inside runMcpScript function
  const envVars = { 
    GOOGLE_API_KEY: googleApiKey,
    // Add this line for MCPProxy compatibility
    MCP_API_KEY_GOOGLE_GEMINI: googleApiKey 
  };
  ```

### 2. Update Python Scripts to Use MCPProxy

- Encourage the development of new Python scripts within the MCP Toolbox ecosystem to import and use `MCPProxy` for all `HTTP/HTTPS` requests.
- The `llm_query_executor.py` has been updated to demonstrate this, although the `AgentHost` it uses might not be directly modifiable.

### 3. Future Considerations

- **Refactor `AgentHost` (if feasible)**: If possible, the `services/tool_search_api/agent_host.py` could be updated to use `MCPProxy` internally instead of `langchain_google_genai`'s direct `requests` calls. This would bring 100% of its network traffic under the `MCPProxy`'s control. This might require changes to how `langchain_google_genai` is configured or used.
- **Broader MCP Integration**: Other tools and systems within `MCP_Toolbox` that make outbound calls should be refactored to use `MCPProxy`.

## Benefits of this Approach

1.  **Centralized Control**: All outbound traffic rules (timeouts, retries, User-Agent) are defined in one place.
2.  **Enhanced Security**: API keys can be managed and rotated more easily through the `MCPProxy`'s standardized environment variable system.
3.  **Improved Observability**: Network requests and responses can be logged consistently to the MCP memory system.
4.  **Simplified Maintenance**: Changes to network behavior or security policies only need to be made in `mcp_proxy.py`.
5.  **Scalability**: Adding support for new external services or changing how existing ones are called is streamlined.

By routing all outbound calls from the BMAD API Service's Python interactions through the `MCPProxy`, we create a robust, secure, and manageable network layer for the entire integrated system.