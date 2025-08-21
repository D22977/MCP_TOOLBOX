# 項目啟動與配置指南

## 1. 環境設置

### 1.1 Python 環境
- 確保安裝 Python 3.8 或更高版本。
- 建議使用虛擬環境進行隔離：
  ```bash
  python -m venv venv
  source venv/bin/activate  # Linux/macOS
  venv\Scripts\activate     # Windows
  ```

### 1.2 安裝依賴
- 安裝 MCP_Toolbox 所需的 Python 庫：
  ```bash
  pip install -r requirements.txt
  ```

## 2. 項目啟動流程

### 2.1 初始化工具箱
- 運行 `setup.py` 腳本以初始化工具箱並註冊所有核心工具：
  ```bash
  python setup.py
  ```
  這將創建一個全局的 `toolbox_manager` 實例，並加載所有可用的工具。

### 2.2 配置文件
- **記憶系統憲法 (`config/memory_constitution.json`)**：定義了記憶系統的核心規則和原則。
- **工具箱配置 (`config/toolbox_config.json`)**：包含工具箱的全局配置，如記憶系統路徑、日誌設置等。

## 3. 使用示例

### 3.1 基本使用
- 參考 `examples/demo.py` 和 `examples/demo_standard_interface.py` 瞭解如何使用已註冊的工具。

### 3.2 記憶系統操作
- 記憶系統 (`mcp_memory_system.py`) 提供了 `store_memory`, `retrieve_memory`, `search_memories`, `list_memories`, `delete_memory` 等 API。
- 所有記憶都存儲在 `mcp_memory.db` SQLite 數據庫中。

### 3.3 開發新工具
- 在 `tools/` 目錄下創建新的工具模組。
- 確保工具類實現 `MCPStandardTool` 抽象基類。
- 在 `setup.py` 的 `register_all_tools()` 函數中導入並註冊新工具。
- （推薦）在 `data/project_tools_registry.json` 中註冊工具的元數據。