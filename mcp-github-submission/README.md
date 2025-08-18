# MCP GitHub Submission

This repository contains the MCP Toolbox, a comprehensive collection of tools for AI agent development using the Model Context Protocol (MCP).

## Features

- Excel processing tools with adaptive formatting
- Database management system
- Template engine for document generation
- Memory system with persistence
- CrewAI integration
- API testing tools
- File operations utilities
- Data analysis capabilities

## Installation

```bash
# Clone the repository
git clone <repository-url>

# Install dependencies
pip install -r requirements.txt
```

## Usage

The MCP Toolbox provides a collection of tools that can be used with any MCP-compatible AI agent framework.

### Core Tools

1. **Excel Processing**:
   - Adaptive table insertion
   - Format comparison
   - Dynamic data insertion

2. **Database Management**:
   - Query execution
   - Data storage and retrieval
   - Report generation

3. **Template Engine**:
   - Template creation and management
   - Data application to templates
   - Template validation

4. **Memory System**:
   - Session state management
   - Configuration storage
   - Processing result persistence

### Example Usage

```python
from MCP_Toolbox.tools.mcp_tool_registry import MCPToolRegistry

# Initialize the tool registry
registry = MCPToolRegistry()

# Call a tool
result = registry.call_tool('excel_operations', {
    'operation': 'extract_template_structure',
    'file_path': 'template.xlsx'
})
```

## Configuration

The toolbox can be configured through JSON configuration files that define MCP server settings and tool auto-approval lists.

## Contributing

We welcome contributions to the MCP Toolbox! Please see our contributing guidelines for more information.

## License

This project is licensed under the MIT License - see the LICENSE file for details.