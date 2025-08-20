# BMAD API Service 與 MCP Toolbox 整合更新說明

## 1. 概述

本文檔旨在更新 `PROJECT_SUMMARY.md` 中關於 BMAD API Service 與 MCP Toolbox 整合的描述，使其與當前的實際實現保持一致。

## 2. 更新點

### 2.1 MCP_Toolbox 架構文件

*   **狀態**: 已完成。
*   **說明**: 根據實際的目錄結構和代碼實現，創建了 `MCP_Toolbox/docs/MCP_Toolbox_軟體架構.md` 和 `MCP_Toolbox/docs/rfc_mcp_toolbox.md` 文件，詳細描述了 MCP_Toolbox 的整體架構、核心組件 API 和交互規範。

### 2.2 AgentHost 位置

*   **狀態**: 調整說明。
*   **說明**: `PROJECT_SUMMARY.md` 中提到的 `services/tool_search_api/agent_host.py` 並不存在於當前的 `MCP_Toolbox` 中。**實際情況**: 在 BMAD API Service 與 MCP Toolbox 的整合中，LLM 能力是通過 `bmad-api-service/mcp-scripts/llm_query_executor.py` 腳本實現的。該腳本作為一個橋樑，負責設置環境並調用 MCP Toolbox 的工具。目前的實現中，`llm_query_executor.py` 主要展示了如何設置 `PYTHONPATH` 並執行簡單的腳本，但並未直接使用一個名為 `AgentHost` 的組件。未來如果要實現更複雜的 LLM 整合，可以在 `MCP_Toolbox` 中開發類似的組件。

### 2.3 MCPMemorySystem 位置

*   **狀態**: 調整說明。
*   **說明**: `PROJECT_SUMMARY.md` 中提到的 `systems/mcp_memory_system.py` 並不存在於當前的 `MCP_Toolbox` 中。**實際情況**: 記憶系統的實現位於 `MCP_Toolbox/tools/memory_system.py`。建議更新相關文檔以反映實際位置。

### 2.4 Tool Search API 服務

*   **狀態**: 調整說明。
*   **說明**: `PROJECT_SUMMARY.md` 中提到的 `Tool Search API` 服務 (`main.py`) 並不存在於當前的 `MCP_Toolbox` 中。**實際情況**: 當前的 `MCP_Toolbox` 更像是一個工具庫，而不是一個獨立運行的服務。工具的發現和調用是通過 `MCPToolboxManager` (在 `core/__init__.py` 中定義) 來完成的。如果需要一個 HTTP 接口來暴露這些工具，需要單獨開發一個 Web 服務。`llm_query_executor.py` 腳本展示了如何在 Python 環境中訪問和使用這些工具。

### 2.5 Project Tools Registry 位置

*   **狀態**: 已完成。
*   **說明**: 創建了 `MCP_Toolbox/data/project_tools_registry.json` 文件，用於註冊和管理所有可用的工具，包括本地 Python 腳本和外部服務（如 BMAD API Service）。

### 2.6 C4 和 UML 圖表更新

*   **狀態**: 建議。
*   **說明**: 建議根據實際的代碼實現更新 BMAD API Service 的 C4 和 UML 圖表，特別是關於與 MCP Toolbox 交互的部分。對於 `llm_query_executor.py` 腳本的詳細流程，可以添加更精確的序列圖。

## 3. 總結

通過本次更新，我們澄清了 `PROJECT_SUMMARY.md` 中與實際實現不符的部分，並為 MCP Toolbox 創建了缺失的架構和 RFC 文件。未來的開發應基於這些更新後的文檔進行。