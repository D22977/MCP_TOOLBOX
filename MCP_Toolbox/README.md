# MCP 工具箱實現

這個項目展示了一個完整的 MCP (Model Context Protocol) 工具箱實現，包含多種工具和系統組件，並為多智體與多AI協作提供了標準化的框架。

## 結構

- `core/` - 核心模組
- `tools/` - 個別工具實現
- `systems/` - 系統級整合 (未來擴展)
- `examples/` - 使用示例
- `config/` - 配置文件
- `data/` - 資料檔案
- `docs/` - 文件與規範

## 核心功能

1.  **工具管理**: 統一的工具註冊、發現和調用機制，遵循 `MCPStandardTool` 標準接口。
2.  **Excel 處理**: 高級 Excel 文件處理功能。
3.  **資料庫管理**: SQLite 資料庫操作。
4.  **記憶系統**: 智能記憶管理，支持持久化儲存、語義檢索和元數據。其行為受 `config/memory_constitution.json` 憲法約束。
5.  **模板引擎**: 靈活的文檔生成系統。
6.  **LLM 集成**: Ollama LLM 服務集成。
7.  **網路代理**: `MCPProxy` 為所有對外 HTTP 請求提供統一代理。
8.  **工具註冊表**: `data/project_tools_registry.json` 集中管理所有可用工具的元數據。

## 安裝

```bash
pip install -r requirements.txt
```

## 使用

### 專案啟動流程

所有基於此工具箱的應用都應遵循標準的啟動流程，詳見 [`PROJECT_STARTUP_PROTOCOL.md`](PROJECT_STARTUP_PROTOCOL.md)。

1.  **環境初始化**: 確保 Python 環境和依賴庫已安裝。
2.  **讀取核心配置**: 載入 `config/toolbox_config.json` 和 `config/memory_constitution.json`。
3.  **初始化工具箱**: 執行 `setup.py` 以註冊所有核心工具並初始化記憶系統。
4.  **讀取專案上下文**: 從記憶系統獲取當前專案的狀態和配置。
5.  **進入主工作流程**: 開始執行具體任務。

詳細使用方法請參見 `examples/` 目錄中的示例。

## Ollama MCP 子模組

本工具箱包含一個 Ollama MCP 子模組，提供與 Ollama LLM 服務的集成：

- 文本生成
- 對話交互
- 嵌入向量生成
- 模型管理

### 設置說明

1. 安裝 Ollama: 訪問 https://ollama.com 下載並安裝
2. 拉取模型: `ollama pull llama3` (或其他所需模型)
3. 運行演示: `python examples/ollama_mcp_demo.py`

## 規範與協議

為了確保多智體與多AI之間的高效協作，本項目定義了一系列規範：

- **[`PROJECT_STARTUP_PROTOCOL.md`](PROJECT_STARTUP_PROTOCOL.md)**: 定義了 AI/Agent 啟動時必須執行的標準流程。
- **[`config/memory_constitution.json`](config/memory_constitution.json)**: 定義了記憶系統的核心規則與原則，所有操作都必須遵守。
- **[`core/mcp_standard_tool.py`](core/mcp_standard_tool.py)**: 定義了所有工具必須實現的標準接口 `MCPStandardTool`。
- **[`data/project_tools_registry.json`](data/project_tools_registry.json)**: 所有工具的中央註冊表，包含工具的元數據。

## 說明

存放各種MCP的TOOLBOX，提供連接層讓各種多智體或者AI系統快速連接使用工具並且存放在本地的資料庫。