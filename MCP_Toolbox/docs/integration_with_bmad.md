# MCP Toolbox 與 BMAD 整合指南

## 1. 概述

本文檔詳細說明了 MCP Toolbox 與 BMAD (BMAD-METHOD) 系統的整合方式。這種整合旨在利用 MCP Toolbox 的強大工具生態、記憶管理和 LLM 能力來增強 BMAD 多智體系統的功能。

## 2. 整合架構

整合的核心思想是將 BMAD API Service 本身也註冊為 MCP Toolbox 生態系統中的一個工具。這樣，其他 MCP 兼容的系統（如 Qwen CLI, Gemini CLI）就可以通過 MCP Toolbox 來發現和調用 BMAD 的功能。

### 2.1 架構圖

```mermaid
graph TD
    subgraph "外部系統"
        A[Qwen CLI / Gemini CLI]
    end

    subgraph "MCP Toolbox 環境"
        B[MCP Tool Search API]
        C[MCP Toolbox Manager]
        D[AgentHost (LLM)]
        E[工具註冊表]
        F[記憶系統]
        G[BMAD API Service (作為工具註冊)]
    end

    subgraph "BMAD 環境"
        H[BMAD API Service 實例]
        I[BMAD Agents]
        J[MCP LLM 整合 (llm_query_executor.py)]
        K[MCP Toolbox (Python 庫)]
    end

    A -- "1. MCP 服務發現/HTTP 請求" --> B
    B -- "2. 工具查詢" --> E
    E -- "3. 返回 BMAD 工具信息" --> B
    B -- "4. (可選) 智能查詢處理" --> D
    D -- "5. 解釋用戶意圖，識別 BMAD 工具" --> B
    A -- "6. 直接 HTTP 請求到 BMAD API" --> H
    H -- "7. 調度 BMAD Agent" --> I
    H -- "8. (可選) 調用 MCP LLM" --> J
    J -- "9. 執行 Python 腳本" --> K
    K -- "10. 使用 AgentHost 查詢 LLM" --> D
    D -- "11. 返回 LLM 結果" --> K
    K -- "12. 返回結果" --> J
    J -- "13. 返回結果" --> H
    H -- "14. 返回結果" --> A
    C -- "管理本地工具和配置" --> B
    C -- "存儲/檢索記憶" --> F
    B -- "存儲/檢索記憶" --> F
    H -- "(可選) 存儲/檢索記憶" --> F

    style A fill:#ffe4c4,stroke:#333
    style B fill:#98fb98,stroke:#333
    style C fill:#98fb98,stroke:#333
    style D fill:#98fb98,stroke:#333
    style E fill:#f0e68c,stroke:#333
    style F fill:#f0e68c,stroke:#333
    style G fill:#dda0dd,stroke:#333,stroke-dasharray: 5 5
    style H fill:#87ceeb,stroke:#333
    style I fill:#87ceeb,stroke:#333
    style J fill:#87ceeb,stroke:#333
    style K fill:#98fb98,stroke:#333

    note right of A
        終端驅動的 AI Agent。
        用戶的主要交互界面。
        可以通過 MCP 或 HTTP 與 BMAD 交互。
    end note

    note right of B
        MCP Toolbox 的核心服務。
        提供工具搜索和智能查詢接口。
    end note

    note right of C
        Python 應用的統一入口。
        管理本地 MCP 工具。
    end note

    note right of D
        LLM 驅動的 Agent 主機。
        負責理解查詢和調用工具。
    end note

    note right of E
        中央工具註冊表 (JSON)。
        定義了所有可用的工具及其元數據。
        包含 BMAD API Service 的註冊信息。
    end note

    note right of F
        MCP 記憶系統。
        存儲上下文、歷史和用戶偏好。
    end note

    note right of G
        BMAD API Service 在註冊表中的條目。
        這是一個邏輯表示，不是獨立進程。
    end note

    note right of H
        實際運行的 BMAD API Service 進程。
        負責調度 BMAD Agents。
        可以調用 MCP Toolbox 的 LLM 功能。
    end note

    note right of I
        BMAD 中定義的獨立 Agent (如 PM, BA)。
    end note

    note right of J
        BMAD 內部用於調用 MCP LLM 的 Python 腳本。
    end note

    note right of K
        MCP Toolbox 的 Python 庫。
        提供 AgentHost、記憶系統等核心功能。
        被 llm_query_executor.py 腳本調用。
    end note
```

## 3. 整合點詳述

