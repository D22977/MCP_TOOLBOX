# BMAD API Service Unified Connection Module (MCP Proxy)

This document describes the design and implementation of a unified connection module that will act as a proxy for all external API calls made by the BMAD API Service. This module will be integrated into the `MCP_Toolbox` project.

## Objective

To create a centralized, configurable, and manageable layer for all outbound HTTP/HTTPS requests originating from the BMAD API Service. This module will reside within the `MCP_Toolbox` and provide a single point of control for:
- Managing API keys and secrets (e.g., `GOOGLE_API_KEY`).
- Configuring connection timeouts, retries, and error handling.
- Logging and monitoring outbound requests.
- Potentially implementing caching mechanisms.
- Simplifying the integration of future external services.

## Design

### 1. Location and Structure

- **Project**: `MCP_Toolbox`
- **Directory**: `MCP_Toolbox/core/network/` (New)
- **Main Module**: `mcp_proxy.py`
- **Configuration**: `MCP_Toolbox/config/network_config.json` (New, or extend existing config)

### 2. Core Module (`mcp_proxy.py`)

```python
# MCP_Toolbox/core/network/mcp_proxy.py
import os
import json
import requests
from typing import Optional, Dict, Any
from ..mcp_memory_system import get_mcp_memory_system # For logging to memory if needed

class MCPProxyError(Exception):
    """Custom exception for MCP Proxy errors."""
    pass

class MCPProxy:
    """
    A unified proxy for managing outbound HTTP/HTTPS requests for the MCP ecosystem.
    """
    def __init__(self, config_path: Optional[str] = None):
        """
        Initializes the MCP Proxy.
        :param config_path: Path to the network configuration file.
                            If None, uses a default or environment-based config.
        """
        self.config = self._load_config(config_path)
        self.session = requests.Session()
        # Set default headers, timeouts, etc. from config
        self.session.timeout = self.config.get("default_timeout", 30)
        
        # Example of setting a default header
        user_agent = self.config.get("user_agent", "MCP_Toolbox/1.0")
        self.session.headers.update({"User-Agent": user_agent})

        # Get memory system instance for logging (optional)
        self.memory = get_mcp_memory_system()

    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """Loads configuration from a file or environment."""
        default_config = {
            "default_timeout": 30,
            "user_agent": "MCP_Toolbox/1.0",
            "retry_attempts": 3,
            "retry_backoff_factor": 1.0,
            # API Keys could be managed here or via environment
            # It's generally safer to rely on environment variables for secrets.
            # This config can hold non-sensitive defaults or paths to key files.
        }
        
        if config_path and os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    file_config = json.load(f)
                default_config.update(file_config)
            except Exception as e:
                print(f"Warning: Could not load network config from {config_path}: {e}")
                # Log to memory system if available
                # self.memory.add_memory(f"Failed to load network config: {e}", {'type': 'warning', 'source': 'mcp_proxy'})

        # Override with environment variables if present
        # Example: MCP_PROXY_DEFAULT_TIMEOUT
        default_config["default_timeout"] = int(os.environ.get("MCP_PROXY_DEFAULT_TIMEOUT", default_config["default_timeout"]))
        # Add more env overrides as needed

        return default_config

    def _get_api_key(self, service_name: str) -> Optional[str]:
        """
        Retrieves an API key for a given service.
        Keys are primarily retrieved from environment variables for security.
        Standard naming convention: MCP_API_KEY_<SERVICE_NAME_UPPERCASE>
        e.g., for service_name='google_gemini', env var should be MCP_API_KEY_GOOGLE_GEMINI
        :param service_name: The name of the service (e.g., 'google_gemini', 'openai').
        :return: The API key string or None if not found.
        """
        env_var_name = f"MCP_API_KEY_{service_name.upper()}"
        return os.environ.get(env_var_name)

    def request(self, method: str, url: str, service_name: Optional[str] = None, 
                log_request: bool = True, **kwargs) -> requests.Response:
        """
        Makes an HTTP request through the proxy.
        :param method: HTTP method (GET, POST, PUT, DELETE, etc.).
        :param url: The URL to request.
        :param service_name: Name of the external service (for API key lookup, logging).
        :param log_request: Whether to log this request to the MCP memory system.
        :param kwargs: Additional arguments to pass to `requests.Session.request`.
        :return: The `requests.Response` object.
        :raises: MCPProxyError on failure after retries, `requests.RequestException` for immediate network errors.
        """
        # 1. Inject API Key if service_name is provided
        if service_name:
            api_key = self._get_api_key(service_name)
            if api_key:
                # The way to inject the key depends on the service.
                # This is a generic example. You might need service-specific logic.
                # Common places: Authorization header, query parameter, request body.
                headers = kwargs.get('headers', {})
                if service_name.lower() in ['google_gemini', 'openai']:
                    headers['Authorization'] = f'Bearer {api_key}'
                # Add more service-specific key injection logic here
                kwargs['headers'] = headers
            else:
                # Log a warning if a service name is given but no key is found
                warning_msg = f"No API key found for service '{service_name}'. Request to {url} might fail."
                print(f"Warning: {warning_msg}")
                # self.memory.add_memory(warning_msg, {'type': 'warning', 'source': 'mcp_proxy'})

        # 2. Set timeout from config if not overridden in kwargs
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.config.get("default_timeout")

        # 3. (Optional) Add logging/memory recording
        if log_request:
            request_info = {
                'method': method,
                'url': url,
                'service': service_name,
                'timestamp': self._get_current_timestamp(),
                # Add more details if needed (be careful with sensitive data)
            }
            # self.memory.add_memory(f"Outbound request: {request_info}", {'type': 'network_log', 'source': 'mcp_proxy'})
            print(f"[MCP Proxy] Outbound Request: {method} {url} (Service: {service_name})")

        # 4. Make the request with retry logic
        last_exception = None
        for attempt in range(self.config.get("retry_attempts", 1)):
            try:
                response = self.session.request(method, url, **kwargs)
                # 5. (Optional) Log response status
                if log_request:
                    # self.memory.add_memory(f"Outbound response: {response.status_code} for {url}", 
                    #                       {'type': 'network_log', 'source': 'mcp_proxy', 'status_code': response.status_code})
                    print(f"[MCP Proxy] Response: {response.status_code} for {url}")
                return response
            except requests.RequestException as e:
                last_exception = e
                if attempt < self.config.get("retry_attempts", 1) - 1:
                     import time
                     backoff = self.config.get("retry_backoff_factor", 1.0) * (2 ** attempt)
                     print(f"[MCP Proxy] Request failed (attempt {attempt + 1}), retrying in {backoff}s... Error: {e}")
                     time.sleep(backoff)
                # else: This is the last attempt, so we will re-raise the exception below

        # If loop completes, all retries failed
        error_msg = f"Request to {url} failed after {self.config.get('retry_attempts', 1)} attempts."
        print(f"[MCP Proxy] Error: {error_msg}")
        # self.memory.add_memory(f"MCP Proxy Error: {error_msg} - Last error: {last_exception}", 
        #                       {'type': 'error', 'source': 'mcp_proxy'})
        raise MCPProxyError(error_msg) from last_exception

    def _get_current_timestamp(self):
        """Helper to get a consistent timestamp format."""
        from datetime import datetime
        return datetime.utcnow().isoformat() + 'Z'

    # Convenience methods
    def get(self, url: str, service_name: Optional[str] = None, **kwargs) -> requests.Response:
        """Convenience method for GET requests."""
        return self.request('GET', url, service_name, **kwargs)

    def post(self, url: str, service_name: Optional[str] = None, **kwargs) -> requests.Response:
        """Convenience method for POST requests."""
        return self.request('POST', url, service_name, **kwargs)

    def put(self, url: str, service_name: Optional[str] = None, **kwargs) -> requests.Response:
        """Convenience method for PUT requests."""
        return self.request('PUT', url, service_name, **kwargs)

    def delete(self, url: str, service_name: Optional[str] = None, **kwargs) -> requests.Response:
        """Convenience method for DELETE requests."""
        return self.request('DELETE', url, service_name, **kwargs)

# --- Usage Example ---
# if __name__ == '__main__':
#     # Make sure MCP_API_KEY_GOOGLE_GEMINI is set in your environment
#     # export MCP_API_KEY_GOOGLE_GEMINI='your_actual_key_here'
#     
#     proxy = MCPProxy()
#     
#     # Example GET request (no auth needed)
#     # response = proxy.get('https://api.github.com/repos/bmad-code-org/BMAD-METHOD')
#     # print(response.json())
#
#     # Example POST request to Google Gemini (requires API key)
#     # gemini_url = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent'
#     # payload = {'contents': [{'parts': [{'text': 'Say hello!'}]}]}
#     # response = proxy.post(gemini_url, service_name='google_gemini', json=payload)
#     # print(response.json())