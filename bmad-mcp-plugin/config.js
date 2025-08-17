// bmad-mcp-plugin/config.js
require('dotenv').config();

module.exports = {
  // Service configuration
  service: {
    name: 'BMAD API Service',
    path: '../bmad-api-service', // Relative path to the BMAD API service directory
    script: 'server.js',
    port: process.env.BMAD_PORT ? parseInt(process.env.BMAD_PORT) : 3000,
    // A keyword to identify the service process (e.g., part of the start command)
    processKeyword: 'server.js',
  },
  
  // Test configuration
  test: {
    url: `http://localhost:${process.env.BMAD_PORT || 3000}/agents/dispatch`,
    defaultPayload: {
      agentName: "TestAgent",
      task: "Summarize the benefits of using microservices architecture in 2 sentences.",
      useLLM: true
    },
    timeout: 10000 // 10 seconds
  },

  // Logging
  logs: {
    // Path to the service's log file, if it writes one. Otherwise, process stdout/stderr is used.
    // For this example, we'll rely on process tracking.
    serviceLogPath: './service.log', 
    pluginLogPath: './plugin.log'
  }
};