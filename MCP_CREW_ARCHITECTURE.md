# MCP-CrewAI 整合專案架構文件

**版本:** 1.0
**日期:** 2025-08-15

## 1. 高階目標

本專案旨在整合 `crewAI` 多智體框架與 `MCP_Toolbox`，建立一個可以利用本地大型語言模型 (透過 Ollama 服務) 並擁有長期記憶能力的 AI 代理 (Agent) 系統。系統的核心理念是將 MCP 工具箱中的各項功能（如記憶系統、Excel處理等）作為可插拔的工具提供給 `crewAI` 代理使用，實現一個模組化、可擴展的 AI 協作平台。

---

## 2. C4 模型

C4 模型用於從不同層次視覺化軟體架構。

### C1: 系統上下文圖 (System Context)

此圖展示了我們的系統（MCP CrewAI System）與其外部使用者和依賴系統之間的關係。

```mermaid
graph TD
    subgraph "外部使用者"
        Developer["開發者 (Developer)"]
    end

    subgraph "外部依賴系統"
        OllamaServer["Ollama 本地模型服務"]
    end

    subgraph "MCP CrewAI 系統"
        MCPSystem("MCP CrewAI System")
    end

    Developer -- "執行與管理" --> MCPSystem
    MCPSystem -- "使用 LLM 進行推理" --> OllamaServer
```

### C2: 容器圖 (Container)

此圖分解了「MCP CrewAI 系統」內部的幾個主要可部署/可運行的單元（容器）。

```mermaid
graph TD
    subgraph "MCP CrewAI 系統"
        Runner["**主執行腳本**<br>(run_mcp_crew.py)<br>Python Process"] 
        
        subgraph "MCP 工具箱 (Python Library)"
            direction LR
            ToolboxManager["MCPToolboxManager"]
            MCPLLM["MCP_LLM Adapter"]
            MemoryTool["MCPMemoryTool"]
            MemorySystem["MCPMemorySystem"]
        end

        OllamaMCPServer["**Ollama MCP 伺服器**<br>(ollama_mcp Node.js)<br>Subprocess"]

        DataStore(["**記憶體資料庫**<br>(local_memory.json)<br>File System"])
    end

    Developer -- "執行" --> Runner
    Runner -- "使用" --> ToolboxManager
    Runner -- "使用" --> MCPLLM
    Runner -- "啟動並通訊" --> OllamaMCPServer
    ToolboxManager -- "載入" --> MemoryTool
    MCPLLM -- "請求" --> OllamaMCPServer
    MemoryTool -- "使用" --> MemorySystem
    MemorySystem -- "讀寫" --> DataStore
```

### C3: 元件圖 (Component)

此圖進一步分解了「主執行腳本」與「MCP工具箱」內部核心元件的互動關係。

```mermaid
graph TD
    subgraph "主執行腳本 (run_mcp_crew.py)"
        Main["main() 函式"]
    end

    subgraph "MCP 工具箱 (Library)"
        ToolboxMgr(["MCPToolboxManager"])
        CrewSystem(["MCPCrewAISystem"])
        LLMAdapter(["MCP_LLM"])
        MemTool(["MCPMemoryTool"])
        MemSystem(["MCPMemorySystem"])
    end

    subgraph "CrewAI 框架"
        CrewObj["Crew Object"]
        AgentObj["Agent Object"]
    end

    Main -- "1. 初始化" --> ToolboxMgr
    Main -- "2. 載入" --> CrewSystem
    Main -- "3. 建立" --> LLMAdapter
    Main -- "4. 呼叫" --> CrewSystem
    
    CrewSystem -- "5. 建立" --> CrewObj
    CrewSystem -- "注入" --> LLMAdapter
    CrewObj -- "包含" --> AgentObj
    AgentObj -- "使用" --> MemTool
    MemTool -- "呼叫" --> MemSystem
```

---

## 3. UML 類圖

此圖展示了幾個核心類別的結構和關係。

```mermaid
classDiagram
    class MCPToolboxManager {
        +load_tool_instance(tool_name): object
    }
    class MCPCrewAISystem {
        +setup_crew(crew_id, agents_config, tasks_config, llm)
        +kickoff_crew(crew_id)
    }
    class MCP_LLM {
        +mcp_server_url: str
        +model_name: str
        +_call(prompt): str
    }
    class MCPMemoryTool {
        -memory_system: MCPMemorySystem
        +_run(action, **kwargs): str
    }
    MCPToolboxManager --> MCPCrewAISystem : 載入
    MCPCrewAISystem --> MCP_LLM : 使用
```

---

## 4. 執行流程圖 (Activity Diagram)

此圖描述了執行 `run_mcp_crew.py` 時的詳細步驟。

```mermaid
flowchart TD
    A[開始] --> B{檢查並清理端口};
    B --> C[初始化 MCPToolboxManager];
    C --> D[載入 Ollama MCP 工具實例];
    D --> E[啟動 Ollama MCP 伺服器子進程];
    E --> F[等待伺服器啟動];
    F --> G[載入 MCPCrewAISystem 工具實例];
    G --> H[初始化 MCP_LLM 適配器];
    H --> I[定義 Agents 和 Tasks 的配置];
    I --> J[呼叫 MCPCrewAISystem.setup_crew 來設定 Crew];
    J --> K[呼叫 MCPCrewAISystem.kickoff_crew 來啟動 Crew];
    K --> L[Crew 執行任務];
    L --> M[輸出最終結果];
    M --> N[終止 Ollama MCP 伺服器子進程];
    N --> Z[結束];
```

---

## 5. 當前架構的設計要點與待辦事項

1.  **模型可配置性 (待辦):**
    *   **現狀:** 目前 `MCP_LLM` 的 `model_name` 屬性是寫死的預設值。`run_mcp_crew.py` 在初始化 `MCP_LLM` 時沒有提供一種簡單的方式來切換模型。
    *   **問題:** 缺乏彈性，無法輕易更換或測試不同的本地模型。
    *   **建議修改:** 修改 `MCP_LLM` 的 `__init__` 方法以接受 `model_name` 參數，並修改 `run_mcp_crew.py` 以便在啟動時可以傳入此參數。

2.  **客戶端與伺服器不匹配 (待辦):**
    *   **現狀:** `MCP_LLM` 的 `_call` 方法目前發送的請求格式 (`prompt` 字串, `/v1/completions` 端點) 與 `ollama_mcp` Node.js 伺服器期望的格式 (`messages` 列表, `/chat` 端點) 不符。
    *   **問題:** 兩者無法成功通訊，這是目前執行會失敗的根本原因。
    *   **建議修改:** 修改 `MCP_LLM` 的 `_call` 方法，使其發送正確的請求格式到正確的 `/chat` 端點。

3.  **工具註冊方式:**
    *   **現狀:** `MCPToolboxManager` 透過在 Python 程式碼中硬編碼的方式註冊工具。
    *   **觀察:** 這種方式簡單直接，但在新增或移除工具時需要修改核心程式碼。未來可以考慮是否要將其改為讀取外部設定檔（如 JSON 或 YAML）的方式，以增加靈活性。
