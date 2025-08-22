# BMAD Agent 開發指南

## 1. 概述

本文檔為開發和擴展 BMAD-METHOD 框架中的 Agent 提供指導。BMAD Agent 是運行在 `bmad-api-service` 內部的 JavaScript 模組，負責執行特定類型的任務。

## 2. Agent 的結構與生命週期

### 2.1 基本結構

一個 BMAD Agent 是一個簡單的 JavaScript 文件，位於 `bmad-api-service/src/agents/` 目錄下。其命名規則為 `<agent_type>_agent.js`，例如 `pm_agent.js` 代表 Product Manager Agent。

文件需要導出一個核心函數：

```javascript
// src/agents/your_agent_type_agent.js

function processTask(taskDescription) {
  // 你的 Agent 邏輯
  // ...
  
  // 必須返回一個結果對象
  return {
    agent: 'BMAD_YourAgentType', // Agent 名稱
    task: taskDescription,       // 原始任務描述
    result: "...",               // 任務執行結果
    timestamp: new Date().toISOString() // 時間戳
  };
}

// 必須導出 processTask 函數
module.exports = {
  processTask
};
```

### 2.2 生命週期

1.  **請求到達**: 當 `POST /agents/dispatch` 請求到達 `bmad-api-service` 時，`agentController` 會根據請求中的 `agentName` (例如 "BMAD_PM") 確定要加載的 Agent 文件 (`pm_agent.js`)。
2.  **動態加載**: `agentController` 使用 `require()` 動態加載對應的 Agent 模組。
3.  **執行**: `agentController` 調用該模組導出的 `processTask` 函數，傳入請求中的 `task` 參數。
4.  **響應**: `processTask` 的返回值被包裝成 API 響應返回給客戶端。
5.  **模組緩存**: Node.js 會緩存已加載的模組。這意味著 Agent 文件的頂層代碼（模組加載時執行的代碼）只會運行一次。

## 3. 開發一個新的 Agent

### 3.1 創建 Agent 文件

1.  在 `bmad-api-service/src/agents/` 目錄下創建一個新文件，例如 `analyst_agent.js`。
2.  編輯文件，實現基本結構。

### 3.2 實現 `processTask` 邏輯

這是 Agent 的核心。你需要在這裡實現 Agent 的具體功能。

#### 3.2.1 簡單的響應式 Agent

對於不需要調用外部工具或進行複雜計算的 Agent，可以直接處理 `task` 字符串並返回結果。

```javascript
// src/agents/analyst_agent.js
console.log('Analyst Agent initialized'); // 只會在模組首次加載時打印

function processTask(task) {
  console.log(`Analyst Agent processing task: ${task}`);
  
  let result = "Analysis result placeholder.";
  
  // 簡單的關鍵詞匹配邏輯
  if (task.toLowerCase().includes('sentiment')) {
    result = "The overall sentiment of the provided text is positive.";
  } else if (task.toLowerCase().includes('trend')) {
    result = "The current trend in the data shows a 5% increase over the last quarter.";
  } else {
    result = `Task '${task}' received. Performing generic analysis... Done.`;
  }
  
  return {
    agent: 'BMAD_Analyst',
    task: task,
    result: result,
    timestamp: new Date().toISOString()
  };
}

module.exports = {
  processTask
};
```

#### 3.2.2 調用 MCP 工具的 Agent

BMAD Agent 本身無法直接調用 MCP 工具（如 `MCP_Toolbox` 中的工具）。要利用 MCP 的強大功能（如 LLM、記憶、其他工具），必須通過 `llm_query_executor.py` 腳本。

**實現方式：**

*   在你的 `processTask` 函數中，識別出需要強大能力的任務。
*   返回一個建議，提示用戶應該使用 `useLLM=true` 來調用。

```javascript
// src/agents/analyst_agent.js (增強版)

function processTask(task) {
  console.log(`Analyst Agent processing task: ${task}`);
  
  // 識別需要 LLM 的複雜任務
  const complexTasks = ['summarize', 'insight', 'predict', 'find pattern', 'generate report'];
  const needsLLM = complexTasks.some(keyword => task.toLowerCase().includes(keyword));
  
  if (needsLLM) {
    return {
      agent: 'BMAD_Analyst',
      task: task,
      result: "This task requires advanced analysis capabilities.",
      suggestion: "Please re-dispatch this task with 'useLLM=true' to leverage the full power of MCP tools.",
      timestamp: new Date().toISOString()
    };
  }

  // 處理簡單任務
  let result = `Simple analysis of '${task}' completed.`;
  // ... 簡單邏輯 ...
  
  return {
    agent: 'BMAD_Analyst',
    task: task,
    result: result,
    timestamp: new Date().toISOString()
  };
}

module.exports = {
  processTask
};
```

當用戶看到這個建議後，他們可以向 `POST /agents/dispatch` 發送一個新請求，並將請求體中的 `useLLM` 設置為 `true`。這將觸發 `server.js` 調用 `llm_query_executor.py`，從而間接利用了你的 Agent 的指令。

### 3.3 測試你的 Agent

1.  **啟動服務**: 確保 `bmad-api-service` 正在運行 (`node server.js` 或通過 `bmad-mcp-plugin`)。
2.  **發送請求**: 使用 `curl`、Postman 或 `bmad-mcp-plugin test` 命令來測試你的新 Agent。

```bash
# 使用 bmad-mcp-plugin 測試
bmad-mcp-plugin test --agent BMAD_Analyst --task "Analyze the sentiment of recent customer feedback"

# 或使用 curl
curl -X POST http://localhost:3000/agents/dispatch \
  -H "Content-Type: application/json" \
  -d '{"agentName": "BMAD_Analyst", "task": "Analyze the sentiment of recent customer feedback"}'
```

## 4. 最佳實踐

*   **清晰的命名**: Agent 文件和返回的 `agent` 名稱應清晰反映其職責。
*   **結構化輸出**: 儘量讓 `result` 字段的內容結構化，便於其他系統解析。
*   **錯誤處理**: 在 `processTask` 中使用 `try...catch` 來捕獲錯誤，並返回包含錯誤信息的結果。
*   **日誌記錄**: 使用 `console.log` 記錄關鍵步驟，便於調試。
*   **引導用戶**: 對於需要 LLM 能力的任務，明確引導用戶使用 `useLLM=true`。