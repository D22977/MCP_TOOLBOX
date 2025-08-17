# RFC: BMAD API Service - 多智體工作流引擎 API

## 1. 概述

**標題**: BMAD API Service - 多智體工作流引擎 API
**作者**: [您的姓名]
**狀態**: 草稿 (Draft)
**創建日期**: 2025-08-17
**相關組件**: BMAD-METHOD, MCP Toolbox

### 1.1 目的

本文檔定義了 BMAD API Service 的 API 接口、行為和與其他系統（特別是 MCP Toolbox）的整合方式。其目的是為開發者、Qwen CLI、Gemini CLI 以及任何希望與 BMAD 系統交互的客戶端應用提供清晰、一致的規範。

### 1.2 背景與動機

BMAD (BMAD-METHOD) 是一個基於 Agent 的框架，旨在通過多智體協作來管理和執行複雜的工作流程。為了使這些功能可程式化並易於集成，BMAD API Service 提供了一個 RESTful API 封裝。

此 RFC 的動機是：
1.  **標準化接口**: 為 BMAD 的核心功能（Agent 調度、程式碼庫操作）提供穩定的 API。
2.  **促進整合**: 明確定義與 MCP Toolbox 的整合點，特別是 LLM 功能的增強。
3.  **支持 CLI 集成**: 為 Qwen CLI 和 Gemini CLI 等終端 AI 提供清晰的調用規範。
4.  **提升可維護性**: 通過文檔化 API，提高項目的可維護性和可擴展性。

## 2. API 詳細規範

### 2.1 端點列表

| 方法 | 路徑 | 描述 |
| :--- | :--- | :--- |
| `GET` | `/status` | 檢查 API 服務是否正在運行。 |
| `POST` | `/codebase/flatten` | 將程式碼庫目錄扁平化為 XML 檔案。 |
| `POST` | `/agents/dispatch` | 調度 BMAD Agent 執行任務。 |

### 2.2 `GET /status`

#### 請求

- **方法**: `GET`
- **路徑**: `/status`
- **認證**: 無
- **請求體**: 無

#### 回應

- **成功 (200 OK)**:
  - **內容類型**: `application/json`
  - **回應體**:
    ```json
    {
      "service": "BMAD API Service",
      "status": "running",
      "timestamp": "2023-10-27T10:00:00.000Z"
    }
    ```
- **錯誤**: 此端點預期始終成功，除非服務本身崩潰。

### 2.3 `POST /codebase/flatten`

#### 請求

- **方法**: `POST`
- **路徑**: `/codebase/flatten`
- **認證**: 無 (未來可考慮)
- **請求體**:
  - **內容類型**: `application/json`
  - **屬性**:
    - `inputDir` (string, required): 要扁平化的輸入目錄路徑。
    - `outputFile` (string, required): 輸出 XML 檔案的路徑。

  - **示例**:
    ```json
    {
      "inputDir": "/path/to/project/src",
      "outputFile": "/path/to/output/project_structure.xml"
    }
    ```

#### 回應

- **成功 (200 OK)**:
  - **內容類型**: `application/json`
  - **回應體**:
    ```json
    {
      "message": "Codebase flattened successfully",
      "inputDir": "/path/to/project/src",
      "outputFile": "/path/to/output/project_structure.xml",
      "details": {
        "stdout": "... (來自 bmad-method flatten 命令的標準輸出)...",
        "stderr": "... (來自 bmad-method flatten 命令的標準錯誤)..."
      }
    }
    ```

- **錯誤**:
  - **400 Bad Request**: 請求體無效（缺少 `inputDir` 或 `outputFile`）。
    ```json
    {
      "error": "Input directory and output file are required"
    }
    ```
  - **500 Internal Server Error**: 扁平化過程失敗（例如，`bmad-method` 命令執行錯誤）。
    ```json
    {
      "error": "Failed to flatten codebase",
      "details": "Error message from bmad-method"
    }
    ```

### 2.4 `POST /agents/dispatch`

這是 BMAD API 的核心端點，用於調度和執行 Agent 任務。

#### 請求

- **方法**: `POST`
- **路徑**: `/agents/dispatch`
- **認證**: 無 (未來可考慮)
- **請求體**:
  - **內容類型**: `application/json`
  - **屬性**:
    - `agentName` (string, required): 要調度的 Agent 名稱（必須在 `bmad.config.js` 中定義）。
    - `task` (string, required): 要分配給 Agent 的任務描述。
    - `useLLM` (boolean, optional, default: `false`): 是否使用 MCP Toolbox 的 LLM 功能來增強 Agent 的執行。

  - **示例 (標準調度)**:
    ```json
    {
      "agentName": "BMAD_PM",
      "task": "Generate a PRD for a user authentication module."
    }
    ```

  - **示例 (使用 LLM 增強)**:
    ```json
    {
      "agentName": "BMAD_BA",
      "task": "Analyze the security requirements for the user authentication module, considering OWASP Top 10.",
      "useLLM": true
    }
    ```

#### 回應

- **成功 (標準調度, 200 OK)**:
  - **內容類型**: `application/json`
  - **回應體**:
    ```json
    {
      "agent": "BMAD_PM",
      "task": "Generate a PRD for a user authentication module.",
      "status": "dispatched",
      "timestamp": "2023-10-27T10:00:00.000Z"
    }
    ```
    *注意：當前實現中，標準調度是模擬的，並未真正執行 Agent 邏輯。*

