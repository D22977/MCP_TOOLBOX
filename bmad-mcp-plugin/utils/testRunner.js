// bmad-mcp-plugin/utils/testRunner.js
const axios = require('axios');
const config = require('../config');
const { pluginLogger } = require('./logger');

class TestRunner {
  constructor() {
    this.testConfig = config.test;
    this.log = pluginLogger;
  }

  /**
   * Runs a test against the BMAD API service.
   * @param {Object} [payload] - The payload to send in the POST request. Defaults to config.test.defaultPayload.
   * @returns {Promise<{success: boolean, message: string, data?: any, error?: any}>}
   */
  async runTest(payload = this.testConfig.defaultPayload) {
    this.log.info(`Starting test run against ${this.testConfig.url}...`);
    
    try {
      const response = await axios.post(this.testConfig.url, payload, {
        timeout: this.testConfig.timeout,
        headers: {
          'Content-Type': 'application/json'
        }
      });

      this.log.info('Test request completed successfully.');
      
      // Check if the response indicates an error from our API
      if (response.data && response.data.error) {
        this.log.error(`API returned an error: ${response.data.error}`);
        if (response.data.details) {
          this.log.error(`API Error Details: ${response.data.details}`);
        }
        return {
          success: false,
          message: `API Error: ${response.data.error}`,
          error: response.data.details || response.data.error
        };
      }

      // If successful, log the result
      this.log.info(`Test successful. Response received:`);
      this.log.info(JSON.stringify(response.data, null, 2));
      
      return {
        success: true,
        message: 'Test completed successfully.',
        data: response.data
      };

    } catch (error) {
      this.log.error(`Test failed: ${error.message}`);
      
      if (error.response) {
        // The request was made and the server responded with a status code
        // that falls out of the range of 2xx
        this.log.error(`API Response Status: ${error.response.status}`);
        this.log.error(`API Response Data: ${JSON.stringify(error.response.data, null, 2)}`);
        return {
          success: false,
          message: `API Request failed with status ${error.response.status}`,
          error: error.response.data
        };
      } else if (error.request) {
        // The request was made but no response was received
        this.log.error('No response received from the API. Is the service running and accessible?');
        return {
          success: false,
          message: 'No response received from the API. Is the service running and accessible?',
          error: error.request
        };
      } else {
        // Something happened in setting up the request that triggered an Error
        this.log.error(`Error setting up the request: ${error.message}`);
        return {
          success: false,
          message: `Error setting up the request: ${error.message}`,
          error: error.message
        };
      }
    }
  }
}

module.exports = TestRunner;