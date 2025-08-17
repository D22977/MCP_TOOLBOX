# BMAD 多智體系統與 MCP 工具箱整合

## 概述

BMAD (BMAD-METHOD) 是一個基於 Agent 的框架，旨在通過多智體協作來管理和執行複雜的工作流程。它與 MCP (Model Context Protocol) Toolbox 整合，以利用其豐富的工具集、記憶管理和 LLM 整合能力。

## BMAD 多智體系統架構

### 核心組件

1.  **Agents**: 獨立的、具有特定角色和職責的實體。在 `bmad-project/bmad.config.js` 中定義。
    - **BMAD_PM (Product Manager)**: 負責產品管理任務，例如生成 PRD。
    - **BMAD_BA (Business Analyst)**: 負責業務分析任務，例如需求分析。
2.  **BMAD CLI (`bmad-method`)**: 核心命令行工具，提供程式碼庫管理和 Agent 調度等基礎功能。
3.  **BMAD API Service**: 一個 Node.js 封裝，通過 RESTful API 提供對 BMAD CLI 功能的訪問。
4.  **Agent Entrypoints**: 每個 Agent 都有一個對應的 JavaScript 檔案（如 `pm_agent.js`, `ba_agent.js`），定義了其核心邏輯。

### 當前實現

目前的實現是一個基礎的多智體系統框架：
- `bmad.config.js` 定義了兩個 Agent：`BMAD_PM` 和 `BMAD_BA`。
- `pm_agent.js` 和 `ba_agent.js` 包含了簡單的任務處理邏輯，模擬了 Agent 的行為。
- `server.js` 中的 `/agents/dispatch` API 端點可以根據 `agentName` 調用這些 Agent。

```javascript
// server.js 中的簡化版 Agent 調度邏輯
app.post('/agents/dispatch', async (req, res) => {
  const { agentName, task } = req.body;

  // 根據 agentName 動態加載對應的 Agent 模組
  let agentModule;
  try {
    agentModule = require(`./bmad-project/.bmad-core/agents/${agentName.toLowerCase()}_agent.js`);
  } catch (e) {
    return res.status(400).json({ error: `Agent '${agentName}' not found.` });
  }

  // 調用 Agent 的 processTask 方法
  const result = agentModule.processTask(task);
  res.json(result);
});
```

## 與 MCP Toolbox 的整合

MCP Toolbox 為 BMAD 系統提供了強大的擴展能力，特別是在工具使用和 LLM 整合方面。

### 整合點

1.  **LLM 增強 Agent 能力**:
    - **API 端點**: `/agents/dispatch` 有一個 `useLLM` 選項。
    - **流程**: 當 `useLLM` 為 `true` 時，API 服務會調用 `mcp-scripts/llm_query_executor.py` Python 腳本。
    - **Python 腳本 (`llm_query_executor.py`)**:
        - 設置 `PYTHONPATH` 以包含 `MCP_Toolbox` 目錄。
        - 從 MCP Toolbox 導入 `AgentHost` (位於 `services/tool_search_api/agent_host.py`)。
        - 使用 `AgentHost` 來執行基於 LLM 的查詢。`AgentHost` 利用 Google Gemini 和 `langgraph-bigtool` 來進行語義搜索和工具調用。
        - 將 LLM 的結果返回給 Node.js API 服務。

    ```mermaid
    sequenceDiagram
        participant Client
        participant BMAD_API
        participant Python_Script
        participant MCP_Toolbox
        participant LLM

        Client->>BMAD_API: POST /agents/dispatch {agentName: "...", task: "...", useLLM: true}
        BMAD_API->>BMAD_API: 驗證請求和環境變數 (GOOGLE_API_KEY)
        BMAD_API->>Python_Script: 執行 llm_query_executor.py
        Python_Script->>Python_Script: 設置 PYTHONPATH
        Python_Script->>MCP_Toolbox: 導入 AgentHost
        MCP_Toolbox->>MCP_Toolbox: 初始化 LLM (Google Gemini) 和嵌入模型
        MCP_Toolbox->>MCP_Toolbox: 從 project_tools_registry.json 載入並適配工具
        MCP_Toolbox->>MCP_Toolbox: 將工具索引到 InMemoryStore 以進行語義搜索
        MCP_Toolbox->>MCP_Toolbox: 創建並編譯 langgraph-bigtool Agent
        Python_Script->>MCP_Toolbox: 調用 AgentHost.search(query)
        MCP_Toolbox->>LLM: 向 Google Gemini 發送查詢和工具上下文
        LLM->>MCP_Toolbox: 返回包含工具調用或答案的響應
        MCP_Toolbox->>Python_Script: 返回最終答案
        Python_Script->>BMAD_API: 將 stdout (答案) 返回給 API
        BMAD_API->>Client: 將 LLM 結果返回給客戶端
    ```

