# BMAD API Service - 架構概觀 (Architecture Overview)

此文件描述 BMAD API Service 與 BMAD-METHOD 框架及 MCP Toolbox 之間的整合架構。

## 元件 (Components)

- **BMAD API Service (本專案)**: 一個 Node.js/Express 應用程式，透過 HTTP 端點公開 BMAD-METHOD 的功能。
- **BMAD-METHOD CLI/框架**: 核心的 BMAD 框架，獨立安裝，提供 Agent 協調和程式碼庫工具。本專案目前主要透過 CLI 指令 (`child_process.spawn`) 與其互動。
- **MCP Toolbox**: 一個獨立的 Python 專案，提供工具、記憶體管理及 LLM 整合。關鍵元件包括：
  - **`MCP_LLM` 類別 (`core/mcp_llm.py`)**: 一個符合 LangChain `BaseLLM` 規範的 LLM 包裝類別，它將 LLM 呼叫委派給外部的「MCP LLM Agent Server」。
  - **MCP Toolbox API 服務 (例如, `services/tool_search_api`)**: 獨立的 Python 服務 (通常是 FastAPI)，公開特定功能，可能會直接使用 LLM (例如，需要 `GOOGLE_API_KEY` 或 `OPENAI_API_KEY`)。
  - **MCP LLM Agent Server (概念性/待確認)**: `MCP_LLM` 與之通訊的伺服器。其存在與設定方式尚待確認。
- **外部 LLM (例如, Google Gemini)**: 實際的 AI 模型提供者，透過 API 金鑰存取。

## 整合方法 (Integration Approaches)

目前正在考慮兩種將 BMAD Agents 與 MCP Toolbox LLM 功能整合的主要方法：

### 方法一：直接與 MCP Toolbox 服務/API 互動

- **描述**:
  1.  BMAD API Service 協調 BMAD agents。當某個 agent 需要 LLM 功能時，
  2.  BMAD API Service (或 Agent 的 Node.js 實作) 觸發 MCP Toolbox 環境中的一個 Python 腳本。
  3.  此腳本直接使用 MCP Toolbox 的內部模組 (例如, `MCP_LLM`、直接的 LLM API 呼叫) 來執行 LLM 任務。
  4.  結果會傳回給 BMAD API Service。
- **優點**:
  - 利用現有、經過測試的 MCP Toolbox LLM 功能。
  - 將 BMAD agent 邏輯與直接的 LLM API 管理解耦。
- **缺點**:
  - 需要管理行程間通訊 (Node.js -> Python)。
  - 與完全整合的解決方案相比，效率可能較低。

### 方法二：透過專屬的 MCP LLM Agent Server 整合

- **描述**:
  1.  如果「MCP LLM Agent Server」是一個獨立、可執行的服務，則進行部署和設定。此伺服器將負責使用設定的 API 金鑰 (例如, `GOOGLE_API_KEY`) 處理 LLM 請求。
  2.  設定 `MCP_LLM` 類別 (在 MCP Toolbox 環境中，或如果 `MCP_LLM` 可在伺服器端使用，則在自訂的 BMAD agent 環境中) 以指向此伺服器的 URL。
  3.  BMAD agents 隨後將使用 `MCP_LLM` 進行 LLM 呼叫，這些呼叫會被轉發到專屬伺服器。
- **優點**:
  - 如果伺服器存在且適用，則提供更清晰、更直接的整合路徑。
  - 集中化 LLM 管理和金鑰設定。
- **缺點**:
  - 需要探索、設定，並可能修改「MCP LLM Agent Server」。
  - 增加了另一個需要部署和管理的服務。

## 目前實作 (基於方法一)

目前的 `server.js` 為 `/codebase/flatten` 端點實作了方法一：
1.  它接收一個 API 請求。
2.  它使用 `child_process.spawn` 來執行 `npx bmad-method flatten ...` CLI 指令。

計畫中的 LLM 互動實作將遵循類似的模式：
1.  接收一個指示 Agent 需要 LLM 功能的 API 請求。
2.  執行 MCP Toolbox 中的一個 Python 腳本 (例如，使用 `child_process.spawn` 執行 `python path/to/mcp_script.py`)。
3.  傳遞必要的參數 (任務描述、上下文) 給 Python 腳本。
4.  擷取 Python 腳本的輸出並透過 API 回傳。

### Python 腳本開發規範

所有為此整合開發的 MCP Toolbox Python 腳本將遵循以下規範：

*   **語言與風格**：使用 Python 進行開發，並嚴格遵守 FP8 (Future Python 8) 編碼規範，確保程式碼的現代性、清晰度和一致性。
*   **模組化設計**：腳本應設計為可模組化、可重用的元件，便於測試和整合。
*   **錯誤處理**：完善的錯誤處理機制，能提供清晰的錯誤訊息回報給 BMAD API Service。
*   **標準輸出/輸入**：與 BMAD API Service 的通訊主要透過標準輸出 (stdout) 回傳結果，標準輸入 (stdin) 或命令列參數接收指令。

## 圖表 (文字表示)

### 元件互動圖 (Component Interaction Diagram)

```
+------------------+       +----------------------+        +---------------------+
|  使用者/應用程式 (客戶端) |<----->| BMAD API Service     |<------>| BMAD-METHOD CLI     |
+------------------+ HTTP  +----------------------+ spawn  +---------------------+
                                      | spawn / HTTP
                                      v
                            +----------------------+
                            | MCP Toolbox Scripts  |
                            | (Python)             |
                            +----------------------+
                                      | (使用)
                                      v
                            +----------------------+    +------------------+
                            | MCP Toolbox Core     |<-->| MCP LLM Agent    | (若存在)
                            | (`MCP_LLM`, etc.)    |    | Server (?)       |
                            +----------------------+    +------------------+
                                      | (使用)                 |
                                      v                         |
                            +----------------------+          |
                            | 外部 LLM              |<---------+
                            | (Google Gemini, etc.)|  (API Key 設定)
                            +----------------------+
```

### LLM 任務序列圖 (Sequence Diagram for LLM Task) (規劃中)

```
使用者/應用程式 -> BMAD API Service: POST /agents/dispatch {agent, task}
BMAD API Service -> BMAD API Service: 判斷需要 LLM
BMAD API Service -> MCP Toolbox Script: spawn `python script.py` 並帶參數
MCP Toolbox Script -> MCP Toolbox Script: 載入 `MCP_LLM` 或直接使用 API
MCP Toolbox Script -> MCP LLM Agent Server 或 外部 LLM: (透過 MCP_LLM 或直接)
MCP LLM Agent Server 或 外部 LLM -> MCP Toolbox Script: LLM 回應
MCP Toolbox Script -> BMAD API Service: 腳本輸出/結果
BMAD API Service -> 使用者/應用程式: 包含 LLM 結果的 JSON 回應
```