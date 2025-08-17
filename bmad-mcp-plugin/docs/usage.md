# BMAD MCP Plugin 使用指南

## 概述

BMAD MCP Plugin 提供了一組簡單的命令行指令來管理 BMAD API Service 的生命週期並執行基本測試。

## 前提條件

在使用此插件之前，請確保：

1.  **Node.js (v14 或更高版本)** 已安裝。
2.  `bmad-api-service` 專案已設置並配置，如其 README 中所述。
3.  `bmad-api-service` 位於相對於此插件目錄的 `../bmad-api-service`，或已在 `config.js` 中更新路徑。
4.  `bmad-api-service` 的 `.env` 文件已正確配置，特別是 `GOOGLE_API_KEY`（如果需要 LLM 功能）。

## 安裝

1.  導航到 `bmad-mcp-plugin` 目錄：
    ```bash
    cd bmad-mcp-plugin
    ```
2.  安裝所需的 Node.js 依賴項：
    ```bash
    npm install
    ```

## 執行指令

在 `bmad-mcp-plugin` 目錄中，運行 `manage_service.js` 腳本並帶上以下命令之一：

```bash
# 啟動 BMAD API 服務
node manage_service.js start

# 停止 BMAD API 服務
node manage_service.js stop

# 檢查服務狀態
node manage_service.js status

# 執行預定義測試
node manage_service.js test

# 顯示日誌文件信息（基本）
node manage_service.js logs
```

### 詳細指令說明

#### `start`

啟動 BMAD API 服務。

- **行為**:
  1.  檢查服務是否已在運行。
  2.  如果未運行，則在 `bmad-api-service` 目錄中生成 `node server.js` 程序。
  3.  等待服務啟動消息（"listening at http://..."）。
  4.  返回成功或失敗的消息。
- **輸出**:
  - 成功: `{"success": true, "message": "Service started successfully.", "pid": 12345}`
  - 失敗: `{"success": false, "message": "Service is already running.", "pid": 12345}` 或錯誤消息。

#### `stop`

停止正在運行的 BMAD API 服務。

- **行為**:
  1.  檢查服務是否正在運行。
  2.  如果正在運行，則使用 `tree-kill` 終止程序及其子程序。
  3.  返回成功或失敗的消息。
- **輸出**:
  - 成功: `{"success": true, "message": "Service stopped successfully."}`
  - 失敗: `{"success": false, "message": "Service is not running."}` 或錯誤消息。

#### `status`

檢查 BMAD API 服務的狀態和資源使用情況。

- **行為**:
  1.  檢查服務是否正在運行。
  2.  如果正在運行，則使用 `pidusage` 獲取 CPU 和記憶體使用情況。
- **輸出**:
  - 運行中: `{"running": true, "pid": 12345, "cpu": "0.10%", "memory": "50.00 MB"}`
  - 未運行: `{"running": false, "message": "Service is not running."}`

#### `test`

對 BMAD API 服務執行預定義的測試請求。

- **行為**:
  1.  向 `/agents/dispatch` 端點發送一個 POST 請求，帶有 `config.js` 中定義的 `defaultPayload`。
  2.  處理 API 的響應，無論是成功還是錯誤。
- **輸出**:
  - 成功: `{"success": true, "message": "Test completed successfully.", "data": {...}}`
  - 失敗: `{"success": false, "message": "API Request failed with status 500", "error": {...}}`

#### `logs`

顯示有關日誌文件的信息。

- **行為**:
  1.  顯示 `plugin.log` 文件的路徑。
  2.  指示服務日誌由服務管理器捕獲。
- **輸出**:
  ```
  Plugin logs can be found at: ./logs/plugin-combined.log
  Service logs are captured by the service manager.
  ```

## 示例工作流程

以下是一個典型的使用流程：

1.  **啟動服務**:
    ```bash
    node manage_service.js start
    ```
    預期輸出:
    ```json
    {
      "success": true,
      "message": "Service started successfully.",
      "pid": 12345
    }
    ```

2.  **檢查狀態**:
    ```bash
    node manage_service.js status
    ```
    預期輸出:
    ```json
    {
      "running": true,
      "pid": 12345,
      "cpu": "0.10%",
      "memory": "50.00 MB"
    }
    ```

3.  **運行測試**:
    ```bash
    node manage_service.js test
    ```
    預期輸出:
    ```json
    {
      "success": true,
      "message": "Test completed successfully.",
      "data": {
        "agent": "BMAD_PM",
        "task": "Generate a sample PRD for a new feature.",
        "status": "dispatched",
        "timestamp": "2023-10-27T10:00:00.000Z"
      }
    }
    ```
    或者，如果啟用了 LLM:
    ```json
    {
      "success": true,
      "message": "Test completed successfully.",
      "data": {
        "agent": "BMAD_PM",
        "task": "Generate a sample PRD for a new feature.",
        "status": "completed_with_llm",
        "result": "根據您的要求，這是一個新功能的示例 PRD...",
        "timestamp": "2023-10-27T10:00:00.000Z"
      }
    }
    ```

4.  **停止服務**:
    ```bash
    node manage_service.js stop
    ```
    預期輸出:
    ```json
    {
      "success": true,
      "message": "Service stopped successfully."
    }
    ```

## 錯誤處理

插件會處理各種錯誤情況，例如：

- **服務已在運行**: `start` 命令會檢測到並返回相應消息。
- **服務未運行**: `stop` 和 `test` 命令會檢測到並返回相應消息。
- **API 請求失敗**: `test` 命令會捕獲並報告來自 API 的錯誤。
- **程序啟動超時**: `start` 命令會在 15 秒後超時並嘗試終止未響應的程序。
- **日誌文件訪問問題**: `logs` 命令會指示日誌文件的位置，用戶可以手動檢查。

## 與 MCP 工具箱的整合

此插件可以與 MCP 工具箱整合，以增強其功能：

1.  **使用 MCP 工具箱啟動服務**: 可以修改 `ServiceManager` 以使用 MCP 工具箱的程序管理工具。
2.  **使用 MCP 工具箱執行測試**: 可以修改 `TestRunner` 以使用 MCP 工具箱的 HTTP 請求工具。
3.  **將日誌存儲在 MCP 記憶中**: 可以修改日誌記錄器以將日誌條目存儲在 MCP 記憶系統中。
4.  **配置管理**: 可以使用 MCP 工具箱的配置管理工具來管理 `config.js`。

這些整合將使插件更強大且與 MCP 生態系統更加一致。