### 3.1 BMAD API Service 作為 MCP 工具註冊

BMAD API Service 已在 `project_tools_registry.json` 中註冊為一個工具：

```json
{
  "id": "tool_23",
  "name": "BMAD API Service",
  "description": "A RESTful API wrapper for the BMAD-METHOD framework, enabling programmatic interaction with BMAD Agents and workflows.",
  "path": "C:/dev/bmad-api-service",
  "runtime": "nodejs",
  "install_command": "npm install",
  "start_command": "node server.js",
  "category": "multi_agent_framework",
  "project": "bmad_integration",
  "status": "active",
  "metadata": {
    "api_endpoints": ["/status", "/codebase/flatten", "/agents/dispatch"],
    "llm_integration": true,
    "llm_integration_script": "mcp-scripts/llm_query_executor.py"
  }
}
```

這意味著：
1.  **發現**: 任何通過 `Tool Search API` 查詢工具的系統都能發現 BMAD API Service。
2.  **元數據**: 註冊表提供了啟動 BMAD 服務所需的信息（路徑、命令）以及其 API 端點列表。
3.  **分類**: 它被歸類為 `multi_agent_framework`，便於過濾和管理。

### 3.2 LLM 功能增強 (`useLLM=true`)

這是 BMAD 與 MCP Toolbox 最深層次的整合。

1.  **觸發**: 當向 BMAD API Service 的 `/agents/dispatch` 端點發送請求，並將 `useLLM` 設為 `true` 時，觸發此整合。
2.  **腳本調用**: BMAD API Service (`server.js`) 會調用位於 `bmad-api-service/mcp-scripts/` 目錄下的 `llm_query_executor.py` 腳本。
3.  **環境設置**: `llm_query_executor.py` 腳本會設置 `PYTHONPATH`，將 `MCP_Toolbox` 目錄包含進去。
4.  **庫導入**: 腳本從 MCP Toolbox 導入 `services.tool_search_api.agent_host.AgentHost`。
5.  **AgentHost 初始化**: `AgentHost` 使用 Google API Key 初始化 Gemini LLM 和嵌入模型，加載並索引 `project_tools_registry.json` 中的所有工具（包括它自己！），然後創建一個 LangGraph Agent。
6.  **任務執行**: `llm_query_executor.py` 將用戶的 `task` 字串傳遞給 `AgentHost.search(query)`。
7.  **LLM 處理**: `AgentHost` 內部的 Agent 使用 LLM 來理解 `task`，並可能決定調用其他已註冊的工具（通過語義搜索找到它們）來完成任務。
8.  **結果返回**: `AgentHost` 將 LLM 生成的最終文本答案打印到標準輸出 (stdout)。
9.  **API 響應**: `llm_query_executor.py` 的 stdout 被 BMAD API Service 捕獲，作為 JSON 響應中的 `result` 字串返回給調用者。

### 3.3 (未來) 記憶系統整合

MCP Toolbox 提供了 `systems/mcp_memory_system.py` 來管理記憶。未來可以將此功能整合到 BMAD 中：
1.  **存儲 Agent 狀態**: 將 BMAD Agent 的執行歷史、決策過程存儲在 MCP 記憶中。
2.  **上下文恢復**: 當新的 BMAD 會話啟動時，可以從 MCP 記憶中加載之前的上下文，實現狀態的連續性。這與 `OXYGENT_MCP_整合實施計劃.md` 中提到的挑戰和解決方案一致。
3.  **共享記憶**: 讓 BMAD Agent 與其他 MCP 系統（如 Qwen CLI, OXYGENT）共享記憶，實現更協作的工作流。

## 4. 使用流程示例

### 4.1 Qwen CLI 通過 MCP 調用 BMAD (智能搜索)

1.  **用戶輸入**: 用戶在 Qwen CLI 中輸入 "請使用 BMAD PM Agent 為我們的新功能生成一份 PRD"。
2.  **MCP 查詢**: Qwen CLI 通過 MCP 協議向 `Tool Search API` 的 `/intelligent-search` 端點發送查詢 "生成產品需求文檔的工具"。
3.  **智能處理**: `AgentHost` 接收到查詢，使用 LLM 理解意圖，並通過語義搜索在註冊表中找到 "BMAD API Service" 工具。
4.  **指令生成**: `AgentHost` 可能生成更精確的指令，例如 "向 BMAD API Service (http://localhost:3000) 的 /agents/dispatch 端點發送 POST 請求，agentName 設為 'BMAD_PM'，task 設為 '為新功能生成 PRD'"。
5.  **HTTP 請求**: Qwen CLI 根據收到的指令（或自行判斷），向 `http://localhost:3000/agents/dispatch` 發送 HTTP POST 請求：
    ```json
    {
      "agentName": "BMAD_PM",
      "task": "為我們的新功能（一個智能待辦事項列表）生成一份詳細的產品需求文檔 (PRD)。"
    }
    ```
