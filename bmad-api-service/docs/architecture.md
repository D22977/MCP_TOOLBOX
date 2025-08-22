# BMAD API Service 系統架構 (更新版)

## 1. 概述

BMAD API Service 是一個基於 Node.js 和 Express 的 RESTful API 服務，旨在作為 BMAD-METHOD 多智體框架的入口點。它負責接收外部請求、調度 BMAD Agents、管理程式碼庫，並與 MCP Toolbox 進行整合以擴展其功能。

## 2. 系統架構

### 2.1 組件圖 (更新版)

```mermaid
componentDiagram
    package "BMAD API Service (Node.js)" {
        component [BMAD API Service - Express App] as bmad_api
        component [Service Manager] as service_manager
        component [Agent Controller] as agent_controller
        component [Test Runner] as test_runner
        component [Logger] as logger
        component [Config] as config
    }
    
    package "外部系統" {
        component [BMAD Method CLI] as bmad_cli
        component [MCP Toolbox (Python)] as mcp_toolbox
        component [Google Gemini] as gemini
        component [Client Applications] as clients
    }
    
    bmad_api --> agent_controller : 使用
    bmad_api --> service_manager : 使用
    bmad_api --> test_runner : 使用
    bmad_api --> logger : 使用
    bmad_api --> config : 使用
    agent_controller --> service_manager : 調用
    service_manager --> bmad_cli : 執行命令
    service_manager --> mcp_toolbox : 執行腳本
    mcp_toolbox --> gemini : API 請求
    clients --> bmad_api : HTTP 請求
    
    note right of bmad_api
        核心 Express 應用。
        處理 HTTP 請求和響應。
        管理應用生命週期。
    end note
    
    note right of agent_controller
        處理 Agent 相關請求。
        根據 useLLM 標誌決定
        調用 ServiceManager 或
        執行 MCP Python 腳本。
    end note
    
    note right of service_manager
        管理與外部程序的交互。
        執行 BMAD CLI 命令。
        執行 MCP Python 腳本。
    end note
    
    note right of test_runner
        執行針對 API 的自動化測試。
    end note
    
    note right of mcp_toolbox
        提供標準化工具集。
        包含記憶系統、資料庫管理、
        LLM 整合 (通過 AgentHost - 未來實現)、
        網路代理 (MCPProxy) 等。
    end note
```

### 2.2 技術棧

*   **Runtime**: Node.js
*   **Web Framework**: Express.js
*   **Process Management**: Built-in `child_process` module
*   **Environment Management**: `dotenv`
*   **Logging**: (可選) Winston
*   **Testing**: (可選) Jest, Supertest
*   **Integration**: Python scripts for interacting with MCP Toolbox

## 3. 資料流與交互

### 3.1 啟動流程

1.  **初始化**: `server.js` 啟動，載入環境變數和配置。
2.  **專案設置**: `ensureBmadProject()` 確保 `bmad-project` 目錄存在並已初始化。
3.  **路由設置**: 設置所有 API 端點。
4.  **服務監聽**: 開始監聽指定端口 (預設 3000)。

### 3.2 請求處理流程

#### 3.2.1 `/agents/dispatch` (標準 Agent)

1.  **請求接收**: 客戶端發送 POST 請求到 `/agents/dispatch`，`useLLM=false`。
2.  **路由處理**: `agentController.js` 接收請求。
3.  **驗證**: 驗證 `agentName` 和 `task` 是否存在。
4.  **Agent 調度**: `agentController.js` 根據 `agentName` 動態載入對應的 Agent 模組 (`src/agents/*.js`)。
5.  **任務執行**: 調用 Agent 模組的 `processTask` 方法。
6.  **響應返回**: 將 Agent 的執行結果返回給客戶端。

#### 3.2.2 `/agents/dispatch` (LLM 增強 Agent)

1.  **請求接收**: 客戶端發送 POST 請求到 `/agents/dispatch`，`useLLM=true`。
2.  **路由處理**: `agentController.js` 接收請求。
3.  **驗證**: 驗證 `agentName`、`task` 和 `GOOGLE_API_KEY` 環境變數。
4.  **腳本調用**: `service_manager.runMcpScript()` 被調用，執行 `mcp-scripts/llm_query_executor.py`。
5.  **環境設置**: 設置 `PYTHONPATH`、`GOOGLE_API_KEY` 和 `MCP_API_KEY_GOOGLE_GEMINI`。
6.  **Python 腳本執行**: Python 腳本啟動。
7.  **MCP 整合**: Python 腳本導入 MCP Toolbox 工具，初始化 `MCPProxy` (如果可用)。
8.  **任務處理**: Python 腳本執行 LLM 相關任務 (目前為演示流程)。
9.  **結果返回**: Python 腳本將結果打印到 stdout。
10. **結果捕獲**: Node.js 捕獲 Python 腳本的 stdout。
11. **響應返回**: 將結果返回給客戶端。

#### 3.2.3 `/codebase/flatten`

1.  **請求接收**: 客戶端發送 POST 請求到 `/codebase/flatten`。
2.  **路由處理**: 對應的路由處理函數接收請求。
3.  **驗證**: 驗證 `inputDir` 和 `outputFile` 是否存在。
4.  **命令執行**: `service_manager.runBmadCommand()` 被調用，執行 `npx bmad-method flatten ...`。
5.  **BMAD CLI 執行**: BMAD CLI 執行扁平化操作。
6.  **結果返回**: 將命令執行結果返回給客戶端。

## 4. 與 MCP Toolbox 的整合

### 4.1 整合點

*   **LLM 功能**: 通過 `mcp-scripts/llm_query_executor.py` 腳本調用 MCP Toolbox 的 LLM 能力 (未來實現 `AgentHost`)。
*   **工具調用**: Python 腳本可以訪問和調用 MCP Toolbox 中註冊的所有標準工具。
*   **記憶系統**: 未來可以通過 Python 腳本與 MCP Toolbox 的 `MCPMemorySystem` 進行交互，實現狀態持久化。

### 4.2 整合方式

*   **環境變數**: Node.js 通過設置環境變數 (`PYTHONPATH`, `GOOGLE_API_KEY`) 為 Python 腳本提供必要的配置。
*   **標準輸出**: Python 腳本將結果通過 stdout 返回給 Node.js。
*   **標準錯誤**: Python 腳本將錯誤信息通過 stderr 返回給 Node.js，用於日誌記錄。

## 5. 配置與部署

### 5.1 配置

*   **環境變數**: 通過 `.env` 文件或系統環境變數進行配置，如 `PORT`, `GOOGLE_API_KEY`。
*   **專案配置**: `bmad.config.js` 定義了 Agent 配置。

### 5.2 部署

*   **本地開發**: 直接運行 `node server.js`。
*   **生產環境**: 可使用 PM2 等進程管理工具進行部署。

## 6. 未來發展方向

*   **實現 AgentHost**: 在 MCP Toolbox 中實現 `AgentHost`，提供更強大的 LLM 代理能力。
*   **深化記憶整合**: 在 BMAD API Service 中集成 MCP Toolbox 的 `MCPMemorySystem`。
*   **豐富 Agent 邏輯**: 完善 `src/agents/` 目錄下的 Agent 實現，使其能執行更具體的任務。
*   **增強錯誤處理**: 實現更全面的錯誤處理和恢復機制。
*   **安全增強**: 實現身份驗證和授權機制。