import json
import os
from typing import Dict, List, Callable, Any

from langchain_core.tools import StructuredTool

def create_placeholder_func(tool_name: str) -> Callable:
    """
    Creates a placeholder function for a tool.
    Since we only need the tool's metadata for search, the function itself doesn't need to be executable.
    """
    def placeholder():
        return f"This is a placeholder for tool '{tool_name}'. Execution is not implemented."
    
    # Rename the function to avoid conflicts and for better representation
    placeholder.__name__ = tool_name.replace('-', '_') + '_placeholder'
    return placeholder

def load_and_adapt_tools(registry_path: str) -> Dict[str, StructuredTool]:
    """
    Loads tool definitions from the JSON registry and adapts them into a dictionary
    of StructuredTool objects suitable for langgraph-bigtool.

    Args:
        registry_path (str): The absolute path to project_tools_registry.json.

    Returns:
        A dictionary mapping tool IDs to StructuredTool objects.
    """
    if not os.path.exists(registry_path):
        raise FileNotFoundError(f"Tool registry not found at: {registry_path}")

    with open(registry_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    source_tools = data.get('tools', [])
    adapted_tools = {}

    for tool_data in source_tools:
        tool_id = tool_data.get('id')
        tool_name = tool_data.get('name')
        tool_description = tool_data.get('description')

        if not all([tool_id, tool_name, tool_description]):
            # Skip tools with missing essential data
            continue

        # Create a unique, valid function name from the tool name
        func_name = tool_name.replace('-', '_').replace(' ', '_')
        placeholder_func = create_placeholder_func(tool_name)
        
        # Create a StructuredTool instance
        # The `args_schema` can be omitted if the function takes no arguments.
        structured_tool = StructuredTool.from_function(
            func=placeholder_func,
            name=func_name,
            description=tool_description,
        )

        adapted_tools[tool_id] = structured_tool

    return adapted_tools

if __name__ == '__main__':
    # Example of how to use this module
    # This assumes the script is run from within the service directory
    current_dir = os.path.dirname(__file__)
    registry_file = os.path.abspath(os.path.join(current_dir, '..', '..', 'data', 'project_tools_registry.json'))
    
    print(f"Loading and adapting tools from: {registry_file}")
    try:
        tool_registry = load_and_adapt_tools(registry_file)
        print(f"Successfully adapted {len(tool_registry)} tools.")
        
        # Print details of one adapted tool as an example
        if tool_registry:
            example_id = list(tool_registry.keys())[0]
            example_tool = tool_registry[example_id]
            print("\n--- Example Adapted Tool ---")
            print(f"ID: {example_id}")
            print(f"Name: {example_tool.name}")
            print(f"Description: {example_tool.description}")
            print(f"Function: {example_tool.func}")
            print(f"Args Schema: {example_tool.args_schema}")
            print("--------------------------")

    except FileNotFoundError as e:
        print(e)
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
