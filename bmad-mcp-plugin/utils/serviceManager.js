// bmad-mcp-plugin/utils/serviceManager.js
const { spawn, exec } = require('child_process');
const path = require('path');
const fs = require('fs').promises;
// Correctly import the default export from ps-list
const psList = require('ps-list').default || require('ps-list');
const treeKill = require('tree-kill');
const pidusage = require('pidusage');
const config = require('../config');
const { pluginLogger } = require('./logger');

class ServiceManager {
  constructor() {
    this.serviceConfig = config.service;
    this.servicePath = path.resolve(__dirname, '..', this.serviceConfig.path);
    this.serviceScript = this.serviceConfig.script;
    this.processKeyword = this.serviceConfig.processKeyword;
    this.log = pluginLogger;
  }

  /**
   * Starts the BMAD API service.
   * @returns {Promise<{success: boolean, message: string, pid?: number}>}
   */
  async start() {
    this.log.info(`Attempting to start ${this.serviceConfig.name}...`);
    
    // Check if service is already running
    const isRunning = await this.isRunning();
    if (isRunning.running) {
      this.log.warn(`${this.serviceConfig.name} is already running (PID: ${isRunning.pid}).`);
      return { success: false, message: 'Service is already running.', pid: isRunning.pid };
    }

    return new Promise((resolve) => {
      // Change directory and spawn the process directly with node
      // This avoids the extra layer of npm/nodemon which can interfere with process management
      const serviceProcess = spawn('node', [this.serviceScript], {
        cwd: this.servicePath,
        stdio: ['ignore', 'pipe', 'pipe'], // stdin, stdout, stderr
        detached: true // Allow parent to exit
        // Removed shell: true to see if it helps with capturing output on Windows
      });

      let startupTimeout;
      let resolved = false;

      const onServiceOutput = (data, streamName) => {
        const output = data.toString();
        // Log all output for debugging
        this.log.debug(`[Service ${streamName}] ${output.trim()}`);
        // Look for the "listening" message
        if (output.includes(`listening at http://localhost:${this.serviceConfig.port}`)) {
          clearTimeout(startupTimeout);
          if (!resolved) {
            resolved = true;
            this.log.info(`${this.serviceConfig.name} started successfully (PID: ${serviceProcess.pid}).`);
            // Writing PID to a file can be useful, though not strictly necessary with process tracking
            resolve({ success: true, message: 'Service started successfully.', pid: serviceProcess.pid });
          }
        }
      };

      serviceProcess.stdout.on('data', (data) => onServiceOutput(data, 'stdout'));
      serviceProcess.stderr.on('data', (data) => onServiceOutput(data, 'stderr'));

      serviceProcess.on('error', (err) => {
        clearTimeout(startupTimeout);
        if (!resolved) {
          resolved = true;
          this.log.error(`Failed to spawn ${this.serviceConfig.name}: ${err.message}`);
          resolve({ success: false, message: `Failed to spawn service: ${err.message}` });
        }
      });

      // Set a timeout for the service to start
      startupTimeout = setTimeout(() => {
        if (!resolved) {
          resolved = true;
          this.log.error(`${this.serviceConfig.name} did not start within the expected time.`);
          // Attempt to kill the process if it was spawned
          if (serviceProcess.pid) {
            treeKill(serviceProcess.pid, 'SIGTERM', (killErr) => {
              if (killErr) {
                this.log.error(`Failed to kill unresponsive startup process ${serviceProcess.pid}: ${killErr.message}`);
              }
            });
          }
          resolve({ success: false, message: 'Service did not start within the expected time.' });
        }
      }, 15000); // 15 seconds timeout

    });
  }

  /**
   * Stops the BMAD API service.
   * @returns {Promise<{success: boolean, message: string}>}
   */
  async stop() {
    this.log.info(`Attempting to stop ${this.serviceConfig.name}...`);

    const isRunning = await this.isRunning();
    if (!isRunning.running) {
      this.log.warn(`${this.serviceConfig.name} is not running.`);
      return { success: false, message: 'Service is not running.' };
    }

    return new Promise((resolve) => {
      treeKill(isRunning.pid, 'SIGTERM', (err) => {
        if (err) {
          this.log.error(`Failed to stop ${this.serviceConfig.name} (PID: ${isRunning.pid}): ${err.message}`);
          resolve({ success: false, message: `Failed to stop service: ${err.message}` });
        } else {
          this.log.info(`${this.serviceConfig.name} stopped successfully (PID: ${isRunning.pid}).`);
          resolve({ success: true, message: 'Service stopped successfully.' });
        }
      });
    });
  }

  /**
   * Checks if the BMAD API service is currently running.
   * @returns {Promise<{running: boolean, pid?: number}>}
   */
  async isRunning() {
    try {
      const processes = await psList();
      // Find processes that match our keyword (e.g., 'server.js')
      // This is a simple heuristic and might need refinement.
      const serviceProcess = processes.find(p => p.cmd && p.cmd.includes(this.processKeyword) && p.cmd.includes('node'));
      
      if (serviceProcess) {
        // Double-check if the process is actually alive and using CPU/Mem (optional)
        try {
          const usage = await pidusage(serviceProcess.pid);
          if (usage) {
             return { running: true, pid: serviceProcess.pid };
          }
        } catch (usageErr) {
          // If pidusage fails, the process might have exited. We'll assume not running.
          this.log.debug(`pidusage check failed for PID ${serviceProcess.pid}, assuming not running: ${usageErr.message}`);
        }
      }
      return { running: false };
    } catch (err) {
      this.log.error(`Error checking if service is running: ${err.message}`);
      // If we can't list processes, we assume it's not running or there's a bigger issue
      return { running: false };
    }
  }
  
  /**
   * Gets basic resource usage of the service if it's running.
   * @returns {Promise<{running: boolean, pid?: number, cpu?: string, memory?: string} | {running: boolean, message: string}>}
   */
  async getStatus() {
    const isRunning = await this.isRunning();
    if (!isRunning.running) {
        return { running: false, message: 'Service is not running.' };
    }
    
    try {
        const usage = await pidusage(isRunning.pid);
        return {
            running: true,
            pid: isRunning.pid,
            cpu: `${usage.cpu.toFixed(2)}%`,
            memory: `${(usage.memory / 1024 / 1024).toFixed(2)} MB` // Convert bytes to MB
        };
    } catch (err) {
        this.log.error(`Error getting service status: ${err.message}`);
        return { running: true, pid: isRunning.pid, message: `Error getting status: ${err.message}` };
    }
  }
}

module.exports = ServiceManager;