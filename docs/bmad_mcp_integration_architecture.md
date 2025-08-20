# BMAD-MCP 整合架構與文件

## 1. 概述

本文檔旨在詳細描述 BMAD-METHOD 框架與 MCP_Toolbox 之間的整合架構、數據流、關鍵組件以及開發指南。

## 2. 整體架構

```
+---------------------+        +-----------------------+
|   Qwen CLI /        |        | BMAD API Service      |
|   Gemini CLI        |<------>| (Node.js)             |
+---------------------+  REST  +-----------------------+
                                  |             |
                                  | REST        | Python/LLM
                                  v             v
                           +---------+    +--------------+
                           | Agents  |    | llm_query_   |
                           | (JS)    |    | executor.py  |
                           +---------+    +--------------+
                                            |
                                            | Uses
                                            v
                                  +-------------------+
                                  | MCP_Toolbox       |
                                  | - AgentHost       |
                                  | - Tools Registry  |
                                  | - Memory System   |
                                  +-------------------+
```

### 2.1 核心組件

1.  **BMAD API Service (`bmad-api-service/server.js`)**: 這是整個整合的核心，一個基於 Express.js 的 Node.js 服務。
2.  **BMAD Agents (`bmad-api-service/src/agents/*.js`)**: 位於 API 服務內部的 JavaScript 模組，實現具體的 Agent 邏輯。
3.  **LLM Query Executor (`bmad-api-service/mcp-scripts/llm_query_executor.py`)**: 一個 Python 腳本，作為 BMAD API Service 和 MCP_Toolbox LLM 能力之間的橋樑。
4.  **MCP_Toolbox**: 提供工具註冊、發現、記憶管理和 LLM 整合 (`AgentHost`)。

## 3. 數據流與交互

### 3.1 標準 Agent 調用 (`useLLM=false`)

1.  **請求**: 用戶通過 CLI 或其他客戶端向 `BMAD API Service` 發送 `POST /agents/dispatch` 請求，`useLLM=false`。
2.  **分派**: `server.js` 接收到請求後，調用 `controllers/agentController.js` 中的 `runBmadAgent` 函數。
3.  **加載與執行**: `agentController` 根據 `agentName` 動態加載對應的 Agent 腳本 (如 `src/agents/pm_agent.js`)，並調用其 `processTask` 方法。
4.  **響應**: Agent 執行任務並返回結果，`server.js` 將結果返回給客戶端。

### 3.2 LLM 增強 Agent 調用 (`useLLM=true`)

1.  **請求**: 用戶通過 CLI 或其他客戶端向 `BMAD API Service` 發送 `POST /agents/dispatch` 請求，`useLLM=true`，`task` 是一個自然語言指令。
2.  **分派**: `server.js` 接收到請求後，識別到 `useLLM=true`。
3.  **調用 Python 腳本**: `server.js` 調用 `mcp-scripts/llm_query_executor.py` Python 腳本，並將 `task` 作為命令行參數傳遞。
4.  **環境設置**: Node.js 程序會設置環境變量 (`GOOGLE_API_KEY`, `PYTHONPATH`) 以確保 Python 腳本能訪問到 MCP_Toolbox 和必要的 API 金鑰。
5.  **初始化 AgentHost**: `llm_query_executor.py` 導入並初始化 `services/tool_search_api/agent_host.py` 中的 `AgentHost` 類。
6.  **語義搜索與工具調用**: `AgentHost` 接收 `task` 指令，利用 LLM 理解其意圖，並根據 `data/project_tools_registry.json` 中的註冊信息搜尋、規劃和調用合適的工具。
7.  **執行與返回**: `AgentHost` 執行工具調用鏈，最終生成結果，並通過 `stdout` 將結果打印出來。
8.  **捕獲結果**: `server.js` 捕獲 Python 腳本的 `stdout` 輸出，作為 API 請求的最終結果。
9.  **響應**: `server.js` 將結果返回給客戶端。

## 4. 關鍵文件與實現細節

### 4.1 `bmad-api-service/server.js`

*   **路由**: 定義了 `/agents/dispatch`, `/codebase/flatten`, `/status` 等端點。
*   **LLM 整合邏輯**: 在 `/agents/dispatch` 路由中，根據 `useLLM` 標誌決定是調用本地 Agent 還是 Python 腳本。
*   **`runMcpScript` 函數**: 關鍵的輔助函數，用於執行 Python 腳本，正確設置 `PYTHONPATH` 和環境變量。

### 4.2 `bmad-api-service/mcp-scripts/llm_query_executor.py`

*   **橋樑角色**: 這是 BMAD 與 MCP_Toolbox LLM 能力整合的關鍵。
*   **環境變量**: 從環境變量中讀取 `GOOGLE_API_KEY` 並傳遞給 `AgentHost`。
*   **AgentHost 初始化**: 創建 `AgentHost` 實例，這是調用 MCP 工具的核心。
*   **結果輸出**: 將 `AgentHost.search()` 的結果打印到 `stdout`，供 Node.js 捕獲。

### 4.3 `MCP_Toolbox/services/tool_search_api/agent_host.py`

*   **LLM 核心**: 整合了 Google Qwen LLM (或其他配置的 LLM)。
*   **工具搜尋**: 根據自然語言指令，在 `project_tools_registry.json` 中搜尋匹配的工具。
*   **工具調用**: 執行搜尋到的工具，處理工具的輸出，並可能進行多輪工具調用。

### 4.4 `MCP_Toolbox/data/project_tools_registry.json`

*   **工具目錄**: 包含了 BMAD API Service 本身的註冊信息，使其也能作為一個 MCP 工具被發現和調用。

## 5. BMAD Agent 開發指南

### 5.1 創建新的 Agent

1.  在 `bmad-api-service/src/agents/` 目錄下創建一個新的 JavaScript 文件，命名為 `<agent_type>_agent.js` (例如 `developer_agent.js`)。
2.  在文件中導出一個 `processTask(task)` 函數。
3.  實現 Agent 的業務邏輯。
4.  (可選) Agent 可以調用 MCP 工具。這需要通過 `llm_query_executor.py` 腳本並設置 `useLLM=true` 來間接完成。

### 5.2 Agent 腳本範例

```javascript
// bmad-api-service/src/agents/developer_agent.js
console.log('Developer Agent initialized');

function processTask(task) {
  console.log(`Developer Agent processing task: ${task}`);
  // 這裡實現具體的開發者 Agent 邏輯
  // 例如：生成代碼、分析代碼庫、執行測試等
  
  // 為了利用 MCP 工具，應建議用戶使用 useLLM=true
  if (task.includes("create") || task.includes("generate")) {
      return {
        agent: 'BMAD_Developer',
        task: task,
        result: "This task requires LLM capabilities. Please call with useLLM=true.",
        suggestion: "Try: 'Use the Developer agent to generate a Python function for sorting a list.' with useLLM=true",
        timestamp: new Date().toISOString()
      };
  }
  
  // 簡單的模擬響應
  return {
    agent: 'BMAD_Developer',
    task: task,
    result: `Developer task '${task}' noted. Ready to assist with implementation details.`,
    timestamp: new Date().toISOString()
  };
}

module.exports = {
  processTask
};
```