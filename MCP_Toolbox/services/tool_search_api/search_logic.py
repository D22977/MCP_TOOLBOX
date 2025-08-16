import json
from typing import List, Dict, Any

def load_tools(registry_path: str) -> List[Dict[str, Any]]:
    """Loads tool definitions from the project registry JSON file."""
    with open(registry_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data.get('tools', [])

def keyword_search(query: str, tools: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Performs a weighted keyword search on a list of tools.

    Args:
        query (str): The search query.
        tools (list): The list of tool dictionaries to search through.

    Returns:
        list: A list of matching tools, sorted by relevance score.
    """
    query = query.lower()
    scored_tools = []

    for tool in tools:
        score = 0
        name = tool.get('name', '').lower()
        description = tool.get('description', '').lower()
        category = tool.get('category', '').lower()

        # Higher weight for matches in name
        if query in name:
            score += 3

        # Medium weight for matches in category
        if query in category:
            score += 2

        # Lower weight for matches in description
        if query in description:
            score += 1

        if score > 0:
            # Add the score to the dictionary for sorting
            tool_with_score = tool.copy()
            tool_with_score['relevance_score'] = score
            scored_tools.append(tool_with_score)

    # Sort tools by score in descending order
    sorted_tools = sorted(scored_tools, key=lambda x: x['relevance_score'], reverse=True)

    return sorted_tools
