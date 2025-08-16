import argparse
import json
import os
import sys

def search_tools_in_registry(registry_path, query):
    """
    Searches for tools in the given registry file based on a query.
    The search is case-insensitive and checks name, description, and category.

    Args:
        registry_path (str): The path to the project_tools_registry.json file.
        query (str): The search query string.

    Returns:
        list: A list of tool objects matching the query.
    """
    if not os.path.exists(registry_path):
        # Return as a JSON string for consistency
        return json.dumps([{'error': f'Registry file not found at {registry_path}'}], indent=2)

    with open(registry_path, 'r', encoding='utf-8') as f:
        registry = json.load(f)

    query = query.lower()
    matching_tools = []

    for tool in registry.get('tools', []):
        # Assemble a searchable text block
        name = tool.get('name', '').lower()
        description = tool.get('description', '').lower()
        category = tool.get('category', '').lower()
        
        search_block = f"{name} {description} {category}"

        if query in search_block:
            matching_tools.append(tool)
    
    return matching_tools

def main():
    """Main function to run the tool finder from the command line."""
    parser = argparse.ArgumentParser(
        description='Search for tools in the MCP Toolbox registry.'
    )
    parser.add_argument(
        '--query', 
        type=str, 
        required=True, 
        help='The keyword to search for in the tool registry.'
    )
    
    # The script is in MCP_Toolbox/tools, so the registry is at ../data/project_tools_registry.json
    script_dir = os.path.dirname(__file__)
    default_registry_path = os.path.join(script_dir, '..', 'data', 'project_tools_registry.json')
    
    parser.add_argument(
        '--registry', 
        type=str, 
        default=default_registry_path, 
        help='Path to the tool registry file.'
    )

    args = parser.parse_args()

    results = search_tools_in_registry(args.registry, args.query)

    # Print results as a JSON string for machine readability
    print(json.dumps(results, indent=2, ensure_ascii=False))

if __name__ == '__main__':
    main()