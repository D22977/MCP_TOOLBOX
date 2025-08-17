# RFC: MCP Toolbox - 模型上下文協議工具箱

## 1. 概述

**標題**: MCP Toolbox - 模型上下文協議工具箱
**作者**: [您的姓名]
**狀態**: 草稿 (Draft)
**創建日期**: 2025-08-17
**相關組件**: BMAD API Service, Qwen CLI, Gemini CLI, OXYGENT

### 1.1 目的

本文檔定義了 MCP Toolbox 的核心架構、功能模組、API 接口以及其作為模型上下文協議 (MCP) 生態系統核心組件的角色。其目的是為開發者、AI 系統（如 Qwen CLI, Gemini CLI）以及整合系統（如 BMAD, OXYGENT）提供一個清晰、全面的參考。

### 1.2 背景與動機

MCP Toolbox 是一個為基於 MCP (Model Context Protocol) 的系統設計的通用工具集合。它旨在解決以下關鍵問題：

1.  **工具管理**: 提供一個中央註冊表和標準接口來發現、加載和使用各種工具。
2.  **記憶管理**: 實現跨會話、跨 AI 實例的上下文和知識持久化。
3.  **LLM 整合**: 為 AI 系統提供統一的接口來訪問和利用大型語言模型的能力，特別是工具調用和語義搜索。
4.  **生態系統治理**: 通過記憶憲法等機制，確保開發過程和工具使用的標準化和一致性。

此 RFC 的動機是：
1.  **文檔化核心架構**: 對 MCP Toolbox 的複雜架構進行全面記錄。
2.  **明確功能模組**: 詳細說明各個核心組件（如 `MCPToolboxManager`, `AgentHost`, `MCPMemorySystem`）的職責和接口。
3.  **指導整合**: 為其他系統（如 BMAD, Qwen CLI）提供清晰的整合指南。
4.  **促進協作**: 為貢獻者和使用者提供一個共同的理解基礎。

## 2. 核心架構與組件

### 2.1 系統架構概覽

```
MCP_Toolbox/
├── core/                           # 核心系統
│   ├── mcp_toolbox_manager.py      # 工具箱管理器 (統一入口)
│   ├── unified_memory_startup.py   # 統一記憶啟動系統
│   ├── auto_memory_loader.py       # 自動記憶載入器
│   └── enhanced_mcp_manager.py     # 增強 MCP 管理器
├── systems/                        # 系統服務
│   ├── mcp_memory_system.py        # MCP 記憶管理系統
│   └── mcp_file_lifecycle_manager.py # 檔案生命週期管理
├── tools/                          # 工具集合 (通用和專案特定)
│   ├── [通用工具]                   # 如 organize_data_files.py
│   └── [Excel 專案支援工具]        # 如 excel_validation_manager.py
├── services/                       # 獨立的服務 (如 API 服務)
│   └── tool_search_api/            # 工具搜索 API 服務
│       ├── main.py                 # FastAPI 應用入口
│       ├── search_logic.py         # 關鍵字搜索邏輯
│       ├── agent_host.py           # LLM Agent 主機
│       └── tool_adapter.py         # 工具適配器
├── config/                         # 配置檔案
│   ├── toolbox_config.json         # 工具箱配置
│   └── memory_constitution.json    # 記憶憲法
├── data/                           # 資料存儲
│   ├── local_memory.json           # 本地記憶存儲
│   ├── project_tools_registry.json # 專案工具註冊表
│   └── ai_memory_briefing.md       # AI 記憶簡報
└── docs/                           # 文件 (包含此 RFC)
```

### 2.2 核心組件詳述

#### 2.2.1 `MCPToolboxManager` (工具箱管理器)

- **文件**: `core/mcp_toolbox_manager.py`
- **職責**:
  - **統一入口**: 作為整個 MCP Toolbox 的主要訪問點。
  - **工具註冊**: 管理 `tools/` 和 `systems/` 目錄下所有工具的註冊信息。
  - **工具加載**: 根據工具 ID 動態加載工具的實例（支持 Python 模組導入、Node.js 命令執行等）。
  - **強制規則執行**: 實施記憶憲法，例如強制使用 MCP 工具、工具記憶登記制等。
  - **AI 合規檢查**: 驗證 AI 的操作是否符合 MCP 規範。
- **關鍵接口**:
  - `load_tool_instance(tool_id: str) -> Any`: 加載並返回工具實例。
  - `list_available_tools(category: str = None, mandatory_only: bool = False) -> List[Dict]`: 列出可用工具。
  - `validate_ai_compliance(ai_operations: List[str]) -> Dict`: 檢查 AI 合規性。
  - `get_mandatory_tools() -> List[str]`: 獲取所有強制工具的 ID 列表。

#### 2.2.2 `AgentHost` (LLM Agent 主機)

