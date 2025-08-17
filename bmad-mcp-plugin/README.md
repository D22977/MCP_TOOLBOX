# BMAD MCP Plugin

This plugin provides a set of utilities to manage and test the BMAD API Service directly from the command line or potentially from an MCP-enabled environment.

## Features

- **Start Service**: Automatically start the BMAD API Service.
- **Stop Service**: Gracefully stop the running BMAD API Service.
- **Service Status**: Check if the service is running and view its resource usage (CPU, Memory).
- **Run Test**: Execute a predefined test request against the API to verify functionality, including LLM integration.
- **Log Inspection**: (Planned) Provide utilities to inspect service and plugin logs for debugging.

## Prerequisites

- Node.js (v14 or later)
- The `bmad-api-service` project should be set up and configured as described in its README.
- The `bmad-api-service` should be located at `../bmad-api-service` relative to this plugin's directory, or the path should be updated in `config.js`.

## Installation

1. Navigate to the `bmad-mcp-plugin` directory:
   ```bash
   cd bmad-mcp-plugin
   ```
2. Install the required Node.js dependencies:
   ```bash
   npm install
   ```

## Configuration

1.  **Service Path**: Ensure the path to `bmad-api-service` is correct in `config.js` (`service.path`).
2.  **Environment Variables**: The `bmad-api-service` relies on a `.env` file for configuration like `GOOGLE_API_KEY`. This plugin does not manage that file, so ensure it's correctly set up in the `bmad-api-service` directory.
3.  **Port**: The default port is 3000. This can be overridden by setting `BMAD_PORT` in this plugin's environment (e.g., in its own `.env` file).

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

## How It Works

- **Process Management**: Uses `ps-list` and `tree-kill` to find and manage the Node.js process running `server.js`.
- **Service Interaction**: Uses `axios` to send HTTP requests to the API endpoints for testing.
- **Logging**: Implements a simple logger (`utils/logger.js`) to record actions and outcomes to `plugin.log`.
- **Configuration**: Centralizes settings in `config.js` for easy modification.

This plugin acts as a convenient wrapper and automation layer for interacting with the BMAD API Service during development and testing.