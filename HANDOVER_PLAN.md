# 移交計畫 (Handover Plan)

## 1. 專案背景與最終目標

本專案的最終目標是，將一個多智體協作框架（目前確定為 `CrewAI`）與一個現有的人類監督資料庫系統 (`simple_database_system_enhanced.py`) 進行整合，並確保整個系統**完全符合 `MCP` (Model-Context-Protocol) 的設計理念**。

這意味著，所有的操作，都必須通過 `MCP_Toolbox` 中定義和管理的工具來執行。任何直接導入或使用外部函式庫（如 `crewai`、`sqlite3` 等）的行為，都應被視為不合規的。

## 2. 核心架構理念

*   **`MCP_Toolbox` 是宇宙的中心**：`MCP_Toolbox/core/mcp_toolbox_manager.py` 是所有操作的唯一入口。
*   **工具的獨立性與解耦**：每個 `MCP` 工具（無論是 `Python` 類別還是外部 `Node.js` 伺服器）都應該是獨立的、可重用的。工具之間不應該有直接的依賴關係，所有的協調都應該由上層的應用程式（即 `simple_database_system_enhanced.py`）來完成。
*   **統一的入口**：`simple_database_system_enhanced.py` 是整個系統的唯一入口，它負責協調所有的 `MCP` 工具，來完成一個完整的工作流程。

## 3. 當前狀態與已知問題

*   **`simple_database_system_enhanced.py` 的問題**：這個檔案目前處於一個混亂的狀態，包含了許多之前失敗嘗試的殘餘程式碼，以及一些潛在的邏輯錯誤。它需要被徹底地、完整地重寫。
*   **`MCP_Toolbox` 的問題**：`MCP_Toolbox/core/mcp_toolbox_manager.py` 中，`load_tool_instance` 方法對於 `database_manager` 的處理是錯誤的。

## 4. 詳細的、可執行的 `TODO` 列表

我將使用 `update_todo_list` 工具來創建一個全新的、詳細的 `TODO` 列表。

## 5. 關鍵檔案指引

*   **需要被重寫的檔案**：
    *   `workspace/docs/simple_database_system_enhanced.py`
    *   `MCP_Toolbox/core/mcp_toolbox_manager.py`
*   **需要被創建的檔案**：
    *   `MCP_Toolbox/core/database_manager.py`
*   **需要被刪除的檔案**：
    *   `run_mcp_crew.py`
    *   `clone_with_toolbox.py`
    *   `mcp_diff_editor` (目錄)