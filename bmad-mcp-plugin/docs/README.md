# BMAD MCP Plugin Documentation

This directory contains documentation for the BMAD MCP Plugin.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Usage](#usage)
- [Configuration](#configuration)
- [File Management](#file-management)
- [Development Guidelines](#development-guidelines)
- [UML Diagrams](#uml-diagrams)
- [C4 Model](#c4-model)
- [RFC](#rfc)

## Overview

The BMAD MCP Plugin provides a set of utilities to manage and test the BMAD API Service directly from the command line or potentially from an MCP-enabled environment. It acts as a convenient wrapper and automation layer for interacting with the BMAD API Service during development and testing.

## Architecture

### System Context (C1)

```mermaid
graph TD
    A[BMAD MCP Plugin] --> B[BMAD API Service]
    C[User/CLI] --> A
```

### Containers (C2)

```mermaid
graph TD
    A[BMAD MCP Plugin - Node.js] --> B[BMAD API Service - Node.js/Express]
    C[User/CLI] --> A
    A --> D[MCP Toolbox - Python]
```

### Components (C3)

- **`manage_service.js`**: The main entry point for the plugin. It parses command-line arguments and delegates tasks to the appropriate modules.
- **`ServiceManager`**: Responsible for starting, stopping, and checking the status of the BMAD API Service. It uses `ps-list` and `tree-kill` to manage the Node.js process.
- **`TestRunner`**: Executes predefined test requests against the API to verify functionality.
- **`logger.js`**: Provides logging capabilities for the plugin.
- **`config.js`**: Centralizes configuration settings.

- [Detailed Architecture](architecture.md)

## Usage

Run the `manage_service.js` script with one of the following commands:

```bash
# Start the service
node manage_service.js start

# Stop the service
node manage_service.js stop

# Check service status
node manage_service.js status

# Run the predefined test
node manage_service.js test

# Show log file information (basic)
node manage_service.js logs
```

### Example Workflow

1.  Start the service: `node manage_service.js start`
2.  Wait a moment for the service to fully initialize (you can check `node manage_service.js status`).
3.  Run the test: `node manage_service.js test`
4.  If needed, stop the service: `node manage_service.js stop`

- [Detailed Usage Guide](usage.md)

## Configuration

Configuration is managed in `config.js`. Key settings include:

- **Service Path**: Ensure the path to `bmad-api-service` is correct (`service.path`).
- **Environment Variables**: The `bmad-api-service` relies on a `.env` file for configuration like `GOOGLE_API_KEY`. This plugin does not manage that file, so ensure it's correctly set up in the `bmad-api-service` directory.
- **Port**: The default port is 3000. This can be overridden by setting `BMAD_PORT` in this plugin's environment (e.g., in its own `.env` file).

- [Detailed Configuration](configuration.md)

## File Management

To ensure proper file management and association with the database, we will use the MCP Toolbox's file management tools. All documentation files for the plugin will be created and managed using these tools, and their locations will be tracked in the database.

- **Documentation Root**: `C:\dev\bmad-mcp-plugin\docs`
- **Database Association**: File paths and metadata will be stored in the MCP Toolbox's database for easy management and retrieval.

- [File Management Strategy](file_management.md)

## Development Guidelines

1.  **Detailed Comments**: All code should include clear, detailed comments explaining its purpose, logic, and potential pitfalls.
2.  **Traditional Chinese**: All comments, variable names (if semantically relevant), and documentation within the code should be in Traditional Chinese.
3.  **Use MCP Tools**: Actively integrate and utilize the tools and features provided by the MCP Toolbox, especially its memory management and LLM integration capabilities.
4.  **Collaborate with Developers**: Actively communicate and collaborate with other developers during the development process, share progress, discuss issues, and seek feedback.
5.  **FP8 Compliance for Python**: Any newly added or integrated Python code (e.g., scripts for interacting with the MCP Toolbox) should follow the FP8 (Future Python 8) specification to ensure modernity, readability, and maintainability.

- [Development Guidelines](development_guidelines.md)

## UML Diagrams

UML diagrams provide a visual representation of the system's structure and behavior.

- [UML Diagrams README](uml/README.md)
  - [Class Diagram](uml/class_diagram.md)
  - [Sequence Diagram](uml/sequence_diagram.md)
  - [Component Diagram](uml/component_diagram.md)
  - [Deployment Diagram](uml/deployment_diagram.md)

## C4 Model

The C4 model offers a hierarchical approach to describing software architecture.

- [C4 Model README](c4/README.md)
  - [System Context (C1)](c4/system_context.md)
  - [Containers (C2)](c4/containers.md)
  - [Components (C3)](c4/components.md)

## RFC

Request for Comments (RFC) documents provide detailed specifications and design decisions.

- [BMAD MCP Plugin RFC](rfc_bmad_mcp_plugin.md)