2.  **工具註冊與發現**:
    - MCP Toolbox 維護一個中央工具註冊表 `data/project_tools_registry.json`。
    - `llm_query_executor.py` 使用的 `AgentHost` 會加載這個註冊表，並將其中的工具信息索引到記憶體存儲中。
    - 當 LLM 需要執行任務時，它可以根據語義搜索找到最合適的工具。

3.  **記憶管理**:
    - MCP Toolbox 提供了記憶管理系統 (`systems/mcp_memory_system.py`)。
    - 雖然當前 BMAD API 服務沒有直接使用此系統，但未來可以整合它來存儲 Agent 的執行歷史、用戶偏好等，以實現更智能的行為。

### 工具註冊表示例

`MCP_Toolbox/data/project_tools_registry.json` 包含了所有可用工具的列表。例如，Excel 報告轉換器專案的工具：

```json
{
  "id": "tool_0",
  "name": "基於MCP工具箱的範本分析改進",
  "description": "使用現有MCP工具實施動態欄位映射和統一儲存格提取邏輯",
  "path": "excel_report_converter/src/analysis/enhanced_template_analyzer.py",
  "runtime": "python",
  "category": "excel_processing",
  "project": "excel_report_converter"
}
```

當 `AgentHost` 初始化時，它會使用 `tool_adapter.py` 將這些 JSON 定義轉換為 `langchain_core.tools.StructuredTool` 物件，供 LLM 在其推理過程中使用。

## 與 Qwen CLI 或 Gemini CLI 的交互合作

Qwen CLI 和 Gemini CLI 是終端驅動的 AI Agent，它們可以與 BMAD 系統進行交互，將其作為一個強大的後端工具或工作流程引擎。

### 交互模式

1.  **作為 MCP 服務**:
    - **最緊密的整合方式**。
    - Qwen CLI 或 Gemini CLI 可以配置為連接到 MCP Toolbox 提供的服務，例如 `tool_search_api`。
    - **流程**:
        - 用戶在 Qwen CLI/Gemini CLI 中輸入指令，例如 "使用 BMAD 生成一份關於用戶認證模組的 PRD"。
        - Qwen CLI/Gemini CLI 通過 MCP 協議與 `tool_search_api` 通信，尋找相關工具。
        - `tool_search_api` (通過 `AgentHost`) 識別出需要調用 BMAD 系統。
        - Qwen CLI/Gemini CLI 直接向 BMAD API Service (`http://localhost:3000`) 發送 HTTP 請求，例如 `POST /agents/dispatch`，指定 `agentName` 為 `BMAD_PM`，並傳遞任務描述。
        - BMAD API Service 處理請求，調度相應的 Agent，可能還會調用 MCP Toolbox 的 LLM 功能。
        - BMAD API Service 將結果返回給 Qwen CLI/Gemini CLI。
        - Qwen CLI/Gemini CLI 將結果呈現給用戶。

