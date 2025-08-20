# MCP 工具箱軟體架構

## 1. 概述

MCP 工具箱是一個用 Python 實現的模組化工具平台，旨在提供一組可重用的工具和服務，以支援基於 MCP (Model Context Protocol) 的應用程式開發。它強調工具的標準化註冊、發現和調用，並提供記憶管理等基礎服務。

## 2. 系統架構

MCP 工具箱採用分層架構設計，主要分為以下幾個部分：

```
MCP_Toolbox/
├── core/                 # 核心模組
├── tools/                # 工具實現
│   ├── calendar_mcp/     # Calendar MCP 服務端實現
│   ├── runner/           # Python 腳本執行器
│   ├── database_manager.py  # 資料庫管理工具
│   ├── excel_processor.py   # Excel 處理工具
│   ├── memory_system.py     # 記憶系統工具
│   └── template_engine.py   # 模板引擎工具
├── setup.py              # 工具註冊器
└── examples/             # 使用示例
```

### 2.1 核心模組 (`core/`)

核心模組是整個工具箱的基礎，負責工具的註冊、管理和調用。

*   **`__init__.py`**: 定義了 `MCPToolboxManager` 類，這是工具箱的核心管理器。
    *   `__init__`: 初始化工具箱，建立空的工具字典 `self.tools`。
    *   `register_tool(tool_id, tool_instance)`: 將工具實例註冊到工具箱中，以 `tool_id` 作為鍵。
    *   `get_tool(tool_id)`: 根據 `tool_id` 獲取已註冊的工具實例。
    *   `list_tools()`: 列出所有已註冊的工具 ID。

### 2.2 工具實現 (`tools/`)

工具實現包含了各種具體功能的工具模組。

*   **`calendar_mcp/`**: 一個基於 JSON-RPC 的 Calendar MCP 服務端實現。
    *   `calendar_mcp_server.py`: 實現了一個簡單的 Calendar 服務，可以計算指定月份的天數。
*   **`runner/`**: 一個輕量級的 Python 腳本執行器。
    *   `tmp_rovodev_py_runner.py`: 監控 `tmp_rovodev_commands.json` 檔案，執行其中列出的命令，並將結果寫入 `tmp_rovodev_results.json`。這是一個臨時的輔助工具。
*   **`database_manager.py`**: 提供基本的 SQLite 資料庫連接和操作功能。
*   **`excel_processor.py`**: 提供基本的 Excel 檔案解析和報告生成功能。
*   **`memory_system.py`**: 提供簡單的記憶儲存和檢索功能。
*   **`template_engine.py`**: 提供基本的文檔模板載入、應用和保存功能。

### 2.3 工具註冊與初始化 (`setup.py`)

*   **`setup.py`**: 負責將 `tools/` 目錄下的所有工具註冊到 `core/` 的 `MCPToolboxManager` 中。
    *   `register_all_tools()`: 依次導入並註冊 `excel_processor`, `database_manager`, `memory_system`, `template_engine`。

### 2.4 使用示例 (`examples/`)

*   **`demo.py`**: 展示如何使用 `setup.py` 初始化工具箱，並調用各個已註冊的工具。

## 3. 資料流與交互

1.  **初始化**: 應用程式通過導入 `setup.py` 並調用 `register_all_tools()` 來初始化工具箱。這會建立一個全局的 `toolbox_manager` 實例，並將所有工具註冊到其中。
2.  **工具發現**: 應用程式可以通過 `toolbox_manager.list_tools()` 獲取所有可用工具的列表。
3.  **工具調用**: 應用程式通過 `toolbox_manager.get_tool(tool_id)` 獲取特定工具的實例，然後調用該實例的方法來執行具體功能。
4.  **MCP 服務**: `calendar_mcp_server.py` 是一個獨立的 MCP 服務端實現，它通過標準輸入/輸出來與 MCP 客戶端進行 JSON-RPC 通信。
5.  **腳本執行**: `tmp_rovodev_py_runner.py` 是一個獨立的腳本執行器，它通過監控 JSON 檔案來接收和執行命令。

## 4. 記憶管理模式

目前的記憶管理模式非常簡單，由 `tools/memory_system.py` 提供。

*   **記憶儲存**: 使用一個 Python 字典 `self.memory_store` 來儲存鍵值對。
*   **記憶檢索**: 根據鍵從字典中檢索值。
*   **生命週期**: 記憶僅在當前 Python 程序的運行期間存在，程序結束後會丟失。

這是一個非常基礎的實現。未來可以擴展為支援持久化儲存（如資料庫）、帶有時間戳和重要性標記的記憶、以及更複雜的記憶檢索邏輯。

## 5. 整合與擴展

MCP 工具箱設計為可擴展的。要新增一個工具，只需要：

1.  在 `tools/` 目錄下創建新的工具模組（例如 `new_tool.py`）。
2.  在模組中實現工具類別，並創建一個實例。
3.  在 `setup.py` 的 `register_all_tools()` 函數中導入該模組，並將其實例註冊到 `toolbox_manager`。

這種方式使得工具的新增和管理變得非常簡單和模組化。