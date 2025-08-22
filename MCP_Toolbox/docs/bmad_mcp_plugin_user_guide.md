# BMAD MCP Plugin 使用指南

## 1. 概述

`bmad-mcp-plugin` 是一個命令行工具，旨在簡化 `bmad-api-service` 的開發、測試和管理。它使得在本地環境中啟動、停止、檢查狀態和測試 BMAD API 服務變得非常容易。

## 2. 安裝與設置

(假設 `bmad-mcp-plugin` 已在 `bmad-mcp-plugin` 目錄中正確設置和安裝)

## 3. 命令參考

### 3.1 `start` - 啟動 BMAD API Service

啟動 `bmad-api-service`。如果服務已經在運行，則會提示服務已在運行。

```bash
bmad-mcp-plugin start
```

*   **行為**: 在後台啟動 `node server.js` 進程。
*   **輸出**: 成功啟動會顯示確認信息和服務地址。

### 3.2 `stop` - 停止 BMAD API Service

停止正在運行的 `bmad-api-service`。

```bash
bmad-mcp-plugin stop
```

*   **行為**: 查找並終止 `node server.js` 進程。
*   **輸出**: 成功停止會顯示確認信息。

### 3.3 `status` - 檢查 BMAD API Service 狀態

檢查 `bmad-api-service` 是否正在運行。

```bash
bmad-mcp-plugin status
```

*   **行為**: 檢查是否有 `node` 進程正在運行 `server.js`。
*   **輸出**:
    *   如果運行中: `BMAD API Service is running.`
    *   如果未運行: `BMAD API Service is not running.`

### 3.4 `test` - 測試 BMAD API Service

向 `bmad-api-service` 的 `/agents/dispatch` 端點發送預定義的測試請求。

```bash
bmad-mcp-plugin test [--agent <agentName>] [--task <taskDescription>] [--use-llm]
```

*   **選項**:
    *   `--agent`: 指定要調用的 Agent 名稱 (默認: "BMAD_PM")。
    *   `--task`: 指定要執行的任務 (默認: "Generate a sample PRD")。
    *   `--use-llm`: 一個布爾標誌，如果提供，則在請求中設置 `useLLM=true`。
*   **行為**: 使用 `curl` 向 `http://localhost:3000/agents/dispatch` 發送 `POST` 請求。
*   **輸出**: 顯示發送的請求內容和從 API 服務接收到的響應。

### 3.5 `test-memory` - 測試 MCP 記憶整合 (高級)

(此命令是為了展示 BMAD API Service 與 MCP 記憶系統的整合能力而設計的示例)

```bash
bmad-mcp-plugin test-memory
```

*   **行為**: 執行一系列操作來測試記憶整合：
    1.  通過 LLM Agent (`useLLM=true`) 創建一個任務並存儲其結果到記憶中。
    2.  立即調用另一個 Agent (模擬新上下文) 來請求記憶中的信息。
*   **輸出**: 顯示每個步驟的請求、響應和最終是否成功從記憶中檢索到信息。

## 4. 使用示例

### 4.1 啟動並檢查狀態

```bash
# 啟動服務
bmad-mcp-plugin start
# 輸出: BMAD API Service started at http://localhost:3000

# 檢查狀態
bmad-mcp-plugin status
# 輸出: BMAD API Service is running.
```

### 4.2 測試標準 Agent

```bash
# 調用預設的 PM Agent
bmad-mcp-plugin test

# 調用自定義的 Agent
bmad-mcp-plugin test --agent BMAD_Analyst --task "Perform a trend analysis on Q2 sales data"
```

### 4.3 測試 LLM 增強 Agent

```bash
# 使用 LLM 能力調用 PM Agent
bmad-mcp-plugin test --agent BMAD_PM --task "Generate a detailed PRD for a new mobile app" --use-llm
```

### 4.4 停止服務

```bash
# 停止服務
bmad-mcp-plugin stop
# 輸出: BMAD API Service stopped.
```

## 5. 故障排除

*   **服務無法啟動**: 檢查端口 3000 是否被其他程序佔用。
*   **測試請求失敗**: 確保服務已啟動並正在監聽 `localhost:3000`。檢查 `bmad-api-service` 的日誌輸出。
*   **`curl` 命令未找到**: 確保你的系統環境中安裝了 `curl`。