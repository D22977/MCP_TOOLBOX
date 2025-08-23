# 專案啟動協議 (Project Startup Protocol)

此文件定義了任何 AI 或 Agent 在啟動並參與 MCP 工具箱生態系統時必須執行的標準流程。這是確保一致性、可追溯性和高效協作的關鍵。

## 1. 環境初始化 (Environment Initialization)

1.  **確認 Python 環境**：確保運行環境為 Python 3.8 或更高版本。
2.  **激活虛擬環境 (可選但推薦)**：
    ```bash
    source venv/bin/activate  # Linux/macOS
    venv\Scripts\activate     # Windows
    ```
3.  **安裝依賴**：
    ```bash
    pip install -r requirements.txt
    ```

## 2. 讀取核心配置 (Load Core Configuration)

在執行任何業務邏輯之前，必須讀取並解析以下核心配置文件：

1.  **工具箱配置 (`config/toolbox_config.json`)**：
    *   獲取項目名稱、版本、啟動入口點等全局設置。
    *   初始化日誌系統。
    *   配置網路代理 (MCPProxy)。
2.  **記憶系統憲法 (`config/memory_constitution.json`)**：
    *   **關鍵步驟**：**仔細閱讀並理解所有規則 (rules)**。
    *   加載記憶系統的強制性原則，如任務前檢查記憶、結果存儲、項目隔離等。
    *   確認記憶審計追蹤 (memory_audit_trail) 和任務完成驗證 (task_completion_verification) 機制已啟用。

## 3. 初始化工具箱 (Initialize Toolbox)

執行 `setup.py` 腳本或調用其核心函數來初始化工具箱：

1.  創建或連接 `MCPToolboxManager` 實例。
2.  註冊所有核心工具 (`excel_processor`, `database_manager`, `mcp_memory_system`, `template_engine`, `ollama_mcp` 等)。
3.  初始化 `MCPMemorySystem` 並建立與 `mcp_memory.db` 的連接。

## 4. 讀取專案上下文 (Load Project Context)

在開始具體任務前，必須從 `MCPMemorySystem` 中檢索當前專案的上下文信息：

1.  **專案標識**：獲取當前操作的專案名稱或 ID。
2.  **專案配置**：從記憶中讀取專案特定的配置參數。
3.  **歷史狀態**：獲取專案的最新進度、已知問題、待辦事項等。
4.  **可用工具**：基於記憶中的上下文和憲法要求，確認當前可用的工具列表 (可結合 `project_tools_registry.json` 進行驗證)。

## 5. 啟動監控與日誌 (Start Monitoring & Logging)

確保日誌系統已啟動，並開始記錄所有操作。如果配置了集中式監控，確保監控代理已連接。

## 6. 進入主工作流程 (Enter Main Workflow)

完成以上步驟後，AI/Agent 才能根據具體任務指令，開始調用工具、執行邏輯並與記憶系統互動。

---

**重要提示**：所有基於 MCP 的 AI/Agent 都應將此協議作為其啟動腳本的核心部分，或在啟動時明確執行這些步驟。這確保了生態系統內所有參與者都遵循相同的基礎規則。