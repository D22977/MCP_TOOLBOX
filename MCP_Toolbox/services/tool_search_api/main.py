import os
from typing import List, Dict, Any
from fastapi import FastAPI, HTTPException, Query

# Import the logic from the sibling module
from .search_logic import load_tools, keyword_search
from .agent_host import AgentHost # NEW IMPORT

# --- FastAPI App Setup ---

app = FastAPI(
    title="MCP Toolbox Search API",
    description="An API for searching and discovering tools within the MCP Toolbox ecosystem.",
    version="1.0.0"
)

# --- Data Loading ---

# Construct the absolute path to the registry file
# The script is in /services/tool_search_api, so we go up two levels
script_dir = os.path.dirname(__file__)
registry_path = os.path.abspath(os.path.join(script_dir, '..', '..', 'data', 'project_tools_registry.json'))

ALL_TOOLS = []
AGENT_HOST = None # NEW GLOBAL VARIABLE

@app.on_event("startup")
def startup_event():
    """On startup, load all tools from the registry into memory and initialize the AgentHost."""
    global ALL_TOOLS, AGENT_HOST # UPDATED GLOBAL
    if not os.path.exists(registry_path):
        print(f"FATAL ERROR: Tool registry not found at {registry_path}")
        ALL_TOOLS = [] 
    else:
        ALL_TOOLS = load_tools(registry_path)
        print(f"Successfully loaded {len(ALL_TOOLS)} tools into memory.")

    # Initialize AgentHost for intelligent search
    try:
        AGENT_HOST = AgentHost(registry_path=registry_path)
        print("AgentHost initialized for intelligent search.")
    except ValueError as e:
        print(f"FATAL ERROR: AgentHost initialization failed: {e}")
        # In a real app, you might want to exit or disable the intelligent search endpoint
        AGENT_HOST = None

# --- API Endpoints ---

@app.get("/search", response_model=List[Dict[str, Any]])
def search_for_tools(q: str = Query(..., min_length=1, description="The search query keyword(s).")):
    """
    Search for tools in the MCP Toolbox registry.

    This endpoint performs a weighted keyword search across the tool's name, category, and description.
    """
    if not ALL_TOOLS:
        raise HTTPException(status_code=503, detail="Tool registry is not loaded. Check server logs.")

    results = keyword_search(query=q, tools=ALL_TOOLS)
    return results

# --- New Intelligent Search API Endpoint ---

@app.get("/intelligent-search", response_model=str) # response_model=str because AgentHost.search returns str
def intelligent_search_for_tools(q: str = Query(..., min_length=1, description="The intelligent search query keyword(s).")):
    """
    Performs an intelligent, LLM-driven semantic search for tools in the MCP Toolbox registry.

    Args:
        q (str): The search query.

    Returns:
        str: The LLM's response containing relevant tool information.
    """
    if AGENT_HOST is None: # Check if AgentHost was successfully initialized
        raise HTTPException(status_code=503, detail="Intelligent search service is not initialized. Check server logs for OPENAI_API_KEY.")

    print(f"Received intelligent search query: {q}")
    results = AGENT_HOST.search(query=q)
    return results

@app.get("/tools/count", response_model=Dict[str, int])
def get_tools_count():
    """
    Returns the total number of tools loaded in the registry.
    """
    return {"total_tools": len(ALL_TOOLS)}

# To run this server:
# 1. Make sure you are in the `MCP_Toolbox/services/tool_search_api` directory.
# 2. Run `pip install -r requirements.txt`.
# 3. Run `uvicorn main:app --reload`.