2.  **作為外部調用者**:
    - **較為鬆散但直接的整合方式**。
    - Qwen CLI 或 Gemini CLI 可以直接執行命令來與 BMAD API Service 交互。
    - **流程**:
        - 用戶在 Qwen CLI/Gemini CLI 中輸入指令，或 Qwen CLI/Gemini CLI 在其內部邏輯中決定需要調用 BMAD。
        - Qwen CLI/Gemini CLI 執行一個 shell 命令或腳本，例如 `curl -X POST http://localhost:3000/agents/dispatch -d '{"agentName": "BMAD_PM", "task": "Generate PRD for user authentication"}'`。
        - BMAD API Service 接收請求，處理並執行 Agent 任務。
        - BMAD API Service 返回 JSON 格式的結果。
        - Qwen CLI/Gemini CLI 捕獲輸出並進行後續處理或向用戶展示。

### 優勢

- **職責分離**: Qwen CLI/Gemini CLI 專注於與用戶的自然語言交互和高級推理，BMAD 專注於基於 Agent 的任務執行和工作流程管理。
- **可擴展性**: 通過 MCP Toolbox，可以輕鬆地為 BMAD 添加新工具，而 Qwen CLI/Gemini CLI 可以自動發現和使用這些工具。
- **強大功能**: BMAD 提供了結構化的多 Agent 架構，可以處理複雜的任務分解和協作，這遠超出了單一 LLM 的能力。
- **記憶一致性**: MCP Toolbox 的記憶系統可以為整個生態系統（Qwen CLI, Gemini CLI, BMAD）提供共享的上下文和歷史。

### 集成概念圖

```mermaid
graph TD
    subgraph "終端用戶環境"
        A[Qwen CLI / Gemini CLI]
    end

    subgraph "本地開發/服務環境"
        B[BMAD API Service]
        C[MCP Toolbox]
        D[Google LLM (Gemini)]
        E[工具註冊表]
        F[記憶系統]
    end

    A -- "1. MCP 協議調用 / 2. HTTP 請求 (curl)" --> B
    B -- "3. 調度 Agent" --> B
    B -- "4. 調用 MCP LLM (Python腳本)" --> C
    C -- "5. 語義搜索工具" --> E
    C -- "6. 調用 LLM" --> D
    D -- "7. 返回結果" --> C
    C -- "8. 返回結果" --> B
    B -- "9. 返回結果" --> A
    C -- "存儲/檢索記憶" --> F
    A -- "(可選) 存儲/檢索記憶" --> F

    style A fill:#ffe4c4,stroke:#333
    style B fill:#87ceeb,stroke:#333
    style C fill:#98fb98,stroke:#333
    style D fill:#dda0dd,stroke:#333
    style E fill:#f0e68c,stroke:#333
    style F fill:#f0e68c,stroke:#333

    note right of A
        終端驅動的 AI Agent。
        用戶的主要交互界面。
        可以通過 MCP 或 HTTP 與 BMAD 交互。
    end note

    note right of B
        BMAD 多智體系統的 API 封裝。
        負責調度 BMAD Agents。
        可以調用 MCP Toolbox 的 LLM 功能。
    end note

    note right of C
        MCP 工具箱。
        提供工具註冊、記憶管理和 LLM 整合。
        核心是 AgentHost 和 langgraph-bigtool。
    end note

    note right of D
        Google LLM 服務 (如 Gemini)。
        提供強大的語言理解和生成能力。
    end note

    note right of E
        中央工具註冊表 (JSON)。
        定義了所有可用的工具及其元數據。
    end note

    note right of F
        MCP 記憶系統。
        存儲上下文、歷史和用戶偏好。
    end note
```

總之，BMAD 是一個靈活的多智體框架，通過與 MCP Toolbox 的深度整合，不僅能利用強大的 LLM 功能，還能管理和執行複雜的工作流程。Qwen CLI 和 Gemini CLI 可以將其作為一個強大的後端引擎，從而為用戶提供更智能、更自動化的解決方案。