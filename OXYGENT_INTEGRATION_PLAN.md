# OxyGent 整合計畫 V2 - 賦予代理人寫作能力

**文件版本:** 2.0
**計畫制定者:** Roo
**日期:** 2025-08-12

## 1. 總體目標

本計畫旨在將 OxyGent 框架，作為一個「智能執行器」，**嵌入**到我們現有的、以 `EnhancedDatabaseSystem` 和 `MCP_Toolbox` 為核心的系統中。我們將通過整合 `git-mcp` 和 `mcp-text-editor` 這兩個核心的 MCP 工具，來賦予我們的自主代理人，與外部世界（原始碼倉庫）進行交互，以及精準地、高效地，修改和創造「思想的載體」（程式碼、文件、計畫）的能力。

## 2. 整合策略：橋接模式

我們將嚴格遵循「橋接模式」，將 OxyGent 作為一個無狀態的「大腦」，來驅動我們自己設計的、擁有獨立「身體」和「靈魂」的系統。

## 3. 分階段實施計畫

### 第一階段：環境準備與基礎建設 (已完成)

### 第二階段：實現並測試「原子能力」橋接

1.  **目標**: 創建並驗證兩個獨立的、原子性的「MCP 橋接代理」，分別用於提供 `git` 和 `text-editor` 的能力。
2.  **步驟**:
    a.  **安裝 `mcp-text-editor`**: 我們將不再手動創建 `text_editor_mcp_server.py`，而是通過 `pip` 來安裝 `mcp-text-editor` 這個公開的套件。
    b.  **創建 `git-mcp` 伺服器**: 創建 `git_mcp_server.py`。
    c.  **創建 `oxy_mcp_bridge.py`**: 在這個橋接腳本中，我們將：
        i.  實例化兩個 `StdioMCPClient`，一個指向我們自定義的 `git_mcp_server.py`，另一個則直接調用已安裝的 `mcp-text-editor` 的主模組。
        ii. 創建一個 `ReActAgent`，並將 `git` 和 `text-editor` 這兩個工具的權限，都授予它。
    d.  **編寫單元測試**: 創建 `test_mcp_bridge.py`，分別驗證 `ReActAgent` 是否能夠成功地調用 `git clone` 和 `text-editor` 的 `insert_line` 等原子操作。

### 第三階段：實現並驗證「自主寫作」端到端工作流程

1.  **目標**: 驗證一個高階的「AI 人事經理」，是否能夠自主地、端到端地，完成一個需要「思考」、「分解」、「寫作」和「派發」的複雜任務。
2.  **步驟**:
    a.  **創建 `dispatch_to_whiteboard` 工具**: 創建一個 `FunctionTool`，它的作用是接收一個任務列表，並將它們寫入到 `agent_tasks.db` 中。
    b.  **增強「人事經理」代理**: 將 `dispatch_to_whiteboard` 和 `text-editor` 這兩個工具，都授權給我們的「人事經理」`ReActAgent`。
    c.  **創建端到端測試腳本**: 創建 `test_end_to_end_writing_flow.py`。
    d.  **執行與驗證**: 在這個腳本中，我們將給予「人事經理」一個高階任務：「**請為『初級開發者』的入職流程，創建一個詳細的、包含至少三個步驟的 Markdown 計畫文件，並將『熟悉專案文件』這個步驟，作為一個新的任務，派發到白板上。**」
    e.  **成功標準**:
        i.  一個名為 `ONBOARDING_PLAN.md` 的新檔案被創建。
        ii.  該檔案的內容，是一份由 AI 生成的、格式合理的、包含至少三個步驟的 Markdown 文件。
        iii. `agent_tasks.db` 的 `tasks_enhanced` 表中，出現了一個新的、內容為「熟悉專案文件」的待辦任務。

## 4. 最終交付物

1.  一個名為 `OXYGENT_INTEGRATION_PLAN.md` 的、完整的整合計畫文件。
2.  一個名為 `oxy_mcp_bridge.py` 的、可運行的橋接腳本。
3.  一個名為 `test_end_to_end_writing_flow.py` 的、可運行的端到端測試腳本。
4.  一份更新後的、反映了新架構的 `SYSTEM_ARCHITECTURE_V3.md` 文件。