#!/usr/bin/env python3
"""
Tools for crewAI agents that interface with the MCP Toolbox ecosystem.
"""

import json
from typing import Type, Any, Dict
from pydantic import BaseModel, Field
from abc import ABC, abstractmethod

# --- Minimal BaseTool Definition (Bypass crewai_tools dependency) ---
class BaseTool(ABC):
    name: str
    description: str
    args_schema: Type[BaseModel]

    def __init__(self, **kwargs: Any):
        for key, value in kwargs.items():
            setattr(self, key, value)

    @abstractmethod
    def _run(self, *args: Any, **kwargs: Any) -> Any:
        pass

    def run(self, *args: Any, **kwargs: Any) -> Any:
        return self._run(*args, **kwargs)

# Attempt to import system components using relative paths
# This assumes the 'tools' and 'systems' directories are siblings under MCP_Toolbox
try:
    from ..systems.mcp_memory_system import get_mcp_memory_system
except (ImportError, ValueError):
    # Fallback for execution from different contexts
    from MCP_Toolbox.systems.mcp_memory_system import get_mcp_memory_system


# --- Input Schemas for Tools ---

class MemoryToolSchema(BaseModel):
    action: str = Field(description="The action to perform. Must be either 'add' or 'search'.")
    content: str = Field(description="The content of the memory to add. Required for 'add' action.", default=None)
    query: str = Field(description="The search query. Required for 'search' action.", default=None)

class FileSystemToolSchema(BaseModel):
    action: str = Field(description="The action to perform. Must be either 'read' or 'write'.")
    file_path: str = Field(description="The absolute path to the file.")
    content: str = Field(description="The content to write to the file. Required for 'write' action.", default=None)

# --- Tool Implementations ---

class MCPMemoryTool(BaseTool):
    name: str = "MCP Memory Tool"
    description: str = "Interacts with the MCP Memory System. Use it to add or search for memories."
    args_schema: Type[BaseModel] = MemoryToolSchema
    _memory_system = None

    def __init__(self, **kwargs: Any):
        super().__init__(**kwargs)
        if MCPMemoryTool._memory_system is None:
            MCPMemoryTool._memory_system = get_mcp_memory_system()

    def _run(self, action: str, content: str = None, query: str = None) -> str:
        if action == 'add':
            if not content:
                return "Error: 'content' is required for the 'add' action."
            result = self._memory_system.add_memory(content=content)
            return f"Memory added successfully. Result: {json.dumps(result)}"
        elif action == 'search':
            if not query:
                return "Error: 'query' is required for the 'search' action."
            results = self._memory_system.search_memories(query=query)
            return f"Found {len(results)} memories. Results: {json.dumps(results)}"
        else:
            return "Error: Invalid action. Must be 'add' or 'search'."

class MCPFileSystemTool(BaseTool):
    name: str = "MCP File System Tool"
    description: str = "Performs file system operations. Use it to read from or write to files."
    args_schema: Type[BaseModel] = FileSystemToolSchema

    def _run(self, action: str, file_path: str, content: str = None) -> str:
        try:
            if action == 'read':
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            elif action == 'write':
                if content is None:
                    return "Error: 'content' is required for the 'write' action."
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                return f"Successfully wrote to {file_path}"
            else:
                return "Error: Invalid action. Must be 'read' or 'write'."
        except FileNotFoundError:
            return f"Error: File not found at {file_path}"
        except Exception as e:
            return f"An unexpected error occurred: {str(e)}"
