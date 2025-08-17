# BMAD API 服務架構

## 概述

BMAD API 服務是一個圍繞 BMAD-METHOD 框架的 RESTful API 封裝。它允許外部系統以程式化的方式與基於 BMAD 的工作流程和程式碼庫管理功能進行互動。

## 系統上下文 (C1)

```mermaid
graph TD
    A[BMAD API 服務] --> B[BMAD 方法 CLI]
    C[客戶端應用程式] --> A
    A --> D[MCP 工具箱]
```

BMAD API 服務位於客戶端應用程式和底層的 BMAD 方法 CLI 之間。它也與 MCP 工具箱整合，以實現 LLM 功能。

## 容器 (C2)

```mermaid
graph TD
    A[BMAD API 服務 - Node.js/Express] --> B[BMAD 方法 CLI - 外部工具]
    A --> C[MCP 工具箱 - Python]
    D[客戶端應用程式] --> A
```

- **BMAD API 服務**: 一個使用 Express 構建的 Node.js 應用程式，負責處理 HTTP 請求和響應。
- **BMAD 方法 CLI**: 核心 BMAD 框架，作為一個單獨的 CLI 工具安裝，由 API 服務調用。
- **MCP 工具箱**: 一個基於 Python 的工具集，提供 LLM 整合和其他實用程序，API 服務可以利用它。
- **客戶端應用程式**: 任何使用 BMAD API 的系統。

## 組件 (C3)

### 主應用程式 (`server.js`)

- **Express 應用**: 核心 Express 應用程式實例。
- **輔助函數**:
  - `runBmadCommand`: 生成和管理 `npx bmad-method` 程序。
  - `runMcpScript`: 生成和管理 Python 程序以執行 MCP 工具箱腳本。
  - `ensureBmadProject`: 確保 `bmad-project` 目錄存在並已初始化。
- **API 端點**:
  - `GET /status`
  - `POST /codebase/flatten`
  - `POST /agents/dispatch`

### BMAD 項目目錄 (`bmad-project/`)

- **`.bmad-core/`**: 包含核心 BMAD 檔案和代理佔位符。
- **`bmad.config.js`**: BMAD 項目的配置檔案。

## 程式碼庫扁平化流程

1.  **API 請求**: 客戶端發送 `POST /codebase/flatten` 請求，包含 `inputDir` 和 `outputFile`。
2.  **驗證**: 伺服器驗證請求主體。
3.  **命令執行**: 伺服器調用 `runBmadCommand('flatten', ['-i', inputDir, '-o', outputFile])`。
4.  **程序生成**: `runBmadCommand` 生成 `npx bmad-method flatten ...` 作為子程序。
5.  **執行**: BMAD CLI 工具執行扁平化操作。
6.  **結果處理**: 伺服器等待程序完成並返回結果。

## 代理調度流程

1.  **API 請求**: 客戶端發送 `POST /agents/dispatch` 請求，包含 `agentName`、`task`，以及可選的 `useLLM`。
2.  **驗證**: 伺服器驗證請求主體。
3.  **LLM 檢查**: 如果 `useLLM` 為 true，伺服器會檢查 `GOOGLE_API_KEY`。
4.  **MCP 腳本執行**: 伺服器調用 `runMcpScript('llm_query_executor.py', [task], envVars)`。
5.  **程序生成**: `runMcpScript` 生成 `python llm_query_executor.py ...` 作為子程序，設定 `PYTHONPATH` 和環境變數。
6.  **Python 腳本執行**:
    - Python 腳本從 MCP 工具箱導入 `AgentHost`。
    - 它初始化 `AgentHost`。
    - 它使用 `AgentHost.search` 方法執行 `task`。
    - 結果被打印到 stdout。
7.  **結果處理**: 伺服器捕獲來自 Python 程序的 stdout 並在 API 響應中返回。

## 與 MCP 工具箱的整合

與 MCP 工具箱的整合主要是通過 `llm_query_executor.py` 腳本實現的。此腳本作為橋樑，允許 Node.js 服務訪問基於 Python 的 LLM 工具。

- **環境變數**: Node.js 服務通過環境變數將 `GOOGLE_API_KEY` 傳遞給 Python 腳本。
- **PYTHONPATH**: Node.js 服務修改 `PYTHONPATH` 以包含 `MCP_Toolbox` 目錄的路徑，使 Python 腳本能夠從中導入模組。
- **標準 I/O**: Node.js 和 Python 之間的通信通過標準輸入/輸出流進行。

## 資料流

```mermaid
sequenceDiagram
    participant Client as 客戶端
    participant BMAD_API as BMAD API
    participant BMAD_CLI as BMAD CLI
    participant MCP_Toolbox as MCP 工具箱
    participant LLM as LLM

    Client->>BMAD_API: POST /agents/dispatch {agentName, task, useLLM: true}
    BMAD_API->>BMAD_API: 驗證請求
    BMAD_API->>BMAD_API: 檢查 GOOGLE_API_KEY
    BMAD_API->>MCP_Toolbox: 生成 Python 程序 (llm_query_executor.py)
    MCP_Toolbox->>MCP_Toolbox: 導入 AgentHost
    MCP_Toolbox->>MCP_Toolbox: 初始化 AgentHost
    MCP_Toolbox->>LLM: 發送查詢 (通過 AgentHost)
    LLM->>MCP_Toolbox: 返回結果
    MCP_Toolbox->>BMAD_API: 將結果打印到 stdout
    BMAD_API->>Client: 返回結果
```

## 檔案管理

與 BMAD API 服務相關的檔案在項目目錄結構中進行管理。與 MCP 工具箱的檔案管理系統整合已計劃在未來開發中實現，以確保適當的跟蹤和組織。
