# MCP Toolbox Search API Service

This service provides a unified API for searching tools within the MCP Toolbox ecosystem. It offers both a fast keyword-based search and an intelligent, LLM-driven semantic search.

## Features

- **`/search` Endpoint**: Provides a fast, keyword-based search across tool names, descriptions, and categories.
- **`/intelligent-search` Endpoint**: Leverages `langgraph-bigtool` and an LLM to perform semantic searches, understanding user intent beyond simple keywords.
- **Unified Tool Registry**: Reads tool definitions from `../../data/project_tools_registry.json`.

## Setup

1.  **Navigate to the service directory:**
    ```bash
    cd MCP_Toolbox/services/tool_search_api
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Set OpenAI API Key:**
    The `/intelligent-search` endpoint requires an OpenAI API key to interact with the Large Language Model. Set it as an environment variable:
    ```bash
    # For Windows CMD
    set OPENAI_API_KEY="your_openai_api_key_here"

    # For PowerShell
    $env:OPENAI_API_KEY="your_openai_api_key_here"

    # For Linux/macOS
    export OPENAI_API_KEY="your_openai_api_key_here"
    ```
    Replace `your_openai_api_key_here` with your actual key.

## Running the Service

Once setup is complete, you can start the API service using `uvicorn`:

```bash
# From the MCP_Toolbox/services/tool_search_api directory
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

This will start the service, typically accessible at `http://localhost:8000`.

## Usage Examples

### Keyword Search (`/search`)

```bash
# Search for tools related to "database"
curl "http://localhost:8000/search?q=database"

# Search for tools related to "excel"
curl "http://localhost:8000/search?q=excel"
```

### Intelligent Semantic Search (`/intelligent-search`)

```bash
# Ask for a tool to visualize data
curl "http://localhost:8000/intelligent-search?q=how%20to%20visualize%20data"

# Ask for a tool to manage files
curl "http://localhost:8000/intelligent-search?q=tool%20for%20file%20management"
```