- **成功 (LLM 增強, 200 OK)**:
  - **內容類型**: `application/json`
  - **回應體**:
    ```json
    {
      "agent": "BMAD_BA",
      "task": "Analyze the security requirements for the user authentication module, considering OWASP Top 10.",
      "status": "completed_with_llm",
      "result": "根據您的要求，這是一個初步的安全需求分析：\n\n1. 身份驗證：強密碼策略、多因素身份驗證 (MFA)。\n2. 會話管理：安全的會話令牌、超時機制。\n3. 輸入驗證：防止 SQL 注入、跨站腳本 (XSS) 攻擊。\n... (更多由 LLM 生成的內容)",
      "timestamp": "2023-10-27T10:00:00.000Z"
    }
    ```
    *注意：`result` 欄位包含從 MCP Toolbox 的 `AgentHost` 返回的最終答案。*

- **錯誤**:
  - **400 Bad Request**: 請求體無效（缺少 `agentName` 或 `task`）。
    ```json
    {
      "error": "Agent name and task are required"
    }
    ```
  - **400 Bad Request**: 指定的 `agentName` 不存在。
    ```json
    {
      "error": "Agent 'UNKNOWN_AGENT' not found."
    }
    ```
  - **500 Internal Server Error**: Agent 調度失敗（例如，內部伺服器錯誤）。
    ```json
    {
      "error": "Failed to dispatch agent"
    }
    ```
  - **500 Internal Server Error**: LLM 執行失敗（例如，MCP Toolbox 腳本錯誤、API 金鑰未設置）。
    ```json
    {
      "error": "Failed to execute task with LLM",
      "details": "Error message from llm_query_executor.py or MCP Toolbox"
    }
    ```

## 3. 與 MCP Toolbox 的整合

### 3.1 LLM 整合 (`useLLM=true`)

當 `/agents/dispatch` 請求的 `useLLM` 參數為 `true` 時，BMAD API Service 會觸發與 MCP Toolbox 的深度整合流程：

1.  **環境檢查**: API 服務檢查 `GOOGLE_API_KEY` 環境變數是否已設置。
2.  **腳本調用**: API 服務調用位於 `mcp-scripts/` 目錄下的 `llm_query_executor.py` Python 腳本。
3.  **環境設置**: `llm_query_executor.py` 腳本設置 `PYTHONPATH` 以包含 `MCP_Toolbox` 目錄，確保能正確導入其模組。
4.  **AgentHost 初始化**: 腳本從 MCP Toolbox 導入 `services.tool_search_api.agent_host.AgentHost` 類別。
5.  **LLM 調用**: `AgentHost` 使用 Google Gemini 初始化 LLM 和嵌入模型，加載並索引 `project_tools_registry.json` 中的工具，然後執行傳入的 `task` 查詢。
6.  **結果返回**: `AgentHost` 將 LLM 生成的最終答案打印到標準輸出 (stdout)。
7.  **API 響應**: `llm_query_executor.py` 的 stdout 被 BMAD API 服務捕獲，作為 `result` 字串包含在對客戶端的 JSON 回應中。

### 3.2 工具註冊與發現

MCP Toolbox 的 `data/project_tools_registry.json` 是工具生態系統的核心。BMAD Agents 或其調用的 LLM 可以（未來）利用這個註冊表來發現和調用額外的工具來完成複雜任務。

### 3.3 記憶系統 (潛在整合點)

MCP Toolbox 的記憶系統 (`systems/mcp_memory_system.py`) 可以用來存儲 Agent 的執行歷史、用戶偏好或任務上下文。未來版本的 BMAD API 可以整合此功能，以實現更智能的行為。目前此整合尚未實現。

## 4. 安全性考量

- **API 金鑰管理**: 使用 LLM 功能需要 `GOOGLE_API_KEY`。此金鑰應通過伺服器的環境變數安全地提供，不應硬編碼或通過請求體傳遞。
- **輸入驗證**: 所有 API 端點都應對輸入進行驗證，以防止注入攻擊或意外錯誤。
- **訪問控制**: 當前版本沒有實現認證或授權。在生產環境中，應考慮添加 API 金鑰或 OAuth2 等機制。
- **依賴項**: 依賴於外部的 `bmad-method` CLI 工具和 MCP Toolbox。應確保這些依賴項的安全性和穩定性。

## 5. 向後兼容性

- 對 API 的任何更改都應遵循語義化版本控制。
- 新增端點或為現有端點添加新的可選參數通常向後兼容。
- 修改現有端點的請求/回應格式或使其行為發生重大變化將是不兼容的更改，需要增加主版本號。

## 6. 測試策略

- 為每個 API 端點編寫單元測試和集成測試。
- 測試應涵蓋成功路徑和各種錯誤條件。
- 使用模擬 (mocking) 來隔離對 `bmad-method` CLI 和 MCP Toolbox 腳本的外部調用。

## 7. 結論

BMAD API Service 通過提供標準化的 RESTful 接口，將 BMAD-METHOD 框架的功能暴露給外部世界。其與 MCP Toolbox 的整合，特別是通過 `useLLM` 參數啟用的 LLM 功能，極大地增強了 Agent 的能力。此 RFC 為該 API 的當前狀態和未來發展提供了清晰的規範，並為與 Qwen CLI、Gemini CLI 等工具的整合奠定了基礎。