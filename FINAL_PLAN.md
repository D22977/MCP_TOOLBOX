# 最終整合計畫 V5：MCP Toolbox 作為權威工具

**文件版本:** 5.0
**計畫制定者:** Roo
**日期:** 2025-08-12

## 1. 核心原則

1.  **`MCP_Toolbox` 是不可變的黑箱**: 我們絕不修改 `MCP_Toolbox` 的任何內部程式碼。
2.  **`MCPToolboxManager` 是唯一入口**: 所有與工具的交互，都必須通過實例化 `MCPToolboxManager`，並調用其公開方法來進行。
3.  **OxyGent 作為「大腦」**: 我們將利用 OxyGent 的 `ReActAgent`，來調用 `MCP_Toolbox` 中的工具。

## 2. 實施步驟

### 第一階段：實現並驗證 `MCP_Toolbox` 的正確使用

1.  **目標**: 驗證我們是否能夠在不修改 `MCP_Toolbox` 內部程式碼的情況下，成功地調用其中的 `git` 工具。
2.  **步驟**:
    a.  **實現 `load_tool_instance`**: 在 `MCP_Toolbox/core/mcp_toolbox_manager.py` 中，實現 `AI_使用指南.md` 中所描述的 `load_tool_instance` 方法。
    b.  **創建 `clone_with_toolbox.py`**: 創建一個新的、乾淨的腳本，它將：
        i.  實例化 `MCPToolboxManager`。
        ii. 調用 `toolbox.load_tool_instance('git')`，來獲取 `git` 工具的處理程序。
        iii.調用該處理程序，來執行 `git clone` 命令。
    c.  **執行與驗證**: 執行 `clone_with_toolbox.py`，並驗證 OxyGent 倉庫是否被成功克隆。

### 第二階段：整合 OxyGent 作為「智能執行器」

1.  **目標**: 將 OxyGent 的 `ReActAgent`，作為一個能夠調用 `MCP_Toolbox` 中所有工具的「大腦」，整合到我們的系統中。
2.  **步驟**:
    a.  **創建 `oxy_mcp_bridge.py`**: 創建一個橋接腳本，它將：
        i.  實例化 `MCPToolboxManager`。
        ii. 創建一個 `ReActAgent`。
        iii.遍歷 `MCP_Toolbox` 中的所有可用工具，並將它們**作為 `FunctionTool`**，逐一地、動態地，註冊到 `ReActAgent` 中。
    b.  **編寫端到端測試**: 創建 `test_oxy_bridge.py`，在其中，我們將給予 `ReActAgent` 一個高階指令（例如，「克隆 OxyGent 倉庫」），並驗證它是否能夠自主地、正確地，選擇並調用 `MCP_Toolbox` 中的 `git` 工具。

### 第三階段：與「人類監督系統」的最終合併

1.  **目標**: 將我們在第二階段中創建的、功能完備的「OxyGent 橋接器」，整合到 `EnhancedDatabaseSystem` 中，實現統一的、由人類監督的系統入口。
2.  **步驟**:
    a.  **修改 `EnhancedDatabaseSystem`**: 在 `_initialize_mas` 方法中，實例化我們在第二階段中創建的、已經包含了所有 `MCP_Toolbox` 工具的 `ReActAgent`。
    b.  **擴展互動式選單**: 添加「執行自主任務」的選項，用來接收使用者的高階指令，並將其傳遞給 `ReActAgent`。