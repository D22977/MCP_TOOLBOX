# BMAD API Service 與 MCP Toolbox 整合更新說明 (修訂版)

## 1. 概述

本文檔旨在更新 `PROJECT_SUMMARY.md` 中關於 BMAD API Service 與 MCP Toolbox 整合的描述，使其與當前的實際實現保持一致，並反映最新的架構和流程。

## 2. 更新點

### 2.1 MCP_Toolbox 架構文件

*   **狀態**: 已完成。
*   **說明**: 根據實際的目錄結構和代碼實現，創建了 `MCP_Toolbox/docs/MCP_Toolbox_軟體架構.md` 和相關的 RFC 文件 (`rfc_mcp_toolbox_manager.md`, `rfc_mcp_standard_tool_interface.md`, `rfc_mcp_memory_system.md`, `rfc_mcp_network_proxy.md`)，詳細描述了 MCP_Toolbox 的整體架構、核心組件 API 和交互規範。

### 2.2 LLM 整合方式

*   **狀態**: 調整說明。
*   **說明**: `PROJECT_SUMMARY.md` 中提到的 `services/tool_search_api/agent_host.py` 並不存在於當前的 `MCP_Toolbox` 中。**實際情況**: 在 BMAD API Service 與 MCP Toolbox 的整合中，LLM 能力是通過 `bmad-api-service/mcp-scripts/llm_query_executor.py` Python 腳本實現的。該腳本作為一個橋樑，負責：
    1.  設置必要的環境變數（如 `PYTHONPATH`, `GOOGLE_API_KEY`）。
    2.  導入 MCP Toolbox 的核心模組和工具（特別是未來可能的 `AgentHost` 或直接使用工具）。
    3.  執行特定的 LLM 驅動任務。
    目前的實現中，`llm_query_executor.py` 主要展示了環境設置和工具調用的機制，未來可以在此腳本中集成更複雜的 LLM 代理邏輯。

### 2.3 MCPMemorySystem 位置

*   **狀態**: 已修正。
*   **說明**: `PROJECT_SUMMARY.md` 中提到的 `systems/mcp_memory_system.py` 並不存在。**實際情況**: 記憶系統的實現位於 `MCP_Toolbox/tools/mcp_memory_system.py`。該實現已更新為符合 `MCPStandardTool` 標準接口。

### 2.4 Tool Discovery and API

*   **狀態**: 調整說明。
*   **說明**: `PROJECT_SUMMARY.md` 中提到的 `Tool Search API` 服務 (`main.py`) 並不存在於當前的 `MCP_Toolbox` 中。**實際情況**: 當前的 `MCP_Toolbox` 是一個工具庫。工具的發現和調用是通過 `MCPToolboxManager` (在 `MCP_Toolbox/core/__init__.py` 中定義) 來完成的。工具的元數據註冊在 `MCP_Toolbox/data/project_tools_registry.json` 中。如果需要一個 HTTP 接口來暴露這些工具，需要單獨開發一個 Web 服務。`llm_query_executor.py` 腳本展示了如何在 Python 環境中訪問和使用這些工具。

### 2.5 Project Tools Registry 位置

*   **狀態**: 已完成。
*   **說明**: 創建了 `MCP_Toolbox/data/project_tools_registry.json` 文件，用於註冊和管理所有可用的工具，包括本地 Python 腳本和外部服務（如 BMAD API Service）。

### 2.6 C4 和 UML 圖表更新

*   **狀態**: 已完成。
*   **說明**: 已根據實際的代碼實現更新了 BMAD API Service 的 C4 和 UML 圖表，特別是關於與 MCP Toolbox 交互的部分。詳細的圖表位於 `bmad-api-service/docs/c4/` 和 `bmad-api-service/docs/uml/` 目錄中。

    *   **C4 模型**:
        *   **系統上下文圖 (C1)**: 展示了 BMAD API Service 與客戶端、BMAD CLI 和 MCP Toolbox 的關係。
        *   **容器圖 (C2)**: 展示了 BMAD API Service 內部的 Web 應用、服務管理器、測試運行器、Python 腳本執行器和日誌系統等容器，以及它們與外部系統的交互。
        *   **組件圖 (C3)**: 詳細描述了 Web 應用、服務管理器和 `llm_query_executor.py` 腳本的內部組件結構。
    *   **UML 圖表**:
        *   **類別圖**: 展示了主要類別及其關係，包括 BMAD API Service、ServiceManager、TestRunner、Logger、Config 以及 MCP Toolbox 的 AgentHost 和 MCPProxy。
        *   **序列圖**: 描述了服務啟動、Agent 調度（含 LLM 整合）和程式碼庫扁平化等關鍵流程。
        *   **組件圖**: 展示了 BMAD API Service 與外部系統的組件級別交互。
        *   **部署圖**: 描述了開發環境中的部署結構。

## 3. 總結

通過本次更新，我們澄清了 `PROJECT_SUMMARY.md` 中與實際實現不符的部分，並為 MCP Toolbox 和 BMAD API Service 創建了詳細的架構和設計文件。未來的開發應基於這些更新後的文檔進行。