- **文件**: `services/tool_search_api/agent_host.py`
- **職責**:
  - **LLM 初始化**: 初始化 Google Gemini LLM 和嵌入模型。
  - **工具適配**: 使用 `tool_adapter.py` 將 `project_tools_registry.json` 中的工具定義轉換為 `langchain_core.tools.StructuredTool`。
  - **工具索引**: 將適配後的工具索引到 `InMemoryStore` 以進行語義搜索。
  - **Agent 創建**: 使用 `langgraph-bigtool` 創建並編譯一個能夠進行推理和工具調用的 Agent。
  - **查詢執行**: 接收自然語言查詢，通過 Agent 執行，並返回最終答案。
- **關鍵接口**:
  - `__init__(registry_path: str)`: 初始化 AgentHost，加載工具並創建 Agent。
  - `search(query: str) -> str`: 執行查詢並返回結果。

#### 2.2.3 `Tool Search API Service` (工具搜索 API 服務)

- **文件**: `services/tool_search_api/main.py`
- **職責**:
  - **API 提供**: 提供 FastAPI 服務，暴露工具搜索接口。
  - **雙模式搜索**:
    - `/search`: 基於關鍵字的快速搜索。
    - `/intelligent-search`: 調用 `AgentHost` 進行 LLM 驅動的語義搜索。
  - **工具加載**: 在服務啟動時從 `project_tools_registry.json` 加載所有工具。
  - **AgentHost 初始化**: 在服務啟動時初始化 `AgentHost`。
- **關鍵接口 (API 端點)**:
  - `GET /search?q=<query>`: 關鍵字搜索工具。
  - `GET /intelligent-search?q=<query>`: 智能語義搜索工具。
  - `GET /tools/count`: 獲取工具總數。

#### 2.2.4 `MCPMemorySystem` (MCP 記憶管理系統)

- **文件**: `systems/mcp_memory_system.py`
- **職責**:
  - **記憶存儲**: 管理記憶的 CRUD 操作。
  - **記憶提供者**: 支持多種記憶後端（當前主要為 Mem0/OpenMemory，備用為本地 JSON）。
  - **記憶搜尋**: 提供基於語義或文本的記憶搜尋功能。
  - **記憶分類**: 管理不同類型的記憶（用戶偏好、AI 承諾、任務記憶等）。
- **關鍵接口**:
  - `add_memory(content: str, user_id: str, metadata: Dict)`: 添加記憶。
  - `search_memories(query: str, user_id: str, limit: int)`: 搜尋記憶。
  - `get_all_memories(user_id: str)`: 獲取所有記憶。
  - `update_memory(memory_id: str, content: str)`: 更新記憶。
  - `delete_memory(memory_id: str)`: 刪除記憶。

#### 2.2.5 `project_tools_registry.json` (專案工具註冊表)

- **文件**: `data/project_tools_registry.json`
- **職責**:
  - **中央註冊**: 作為所有可用工具的中央目錄。
  - **元數據存儲**: 存儲每個工具的詳細信息（ID, 名稱, 描述, 路徑, 類別, 專案, 執行命令等）。
  - **分類管理**: 按專案和類別對工具進行分組。
- **數據結構**:
  - 包含 `tools` 數組，每個元素是一個工具定義對象。
  - 包含 `projects` 對象，將專案名稱映射到其工具 ID 列表。
  - 包含 `categories` 數組，列出所有工具類別。

## 3. API 接口詳述

### 3.1 `MCPToolboxManager` API

此 API 主要供 Python 應用內部調用。

#### 3.1.1 加載工具實例

- **函數**: `load_tool_instance(tool_id: str) -> Any`
- **描述**: 根據工具 ID 加載並返回工具的實例。
- **參數**:
  - `tool_id` (str): 工具的唯一標識符。
- **返回值**: 工具的實例（可以是類別實例、函數或進程對象）。
- **異常**: 如果工具未找到或加載失敗，可能拋出異常。

#### 3.1.2 列出可用工具

- **函數**: `list_available_tools(category: str = None, mandatory_only: bool = False) -> List[Dict[str, Any]]`
- **描述**: 列出所有或符合條件的可用工具。
- **參數**:
  - `category` (str, optional): 篩選特定類別的工具。
  - `mandatory_only` (bool, optional): 是否只列出強制工具。
- **返回值**: 工具信息列表，每個元素包含 `id`, `name`, `description`, `category`, `mandatory`。

#### 3.1.3 AI 合規檢查

- **函數**: `validate_ai_compliance(ai_operations: List[str]) -> Dict[str, Any]`
- **描述**: 根據記憶憲法檢查 AI 操作的合規性。
- **參數**:
  - `ai_operations` (List[str]): AI 執行的操作列表。
- **返回值**: 包含合規性報告的字典，如 `total_operations`, `mcp_operations`, `compliance_score`, `violations` 等。

### 3.2 `Tool Search API Service` API

此 API 通過 HTTP 提供服務。

#### 3.2.1 關鍵字搜索工具

- **端點**: `GET /search`
- **描述**: 根據關鍵字搜索工具。
- **查詢參數**:
  - `q` (string, required): 搜索查詢。
