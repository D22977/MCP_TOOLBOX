#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Integration Script for BMAD API Service to interact with MCP Toolbox LLM capabilities.

This script acts as a bridge between the Node.js BMAD API Service and the Python-based
MCP Toolbox LLM functionalities. It receives a query via command-line arguments,
executes it using the MCP Toolbox's AgentHost (which uses Google Gemini), and prints
the result to stdout.

This version demonstrates using the new MCPProxy for network requests, although
AgentHost itself might not directly use it yet. The proxy is shown here as an example
of how future integrations and tools within MCP_Toolbox should make outbound calls.

Usage:
    python llm_query_executor.py "<your query string>"

Requirements:
    - MCP_API_KEY_GOOGLE_GEMINI environment variable must be set (for MCPProxy demo).
    - GOOGLE_API_KEY environment variable must be set (for AgentHost).
    - MCP_Toolbox must be in the Python path (e.g., by setting PYTHONPATH).
"""

import sys
import os

# --- Configuration and Imports ---
# Ensure MCP_Toolbox is in the Python path.
# This is handled by the Node.js caller setting PYTHONPATH.

# Import the AgentHost from the tool_search_api service.
# We need to adjust the import path to be relative to the MCP_Toolbox directory
try:
    # Add the MCP_Toolbox directory to sys.path
    mcp_toolbox_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'MCP_Toolbox'))
    if mcp_toolbox_path not in sys.path:
        sys.path.insert(0, mcp_toolbox_path)
    
    # Now we can import from services.tool_search_api
    from services.tool_search_api.agent_host import AgentHost
except ImportError as e:
    print(f"Error importing AgentHost: {e}", file=sys.stderr)
    print("Please ensure MCP_Toolbox is correctly added to the Python path (PYTHONPATH).", file=sys.stderr)
    sys.exit(1)

# Import the new MCPProxy for demonstration
try:
    from MCP_Toolbox.core.network.mcp_proxy import MCPProxy, MCPProxyError
except ImportError as e:
    print(f"Warning: Could not import MCPProxy: {e}. Network calls will use standard 'requests'.", file=sys.stderr)
    MCPProxy = None


def main():
    """
    Main execution function for the LLM query executor.
    """
    # --- 1. Input Validation ---
    if len(sys.argv) < 2:
        print("Error: Query string is required.", file=sys.stderr)
        print("Usage: python llm_query_executor.py \"<your query string>\"", file=sys.stderr)
        sys.exit(1)

    query = sys.argv[1]
    registry_path = sys.argv[2] if len(sys.argv) > 2 else "data/project_tools_registry.json"
    
    # --- 2. Environment Check ---
    # The AgentHost will check for GOOGLE_API_KEY.
    # We also check for the new MCP_API_KEY format for demonstration.
    google_api_key = os.environ.get("GOOGLE_API_KEY")
    mcp_api_key = os.environ.get("MCP_API_KEY_GOOGLE_GEMINI")
    
    if not google_api_key:
        print("Error: GOOGLE_API_KEY environment variable is not set (required by AgentHost).", file=sys.stderr)
        sys.exit(1)
    if not mcp_api_key:
        print("Warning: MCP_API_KEY_GOOGLE_GEMINI is not set (recommended for MCPProxy).", file=sys.stderr)
    else:
        print("MCP_API_KEY_GOOGLE_GEMINI is set.", file=sys.stderr)

    # --- 3. Demonstrate MCPProxy (if available) ---
    if MCPProxy:
        try:
            print("Initializing MCPProxy...", file=sys.stderr)
            proxy = MCPProxy()
            # Example: Make a simple GET request using the proxy
            # This demonstrates how other parts of MCP_Toolbox should make calls.
            # Note: This is independent of the AgentHost's internal calls.
            test_url = "https://api.github.com/repos/bmad-code-org/BMAD-METHOD"
            print(f"Making a test call to {test_url} using MCPProxy...", file=sys.stderr)
            response = proxy.get(test_url)
            if response.status_code == 200:
                print(f"MCPProxy test successful. Repo name: {response.json().get('name')}", file=sys.stderr)
            else:
                print(f"MCPProxy test failed with status code: {response.status_code}", file=sys.stderr)
        except MCPProxyError as e:
            print(f"MCPProxy test failed: {e}", file=sys.stderr)
        except Exception as e:
            print(f"Unexpected error during MCPProxy test: {e}", file=sys.stderr)
    else:
        print("Skipping MCPProxy demonstration.", file=sys.stderr)

    # --- 4. Initialize AgentHost ---
    try:
        print("Initializing MCP Toolbox AgentHost...", file=sys.stderr)
        # Construct the full path to the registry file
        full_registry_path = os.path.join(mcp_toolbox_path, registry_path)
        print(f"Using registry path: {full_registry_path}", file=sys.stderr)
        host = AgentHost(registry_path=full_registry_path)
        print("AgentHost initialized successfully.", file=sys.stderr)
    except ValueError as ve:
        print(f"Configuration Error: {ve}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Failed to initialize AgentHost: {e}", file=sys.stderr)
        sys.exit(1)

    # --- 5. Execute Query ---
    try:
        print(f"Executing query: '{query}'...", file=sys.stderr)
        result = host.search(query)
        print("Query executed successfully.", file=sys.stderr)
        
        # --- 6. Output Result ---
        # The final result is printed to stdout, which Node.js will capture.
        print(result)
        
    except Exception as e:
        print(f"Error during query execution: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()