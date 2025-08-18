// bmad-mcp-plugin/manage_service.js
const ServiceManager = require('./utils/serviceManager');
const TestRunner = require('./utils/testRunner');
const { pluginLogger } = require('./utils/logger');
// 引入 util 來安全地打印錯誤對象
const util = require('util');

async function main() {
  const args = process.argv.slice(2);
  const command = args[0];

  const serviceManager = new ServiceManager();
  const testRunner = new TestRunner();

  switch (command) {
    case 'start':
      try {
        const result = await serviceManager.start();
        console.log(JSON.stringify(result, null, 2));
        process.exit(result.success ? 0 : 1);
      } catch (err) {
        console.error('Unexpected error during start:', util.inspect(err, { depth: 5 }));
        process.exit(1);
      }
      break;

    case 'stop':
      try {
        const result = await serviceManager.stop();
        console.log(JSON.stringify(result, null, 2));
        process.exit(result.success ? 0 : 1);
      } catch (err) {
        console.error('Unexpected error during stop:', util.inspect(err, { depth: 5 }));
        process.exit(1);
      }
      break;

    case 'status':
        try {
            const status = await serviceManager.getStatus();
            console.log(JSON.stringify(status, null, 2));
            process.exit(0);
        } catch (err) {
            console.error('Unexpected error during status check:', util.inspect(err, { depth: 5 }));
            process.exit(1);
        }
        break;
        
    case 'test':
      try {
        const result = await testRunner.runTest();
        console.log(JSON.stringify(result, null, 2));
        process.exit(result.success ? 0 : 1);
      } catch (err) {
        // 使用 util.inspect 來安全地打印可能包含循環引用的錯誤對象
        console.error('Unexpected error during test:', util.inspect(err, { depth: 5 }));
        process.exit(1);
      }
      break;

    case 'logs':
      // For now, we can just print the path to the log file
      // A more sophisticated implementation could tail the log or show recent entries
      console.log(`Plugin logs can be found at: ${require('./config').logs.pluginLogPath}`);
      console.log(`Service logs are captured by the service manager.`);
      // In a real implementation, you might use a library like 'tail' to stream logs
      // or read the last N lines from the file.
      break;

    default:
      console.log(`
Usage: node manage_service.js <command>

Commands:
  start     Start the BMAD API service
  stop      Stop the BMAD API service
  status    Get the status and resource usage of the service
  test      Run a test request against the service
  logs      Show information about log files

Configuration for the service and tests is loaded from config.js.
Ensure the .env file is set up correctly in the bmad-api-service directory.
      `);
      process.exit(1);
  }
}

main();