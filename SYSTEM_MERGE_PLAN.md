# 系統合併計畫 V4：MCP 原生整合

**文件版本:** 4.0
**計畫制定者:** Roo
**日期:** 2025-08-12

## 1. 總體目標

本計畫旨在將 `OxyGent MAS` 的「智能執行器」能力，與我們現有的 `EnhancedDatabaseSystem` 的「狀態管理」能力，進行**深度整合**，並**嚴格地、完全地，通過 MCP 工具，作為唯一的整合標準**，從而創建一個統一的、單一入口的、功能完備的、生產級的「自主代理系統」。

## 2. 核心設計：一切皆為 MCP 工具

我們將嚴格遵循您「統一入口」和「MCP 標準化」的設計哲學。`EnhancedDatabaseSystem` 將作為整個系統的「根容器」，而 `OxyGent MAS` 將作為一個內嵌的「智能執行器」。這兩者之間，以及 `OxyGent MAS` 與所有外部資源（如 Git、檔案系統、資料庫）之間的**所有交互，都必須通過標準的 MCP 工具來進行**。

## 3. 架構變更

### 3.1. `EnhancedDatabaseSystem` 的擴展

1.  **導入 `MAS`**: 在 `simple_database_system_enhanced.py` 的頂部，添加 `from oxygent import MAS, OxyFactory`。
2.  **添加 `mas_manager`**: 在 `EnhancedDatabaseSystem` 的 `__init__` 方法中，添加 `self.mas_manager = None`。
3.  **在 `connect` 方法中初始化 `MAS`**: 在 `connect` 方法的末尾，添加對 `asyncio.run(self._initialize_mas())` 的調用。
4.  **實現 `_initialize_mas`**: 這個新的私有方法將負責：
    a.  定義一個 `oxy_space`，其中包含：
        i.  一個 `HttpLLM` 的實例，作為 AI 的「大腦」。
        ii. **三個** `StdioMCPClient` 的實例，分別指向 `git_mcp_server.py`, `text_editor_mcp_server.py`, 和 `dispatch_mcp_server.py`。
        iii.一個 `ReActAgent` 的實例，並將上述三個 MCP 伺服器提供的所有工具，都授權給它。
    b.  實例化一個 `MAS` 物件，並將其賦值給 `self.mas_manager`。
    c.  調用 `await self.mas_manager.init()`。

### 3.2. 互動式選單的擴展

為 `simple_database_system_enhanced.py` 的互動式選單，添加一個新的選項：
*   **「22. 執行 OxyGent 任務」**:
    *   提示使用者輸入一個「高階指令」。
    *   異步地調用 `self.mas_manager.chat_with_agent()`。

## 4. 實施步驟

1.  **創建 MCP 工具伺服器**:
    a.  創建 `git_mcp_server.py`。
    b.  創建 `text_editor_mcp_server.py`。
    c.  創建 `dispatch_mcp_server.py`，它將提供一個 `dispatch_to_whiteboard` 工具，用來向 `agent_tasks.db` 寫入新的任務。
2.  **修改 `EnhancedDatabaseSystem`**: 應用 3.1 和 3.2 中描述的架構變更。
3.  **執行與驗證**:
    a.  啟動 `simple_database_system_enhanced.py`。
    b.  選擇新增的「執行 OxyGent 任務」選項。
    c.  輸入指令：「為『初級開發者』的入職流程，創建一個詳細的 Markdown 計畫文件，並將『熟悉專案文件』這個步驟，作為一個新的任務，派發到白板上。」
    d.  **驗證寫作能力**: 檢查 `ONBOARDING_PLAN.md` 是否被成功創建，且內容是否合理。
    e.  **驗證派發能力**: 檢查 `agent_tasks.db` 的 `tasks_enhanced` 表中，是否出現了新的、對應的子任務。

## 5. 預期成果

*   一個**完全基於 MCP 協議**進行內部通信的、統一的、模組化的系統。
*   一個能夠通過簡單的自然語言指令，來驅動 AI 完成**包含「思考」、「寫作」和「派發」在內的、複雜的、端到端的工作流程**的、功能完備的系統。
*   一個清晰的、可擴展的、將「狀態管理」和「智能執行」這兩個核心關注點，通過 MCP 這個「通用汽車底盤」，優雅地結合在一起的系統架構。