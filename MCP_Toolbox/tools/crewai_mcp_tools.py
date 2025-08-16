#!/usr/bin/env python3
"""
Tools for crewAI agents that interface with the MCP Toolbox ecosystem.
"""

import json
from typing import Type, Any, Dict, List, Optional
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
    from ...workspace.projects.mcp_enforcement_system.simple_database_system import SimpleDatabaseSystem
except (ImportError, ValueError):
    # Fallback for execution from different contexts
    from MCP_Toolbox.systems.mcp_memory_system import get_mcp_memory_system
    from simple_database_system import SimpleDatabaseSystem


# --- Input Schemas for Tools ---

class MemoryToolSchema(BaseModel):
    action: str = Field(description="The action to perform. Must be either 'add' or 'search'.")
    content: str = Field(description="The content of the memory to add. Required for 'add' action.", default=None)
    query: str = Field(description="The search query. Required for 'search' action.", default=None)

class FileSystemToolSchema(BaseModel):
    action: str = Field(description="The action to perform. Must be either 'read' or 'write'.")
    file_path: str = Field(description="The absolute path to the file.")
    content: str = Field(description="The content to write to the file. Required for 'write' action.", default=None)

class DatabaseToolSchema(BaseModel):
    action: str = Field(description="The database action to perform.")
    task_data: Dict[str, Any] = Field(description="Data for adding a task. Required for 'add_task'.", default_factory=dict)
    task_id: str = Field(description="ID of the task. Required for 'complete_task' or 'assign_task_to_role'.", default=None)
    results: Dict[str, Any] = Field(description="Results for completing a task. Required for 'complete_task'.", default_factory=dict)
    role_name: str = Field(description="Name of the role. Required for 'get_role_by_name'.", default=None)
    role_id: str = Field(description="ID of the role. Required for 'assign_task_to_role' or 'add_role\'.", default=None)
    role_data: Dict[str, Any] = Field(description="Data for adding a role. Required for 'add_role\'.", default_factory=dict)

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
            return json.dumps(result) # Return raw JSON
        elif action == 'search':
            if not query:
                return "Error: 'query' is required for the 'search' action."
            results = self._memory_system.search_memories(query=query)
            return json.dumps(results) # Return raw JSON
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

class MCPDatabaseTool(BaseTool):
    name: str = "MCP Database Tool"
    description: str = "Interacts with the central mcp_system.db database. Actions: 'add_task', 'get_pending_tasks', 'complete_task', 'get_role_by_name', 'assign_task_to_role', 'add_role'."
    args_schema: Type[BaseModel] = DatabaseToolSchema

    _db_system = None

    def __init__(self, **kwargs: Any):
        super().__init__(**kwargs)
        if MCPDatabaseTool._db_system is None:
            # Initialize SimpleDatabaseSystem (assuming it's a singleton or can be safely re-initialized)
            # The db_path defaults to "mcp_system.db" which is correct.
            MCPDatabaseTool._db_system = SimpleDatabaseSystem()

    def _run(self, action: str, **kwargs: Any) -> str:
        try:
            if action == 'add_task':
                task_data = kwargs.get('task_data')
                if not task_data:
                    return "Error: 'task_data' is required for 'add_task'."
                task_id = self._db_system.add_task(task_data)
                return task_id # Return raw ID
            elif action == 'get_pending_tasks':
                tasks = self._db_system.get_pending_tasks()
                return json.dumps(tasks, ensure_ascii=False) # Return raw JSON
            elif action == 'complete_task':
                task_id = kwargs.get('task_id')
                results = kwargs.get('results')
                if not task_id or not results:
                    return "Error: 'task_id' and 'results' are required for 'complete_task'."
                success = self._db_system.complete_task(task_id, results)
                return json.dumps({"success": success, "task_id": task_id}) # Return raw JSON
            elif action == 'get_role_by_name':
                role_name = kwargs.get('role_name')
                if not role_name:
                    return "Error: 'role_name' is required for 'get_role_by_name'."
                role = self._db_system.get_role_by_name(role_name)
                return json.dumps(role, ensure_ascii=False) # Return raw JSON
            elif action == 'assign_task_to_role':
                task_id = kwargs.get('task_id')
                role_id = kwargs.get('role_id')
                if not task_id or not role_id:
                    return "Error: 'task_id\' and 'role_id' are required for 'assign_task_to_role'."
                success = self._db_system.assign_task_to_role(task_id, role_id)
                return json.dumps({"success": success, "task_id": task_id, "role_id": role_id}) # Return raw JSON
            elif action == 'add_role':
                role_data = kwargs.get('role_data')
                if not role_data:
                    return "Error: 'role_data\' is required for 'add_role'."
                role_id = self._db_system.add_role(role_data)
                return role_id # Return raw ID
            else:
                return "Error: Invalid action for Database Tool."
        except Exception as e:
            return f"Database tool error: {str(e)}"