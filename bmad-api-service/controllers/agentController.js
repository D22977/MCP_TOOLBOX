// bmad-api-service/controllers/agentController.js
const path = require('path');

// 模擬的 Agent 處理邏輯
const runBmadAgent = (agentName, task) => {
  return new Promise((resolve, reject) => {
    try {
      console.log(`[Agent Dispatch] Requested agent: ${agentName}`);
      
      // 根據 agentName 構造 Agent 檔案名
      // 假設請求的 agentName 是 "BMAD_PM"，我們希望加載 "pm_agent.js"
      const agentFileName = `${agentName.toLowerCase().replace('bmad_', '')}_agent.js`;
      console.log(`[Agent Dispatch] Constructed agent file name: ${agentFileName}`);
      
      // 構造 Agent 檔案的絕對路徑
      const agentPath = path.resolve(__dirname, `../src/agents/${agentFileName}`);
      console.log(`[Agent Dispatch] Resolved path: ${agentPath}`);

      let agentModule;
      
      // 嘗試從新的標準路徑加載
      try {
        agentModule = require(agentPath);
        console.log(`[Agent Dispatch] Successfully loaded agent module from: ${agentPath}`);
      } catch (e1) {
        // 如果失敗，嘗試從舊的 bmad-project 路徑加載
        console.log(`[Agent Dispatch] Failed to load from new path. Trying old path...`);
        try {
          const oldAgentPath = path.resolve(__dirname, `../bmad-project/.bmad-core/agents/${agentFileName}`);
          console.log(`[Agent Dispatch] Old path to try: ${oldAgentPath}`);
          agentModule = require(oldAgentPath);
          console.log(`[Agent Dispatch] Successfully loaded agent module from old path: ${oldAgentPath}`);
        } catch (e2) {
          // 如果都失敗，則返回錯誤
          console.error(`[Agent Dispatch] Failed to load agent module '${agentFileName}' from both new and old paths.`);
          console.error('[Agent Dispatch] New path error:', e1.message);
          console.error('[Agent Dispatch] Old path error:', e2.message);
          // 關鍵：打印堆疊追蹤以獲取更詳細的錯誤資訊
          console.error('[Agent Dispatch] Stack trace for new path error:', e1.stack);
          console.error('[Agent Dispatch] Stack trace for old path error:', e2.stack);
          return reject(new Error(`Agent '${agentName}' not found.`));
        }
      }

      // 調用 Agent 的 processTask 方法
      console.log(`[Agent Dispatch] Calling processTask on loaded agent module...`);
      const result = agentModule.processTask(task);
      console.log(`[Agent Dispatch] Agent processTask completed successfully.`);
      resolve(result);
    } catch (error) {
      console.error('[Agent Dispatch] Unexpected error in runBmadAgent:', error);
      // 關鍵：打印堆疊追蹤
      console.error('[Agent Dispatch] Stack trace for unexpected error:', error.stack);
      reject(error);
    }
  });
};

module.exports = {
  runBmadAgent
};