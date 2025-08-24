# MCP 工具箱軟體架構 (修訂版)

## 1. 概述

MCP 工具箱是一個用 Python 實現的模組化工具平台，旨在提供一組可重用的工具和服務，以支援基於 MCP (Model Context Protocol) 的應用程式開發。它強調工具的標準化註冊、發現和調用，並提供記憶管理等基礎服務。

本文件旨在提供一個清晰、全面的系統架構描述，作為開發和維護的基礎。

## 2. 系統架構

MCP 工具箱採用分層和模組化的架構設計，主要分為以下幾個部分：

*   **命令行界面 (`mcp-cli.py`)**: 提供本地命令行訪問入口，方便開發、調試和直接操作工具箱及記憶系統。
```
MCP_Toolbox/
├── core/                 # 核心模組
│   ├── __init__.py       # MCPToolboxManager 核心管理器
│   └── network/          # 網路相關模組 (如 MCPProxy)
├── tools/                # 工具實現
│   ├── calendar_mcp/     # Calendar MCP 服務端實現
│   ├── runner/           # Python 腳本執行器
│   ├── database_manager.py  # 資料庫管理工具
│   ├── excel_processor.py   # Excel 處理工具
│   ├── mcp_memory_system.py # 記憶系統工具 (持久化)
│   ├── template_engine.py   # 模板引擎工具
│   ├── ollama_mcp.py        # Ollama LLM 集成工具
│   └── bmad_service_manager.py # BMAD API Service 管理工具
├── services/             # 系統服務 (如 Tool Search API)
│   └── tool_search_api/     # 工具搜尋與調用服務
├── systems/              # 高階系統整合模組 (未來擴展)
├── data/                 # 資料檔案
│   └── project_tools_registry.json # 工具註冊表
├── setup.py              # 工具註冊器
└── examples/             # 使用示例
```

### 2.1 核心模組 (`core/`)

核心模組是整個工具箱的基礎，負責工具的註冊、管理和調用。

*   **`core/__init__.py` (`MCPToolboxManager`)**:
    *   `__init__`: 初始化工具箱，建立空的工具字典 `self.tools`。
    *   `register_tool(tool_id, tool_instance)`: 將工具實例註冊到工具箱中，以 `tool_id` 作為鍵。未來應驗證工具是否符合標準接口。
    *   `get_tool(tool_id)`: 根據 `tool_id` 獲取已註冊的工具實例。
    *   `list_tools()`: 列出所有已註冊的工具 ID。
*   **`core/network/`**:
    *   包含網路相關的基礎設施，如 `MCPProxy`，用於處理所有對外的 HTTP/HTTPS 請求，提供統一的安全和錯誤處理。

### 2.2 工具實現 (`tools/`)

工具實現包含了各種具體功能的工具模組。

*   **`tools/calendar_mcp/`**: 一個基於 JSON-RPC 的 Calendar MCP 服務端實現。
    *   `calendar_mcp_server.py`: 實現了一個簡單的 Calendar 服務，可以計算指定月份的天數。
*   **`tools/runner/`**: 一個輕量級的 Python 腳本執行器。
    *   `tmp_rovodev_py_runner.py`: 監控 `tmp_rovodev_commands.json` 檔案，執行其中列出的命令，並將結果寫入 `tmp_rovodev_results.json`。這是一個臨時的輔助工具。
*   **`tools/database_manager.py`**: 提供基本的 SQLite 資料庫連接和操作功能。
*   **`tools/excel_processor.py`**: 提供基本的 Excel 檔案解析和報告生成功能。
*   **`tools/mcp_memory_system.py`**: 提供強大的記憶儲存和檢索功能，支援持久化、元數據、重要性標記和語義搜尋。
*   **`tools/template_engine.py`**: 提供基本的文檔模板載入、應用和保存功能。
*   **`tools/ollama_mcp.py`**: 提供與 Ollama LLM 服務的集成接口，包括文本生成、對話和嵌入向量功能。
*   **`tools/bmad_service_manager.py`**: 提供對 BMAD API Service 的生命週期管理，包括啟動、停止和狀態檢查。

### 2.3 系統服務 (`services/`)

系統服務提供了更高階的功能，通常以獨立的服務形式運行。

*   **`services/tool_search_api/`**: 提供一個 HTTP API，用於工具的搜尋、發現和調用。核心是 `AgentHost` 類，它整合了 LLM 語義理解和工具調用能力。

