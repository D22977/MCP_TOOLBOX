# BMAD API Service Documentation

This directory contains documentation for the BMAD API Service.

## Table of Contents

- [Architecture](#architecture)
- [API Endpoints](#api-endpoints)
- [Integration with MCP Toolbox](#integration-with-mcp-toolbox)
- [Development Guidelines](#development-guidelines)
- [File Management](#file-management)
- [UML Diagrams](#uml-diagrams)
- [C4 Model](#c4-model)
- [Multi-Agent System](#multi-agent-system)
- [RFC](#rfc)

## Architecture

The BMAD API Service is a Node.js application built with Express. It provides a RESTful API for interacting with the BMAD framework. The service can dispatch BMAD Agents and flatten codebase directories into XML files.

- [Detailed Architecture](architecture.md)

## API Endpoints

- `GET /status`: Check if the API service is running.
- `POST /codebase/flatten`: Flatten a codebase directory into an XML file.
- `POST /agents/dispatch`: Dispatch a BMAD Agent to perform a task.

- [Detailed API Endpoints](api_endpoints.md)

## Integration with MCP Toolbox

The BMAD API Service is designed to integrate with the MCP Toolbox. This integration allows BMAD Agents to leverage LLM capabilities managed by the MCP Toolbox.

- [Detailed Integration Guide](integration_with_mcp_toolbox.md)
- [Multi-Agent System and MCP Integration](multi_agent_system.md)
- [Integration with MCP Toolbox (from MCP Toolbox perspective)](../MCP_Toolbox/docs/integration_with_bmad.md)

## Development Guidelines

This project follows specific development principles to ensure code quality, consistency, and maintainability.

- [Development Guidelines](development_guidelines.md)

## File Management

To ensure proper file management and association with the database, we will use the MCP Toolbox's file management tools.

- [File Management Strategy](file_management.md)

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

## Multi-Agent System

BMAD is a multi-agent system that can be integrated with the MCP Toolbox for enhanced capabilities.

- [Multi-Agent System Details](multi_agent_system.md)

## RFC

Request for Comments (RFC) documents provide detailed specifications and design decisions.

- [BMAD API Service RFC](rfc_bmad_api_service.md)