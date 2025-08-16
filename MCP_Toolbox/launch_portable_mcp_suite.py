import argparse
import json
import os
import subprocess
import sys
from typing import Dict, Any, List

# --- Constants ---
REGISTRY_FILE = os.path.join(os.path.dirname(__file__), 'data', 'project_tools_registry.json')

# --- Core Functions ---

def load_registry() -> List[Dict[str, Any]]:
    """Loads the tool registry file."""
    if not os.path.exists(REGISTRY_FILE):
        print(f"Error: Registry file not found at {REGISTRY_FILE}")
        sys.exit(1)
    with open(REGISTRY_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data.get('tools', [])

def list_services(tools: List[Dict[str, Any]]):
    """Lists all runnable services from the registry."""
    print("Available Services:")
    print("{:<10} {:<25} {:<15} {}".format('ID', 'Name', 'Runtime', 'Description'))
    print("-" * 80)
    
    found_service = False
    for tool in tools:
        if tool.get('start_command'):
            found_service = True
            tool_id = tool.get('id', 'N/A')
            name = tool.get('name', 'N/A')
            runtime = tool.get('runtime', 'N/A')
            description = tool.get('description', 'N/A')
            print(f"{tool_id:<10} {name:<25} {runtime:<15} {description}")
    
    if not found_service:
        print("No runnable services found in the registry.")

def start_service(tools: List[Dict[str, Any]], tool_id: str):
    """Starts a specific service by its ID."""
    target_tool = next((tool for tool in tools if tool.get('id') == tool_id), None)

    if not target_tool:
        print(f"Error: Tool with ID '{tool_id}' not found.")
        sys.exit(1)

    start_command = target_tool.get('start_command')
    if not start_command:
        print(f"Error: Tool '{tool_id}' ({target_tool.get('name')}) has no start_command defined.")
        sys.exit(1)

    tool_path = target_tool.get('path')
    if not tool_path or not os.path.isdir(tool_path):
        print(f"Error: Path '{tool_path}' for tool '{tool_id}' is invalid or not a directory.")
        sys.exit(1)

    # For FastAPI/uvicorn, we need a slightly different command execution
    # The command in the registry might be `uvicorn main:app --reload`
    # We need to execute this within the tool's directory.
    print(f"Attempting to start service: {target_tool.get('name')}...")
    print(f"  ID:      {tool_id}")
    print(f"  Path:    {tool_path}")
    print(f"  Command: {start_command}")

    try:
        # Using Popen for non-blocking execution, allowing the launcher to exit
        # while the service keeps running. For robust management, a process manager would be better.
        process = subprocess.Popen(start_command, cwd=tool_path, shell=True)
        print(f"Successfully launched service '{target_tool.get('name')}' with PID: {process.pid}")
        print("Note: The service is running in the background. You may need to manually stop the process.")
    except Exception as e:
        print(f"Failed to start service '{tool_id}'. Error: {e}")
        sys.exit(1)

# --- Main CLI Parser ---

def main():
    """The main entry point for the master launcher CLI."""
    parser = argparse.ArgumentParser(
        prog="launch_portable_mcp_suite.py",
        description="Master Launcher for the MCP Toolbox. Manages and runs all registered services."
    )
    subparsers = parser.add_subparsers(dest='command', required=True, help='Available commands')

    # --- 'list' command ---
    list_parser = subparsers.add_parser('list', help='List all available runnable services.')

    # --- 'start' command ---
    start_parser = subparsers.add_parser('start', help='Start a specific service by its ID.')
    start_parser.add_argument('tool_id', type=str, help='The ID of the service to start (e.g., tool_16).')

    args = parser.parse_args()
    
    all_tools = load_registry()

    if args.command == 'list':
        list_services(all_tools)
    elif args.command == 'start':
        # Before starting our new service, we need to register it.
        # For now, let's assume we will add it manually or via another script.
        # Let's add a placeholder start command for our tool_search_api
        # In a real scenario, this would be in the JSON file.
        our_api_service = {
            "id": "tool_21",
            "name": "Tool Search API Service",
            "description": "Provides a keyword search API for the tool registry.",
            "path": os.path.abspath("C:/dev/MCP_Toolbox/services/tool_search_api"),
            "runtime": "python",
            "install_command": "pip install -r requirements.txt",
            "start_command": "uvicorn main:app --host 0.0.0.0 --port 8000",
            "category": "api_service",
            "project": "mcp_toolbox_core"
        }
        # This is a temporary measure for the script to work before the registry is updated.
        if not any(t['id'] == our_api_service['id'] for t in all_tools):
            all_tools.append(our_api_service)

        start_service(all_tools, args.tool_id)

if __name__ == "__main__":
    main()