### 2.4 資料檔案 (`data/`)

*   **`data/project_tools_registry.json`**: 這是工具註冊的核心檔案。所有可用的工具（無論是本地 Python 腳本、外部服務還是其他 MCP 服務）都必須在此註冊。它包含了工具的 ID、名稱、描述、路徑、運行環境等元數據。

### 2.5 工具註冊與初始化 (`setup.py`)

*   **`setup.py`**: 負責將 `tools/` 目錄下的所有工具註冊到 `core/` 的 `MCPToolboxManager` 中。
    *   `register_all_tools()`: 依次導入並註冊 `excel_processor`, `database_manager`, `mcp_memory_system`, `template_engine`, `ollama_mcp`, `bmad_service_manager`。

### 2.6 使用示例 (`examples/`)

*   **`examples/demo.py`**: 展示如何使用 `setup.py` 初始化工具箱，並調用各個已註冊的工具。

## 3. 資料流與交互

1.  **初始化**: 應用程式通過導入 `setup.py` 並調用 `register_all_tools()` 來初始化工具箱。這會建立一個全局的 `toolbox_manager` 實例，並將所有工具註冊到其中。
2.  **工具發現**: 應用程式可以通過 `toolbox_manager.list_tools()` 獲取所有可用工具的列表。外部系統可以通過 `services/tool_search_api` 來查詢和發現工具。
3.  **工具調用**: 應用程式通過 `toolbox_manager.get_tool(tool_id)` 獲取特定工具的實例，然後調用該實例的方法來執行具體功能。
4.  **MCP 服務**: `calendar_mcp_server.py` 是一個獨立的 MCP 服務端實現，它通過標準輸入/輸出來與 MCP 客戶端進行 JSON-RPC 通信。
5.  **腳本執行**: `tmp_rovodev_py_runner.py` 是一個獨立的腳本執行器，它通過監控 JSON 檔案來接收和執行命令。

## 4. 記憶管理模式 (重點詳述)

記憶管理是 MCP 工具箱的核心功能之一，旨在實現跨會話、跨 AI 實例的上下文持久化。

### 4.1 當前實現 (`tools/mcp_memory_system.py`)

*   **持久化儲存**: 使用 SQLite 資料庫 (`mcp_memory.db`) 來儲存記憶，確保程式重啟後資料不丟失。
*   **結構化資料**: 記憶以 `(category, key, value, metadata)` 的形式儲存。`value` 和 `metadata` 以 JSON 格式儲存，支援複雜數據結構。
*   **元數據**: `metadata` 欄位可以儲存任意資訊，例如 `importance` (重要性 1-10)、`created_at`、`updated_at` 等。
*   **API 功能**:
    *   `store_memory`: 儲存或更新記憶。
    *   `retrieve_memory`: 根據 `category` 和 `key` 檢索記憶。
    *   `search_memories`: 根據 `query` (匹配鍵或分類) 和 `min_importance` 搜尋記憶。
    *   `list_memories`: 列出指定分類或所有分類的記憶條目。
    *   `delete_memory`: 刪除指定的記憶。
*   **生命週期**: 記憶持久化儲存在資料庫中，獨立於應用程式生命週期。

### 4.2 未來發展方向

*   **語義搜尋**: 整合向量資料庫和 LLM 嵌入技術，實現基於語意的記憶搜尋。
*   **記憶壓縮**: 實現自動化的記憶摘要和壓縮功能，管理記憶的增長。
*   **權限控制**: 為不同的記憶分類或條目設置訪問權限。

## 5. 整合與擴展

MCP 工具箱設計為高度可擴展的。要新增一個工具，只需要：

1.  在 `tools/` 目錄下創建新的工具模組（例如 `new_tool.py`）。
2.  在模組中實現工具類別，建議遵循未來定義的標準工具接口。
3.  在 `setup.py` 的 `register_all_tools()` 函數中導入該模組，並將其實例註冊到 `toolbox_manager`。
4.  (推薦) 在 `data/project_tools_registry.json` 中註冊該工具的元數據，使其能被 `tool_search_api` 發現。

這種方式使得工具的新增和管理變得非常簡單和模組化。記憶系統 (`mcp_memory_system.py`) 作為一個核心工具，為整個生態系統提供了上下文和狀態管理的基礎。