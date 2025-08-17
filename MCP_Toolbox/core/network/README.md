# Unified Network Connection Module (MCP Proxy)

## Overview

This module, `mcp_proxy.py`, provides a centralized and configurable way for the MCP Toolbox (and by extension, the BMAD API Service when it interacts with Python scripts) to make outbound HTTP/HTTPS requests. It simplifies API key management, adds retry logic, and provides a foundation for logging and monitoring network activity.

## Features

- **Centralized Request Management**: All external API calls can be routed through this proxy.
- **API Key Handling**: Automatically retrieves and injects API keys (e.g., `GOOGLE_API_KEY`) based on a standard naming convention (`MCP_API_KEY_<SERVICE_NAME_UPPERCASE>`) from environment variables.
- **Configurable Timeouts & Retries**: Default timeout and retry logic (with exponential backoff) are configurable via `config/network_config.json` or environment variables.
- **Logging Hooks**: Built-in hooks for logging requests and responses to the MCP memory system or console.
- **Extensible**: Easy to add service-specific logic for API key injection or request formatting.

## Integration Guide

### 1. Configuration

- **File**: `MCP_Toolbox/config/network_config.json`
  - `default_timeout` (int): Default timeout for requests in seconds.
  - `user_agent` (string): Default User-Agent header.
  - `retry_attempts` (int): Number of times to retry a failed request.
  - `retry_backoff_factor` (float): Factor for exponential backoff delay between retries.
- **Environment Variables**:
  - `MCP_PROXY_DEFAULT_TIMEOUT`: Override default timeout.
  - `MCP_API_KEY_<SERVICE_NAME>`: Set API keys for external services.
    - Example: To use Google Gemini, set `MCP_API_KEY_GOOGLE_GEMINI=your_actual_key_here`.

### 2. Usage in Python Scripts

To use the `MCPProxy` in your Python scripts within the `MCP_Toolbox`:

1.  **Import the module**:
    ```python
    from MCP_Toolbox.core.network.mcp_proxy import MCPProxy
    ```
2.  **Create an instance**:
    ```python
    # Uses default config and environment variables
    proxy = MCPProxy()
    # Or, specify a custom config file
    # proxy = MCPProxy(config_path='path/to/custom_config.json')
    ```
3.  **Make requests**:
    ```python
    # Simple GET request
    response = proxy.get('https://api.example.com/data')
    
    # POST request with API key injection for a service named 'my_service'
    # Ensure MCP_API_KEY_MY_SERVICE is set in the environment
    payload = {'key': 'value'}
    response = proxy.post('https://api.myservice.com/endpoint', service_name='my_service', json=payload)
    
    # Access the standard requests.Response object
    print(response.status_code)
    print(response.json())
    ```

### 3. Benefits for BMAD API Service Integration

When the BMAD API Service executes Python scripts (like `llm_query_executor.py`) that need to call external APIs:

- The Python script uses `MCPProxy` instead of raw `requests`.
- API keys are managed externally (via environment variables) and automatically injected by the proxy.
- Connection settings (timeouts, retries) are consistent across all tools.
- Network activity is easier to log and monitor through the MCP memory system.
- Future changes to how API keys are managed or how requests are handled can be made in one place (`mcp_proxy.py`).

This module acts as a robust and standardized gateway for all outbound communication from the MCP ecosystem.