6.  **BMAD 處理**: BMAD API Service 接收到請求，調用 `pm_agent.js` 中的邏輯（當前是模擬的）生成 PRD。
7.  **結果返回**: BMAD 將模擬的 PRD 結果返回給 Qwen CLI。
8.  **結果呈現**: Qwen CLI 將結果以自然語言的形式呈現給用戶。

### 4.2 Qwen CLI 通過 MCP 調用 BMAD (LLM 增強)

1.  **用戶輸入**: 用戶在 Qwen CLI 中輸入 "請使用 BMAD BA Agent 分析一下我們新功能的安全需求，並參考 OWASP Top 10"。
2.  **HTTP 請求**: Qwen CLI 直接向 `http://localhost:3000/agents/dispatch` 發送 HTTP POST 請求，但這次 `useLLM` 設為 `true`：
    ```json
    {
      "agentName": "BMAD_BA",
      "task": "分析新功能（智能待辦事項列表）的安全需求，並參考 OWASP Top 10。",
      "useLLM": true
    }
    ```
3.  **BMAD 觸發 LLM**: BMAD API Service 接收到請求，識別到 `useLLM=true`，於是調用 `mcp-scripts/llm_query_executor.py` 腳本，並將 `task` 傳遞給它。
4.  **LLM 整合**: `llm_query_executor.py` 執行上述 3.2 節描述的流程，最終調用 MCP Toolbox 的 `AgentHost` 來處理這個複雜的查詢。
5.  **LLM 處理**: `AgentHost` 中的 LLM 進行深度分析，可能調用內部工具（如果有的話）或僅基於其知識生成詳細的安全分析報告。
6.  **結果返回**: LLM 的最終答案通過 `llm_query_executor.py` 的 stdout 返回給 BMAD API Service，再由 BMAD API Service 返回給 Qwen CLI。
7.  **結果呈現**: Qwen CLI 將詳細的安全分析報告呈現給用戶。

## 5. 配置與部署

### 5.1 環境變數

為了使 LLM 整合正常工作，必須在運行 BMAD API Service 的環境中設置以下環境變數：

*   `GOOGLE_API_KEY`: 用於訪問 Google Gemini API 的金鑰。這是 `AgentHost` 和 `llm_query_executor.py` 所必需的。
*   (可選) `BMAD_PORT`: 覆蓋 BMAD API Service 默認監聽的端口 (3000)。

這些通常通過 `bmad-api-service` 目錄下的 `.env` 文件來設置。

### 5.2 工具註冊表維護

當 BMAD API Service 的功能發生變化（例如添加了新的 API 端點或修改了啟動方式）時，應及時更新 `project_tools_registry.json` 中對應的工具條目，特別是 `metadata` 部分。

## 6. 最佳實踐與建議

1.  **優先使用 MCP 工具**: 在 BMAD Agents 的開發中，應優先考慮使用 MCP Toolbox 提供的現有工具，而不是重新發明輪子。
2.  **記憶寫入**: 對於重要的 Agent 操作或決策，建議將其記錄到 MCP Toolbox 的記憶系統中，以利於審計和上下文恢復。
3.  **錯誤處理**: 在 `llm_query_executor.py` 和 BMAD API Service 之間的交互中，應有完善的錯誤處理機制，以應對 LLM 調用失敗或腳本執行錯誤。
4.  **安全性**: 確保 `GOOGLE_API_KEY` 等敏感信息通過安全的方式（如環境變數、密鑰管理器）提供，切勿硬編碼。
5.  **監控**: 對 BMAD API Service 和 `Tool Search API` 的運行狀態進行監控，確保服務的可用性。

## 7. 結論

通過將 BMAD API Service 註冊為 MCP 工具並深度整合 MCP Toolbox 的 LLM 能力，我們建立了一個強大的、可擴展的、智能的工作流自動化平台。這種整合不僅增強了 BMAD 本身的能力，也使其能夠無縫地融入更廣泛的 MCP 生態系統，與 Qwen CLI、Gemini CLI 等先進 AI 工具協同工作。