- **請求**: `GET /search?q=excel`
- **成功響應 (200 OK)**: 返回匹配的工具列表。
  ```json
  [
    {
      "id": "tool_0",
      "name": "基於MCP工具箱的範本分析改進",
      "description": "使用現有MCP工具實施動態欄位映射和統一儲存格提取邏輯",
      "category": "excel_processing",
      "project": "excel_report_converter",
      "score": 1.5
    }
  ]
  ```

#### 3.2.2 智能語義搜索工具

- **端點**: `GET /intelligent-search`
- **描述**: 使用 LLM 進行語義搜索，返回自然語言格式的結果。
- **查詢參數**:
  - `q` (string, required): 搜索查詢。
- **請求**: `GET /intelligent-search?q=如何檢查數據庫？`
- **成功響應 (200 OK)**: 返回 LLM 生成的答案。
  ```json
  "您可以使用 '資料庫管理器' 工具來檢查數據庫。這個工具可以執行查詢和獲取數據庫狀態。"
  ```

#### 3.2.3 獲取工具數量

- **端點**: `GET /tools/count`
- **描述**: 獲取註冊表中工具的總數。
- **請求**: `GET /tools/count`
- **成功響應 (200 OK)**:
  ```json
  {
    "total_tools": 23
  }
  ```

## 4. 與其他系統的交互

### 4.1 與 BMAD API Service 的交互

- **LLM 增強**: BMAD API Service 通過調用 `mcp-scripts/llm_query_executor.py` 腳本，間接使用 `AgentHost` 來增強其 Agent 的能力。
- **工具發現**: BMAD Agents (未來) 可以通過調用 `Tool Search API` 來發現和調用 MCP Toolbox 中的工具。
- **記憶共享**: (未來) BMAD 的執行歷史或狀態可以存儲在 MCP Toolbox 的記憶系統中，實現上下文持久化。

### 4.2 與 Qwen CLI / Gemini CLI 的交互

- **MCP 服務調用**: Qwen CLI / Gemini CLI 可以配置為連接到 `Tool Search API` 服務，作為其 MCP 服務發現的一部分。
- **工具執行**: 當 Qwen CLI / Gemini CLI 需要執行特定任務時，可以通過 `Tool Search API` 找到 BMAD API Service 或其他工具，並直接向其發送 HTTP 請求。
- **上下文管理**: Qwen CLI / Gemini CLI 可以利用 MCP Toolbox 的記憶系統來存儲和恢復對話上下文或用戶偏好。

### 4.3 與 OXYGENT 的交互

- **橋接整合**: `OXYGENT_MCP_整合實施計劃.md` 設計了 `EnhancedOxygentMCPBridge`，它直接使用 `MCPToolboxManager` 來註冊 OXYGENT 相關工具和存儲記憶。
- **記憶自動載入**: OXYGENT 計劃實現 `OxygentMemoryLoader` 來自動載入 MCP Toolbox 的記憶，解決 "新AI不會自動知道要查詢記憶" 的問題。
- **協作接口**: `MultiAICollaborationInterface` 設計用於在 OXYGENT 和其他 AI (可能包括 Qwen CLI / Gemini CLI) 之間共享狀態，這些狀態也依賴於 MCP Toolbox 的記憶系統。

## 5. 安全性考量

- **API 金鑰**: 使用 LLM (如 Google Gemini) 需要 API 金鑰。這些金鑰應通過環境變數安全地管理，不應硬編碼。
- **工具執行**: 動態加載和執行工具（特別是外部命令）存在風險。應仔細審查註冊表中的工具路徑和命令。
- **記憶存儲**: 記憶中可能包含敏感信息。應實施適當的訪問控制和數據保護措施。
- **網絡暴露**: `Tool Search API` 作為網絡服務，應考慮認證、授權和速率限制。

## 6. 向後兼容性

- 對 MCP Toolbox 核心功能的更改應遵循語義化版本控制。
- `project_tools_registry.json` 的格式變更需要謹慎處理，以確保向後兼容。
- `MCPToolboxManager` 的公共 API 應保持穩定。

## 7. 測試策略

- 為 `core/` 和 `systems/` 中的 Python 模組編寫單元測試。
- 為 `services/tool_search_api/` 編寫 API 集成測試。
- 測試 `AgentHost` 與不同類型工具的交互。
- 測試記憶系統的 CRUD 和搜索功能。
- 考慮使用模擬 (mocking) 來隔離對外部 LLM 服務的依賴。

## 8. 結論

MCP Toolbox 是一個功能強大且架構複雜的系統，旨在成為基於 MCP 的 AI 生態系統的核心。通過提供統一的工具管理、記憶管理和 LLM 整合能力，它為 BMAD、Qwen CLI、Gemini CLI 和 OXYGENT 等系統提供了強大的支持和連接能力。本文檔作為其核心設計的 RFC，為理解、使用和進一步開發 MCP Toolbox 提供了全面的指南。