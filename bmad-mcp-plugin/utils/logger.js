// bmad-mcp-plugin/utils/logger.js
const fs = require('fs').promises;
const path = require('path');
const config = require('../config');

class Logger {
  constructor(logFilePath) {
    this.logFilePath = logFilePath;
  }

  async log(message, level = 'INFO') {
    const timestamp = new Date().toISOString();
    const logEntry = `[${timestamp}] [${level}] ${message}
`;
    console.log(logEntry.trim()); // Also print to console
    
    try {
      // Ensure the directory exists
      await fs.mkdir(path.dirname(this.logFilePath), { recursive: true });
      // Append to the log file
      await fs.appendFile(this.logFilePath, logEntry);
    } catch (err) {
      console.error(`Failed to write to log file ${this.logFilePath}:`, err);
    }
  }

  async error(message) {
    await this.log(message, 'ERROR');
  }

  async warn(message) {
    await this.log(message, 'WARN');
  }

  async info(message) {
    await this.log(message, 'INFO');
  }

  async debug(message) {
    // Optionally, you could have a debug level that is only logged if a DEBUG flag is set
    // For now, we'll treat it as INFO
    await this.log(message, 'DEBUG');
  }
  
  async clear() {
      try {
          await fs.writeFile(this.logFilePath, '');
      } catch (err) {
          console.error(`Failed to clear log file ${this.logFilePath}:`, err);
      }
  }
}

// Create a singleton instance for the plugin's own logs
const pluginLogger = new Logger(config.logs.pluginLogPath);

module.exports = { Logger, pluginLogger };