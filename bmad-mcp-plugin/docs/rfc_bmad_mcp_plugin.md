# RFC: BMAD MCP Plugin - BMAD API Service 管理與測試插件

## 1. 概述

**標題**: BMAD MCP Plugin - BMAD API Service 管理與測試插件
**作者**: [您的姓名]
**狀態**: 草稿 (Draft)
**創建日期**: 2025-08-17
**相關組件**: BMAD API Service, MCP Toolbox

### 1.1 目的

本文檔定義了 BMAD MCP Plugin 的功能、命令接口和與 BMAD API Service 的交互方式。其目的是為開發者提供一個方便的命令行工具，用於在開發和測試環境中管理 BMAD API Service 的生命週期並驗證其功能。

### 1.2 背景與動機

BMAD API Service 作為一個獨立的 Node.js 應用，需要被啟動、停止和監控。雖然可以直接使用 `node server.js` 或 `npm start` 來運行，但這缺乏自動化、狀態檢查和測試功能。

此 RFC 的動機是：
1.  **簡化管理**: 提供一個統一的 CLI 工具來啟動、停止和檢查 BMAD API Service。
2.  **自動化測試**: 提供一個內置的測試機制，可以快速驗證 API 的核心功能。
3.  **與 MCP 生態系統對齊**: 作為 MCP Toolbox 生態系統的一部分，提供管理其他 MCP 服務的範例。
4.  **提升開發體驗**: 為開發者和持續集成 (CI) 流程提供便利。

## 2. 功能詳細規範

### 2.1 核心功能

BMAD MCP Plugin 是一個 Node.js 命令行應用，提供以下核心功能：

1.  **啟動服務 (`start`)**: 啟動 BMAD API Service 進程。
2.  **停止服務 (`stop`)**: 停止正在運行的 BMAD API Service 進程。
3.  **檢查狀態 (`status`)**: 檢查 BMAD API Service 是否正在運行，並報告其進程 ID 和資源使用情況。
4.  **運行測試 (`test`)**: 向 BMAD API Service 的 `/agents/dispatch` 端點發送預定義的測試請求，以驗證其功能。
5.  **顯示日誌 (`logs`)**: 顯示有關日誌文件位置的信息。

### 2.2 命令接口

插件通過 `node manage_service.js <command>` 的形式調用。

#### 2.2.1 `start`

啟動 BMAD API Service。

- **命令**: `node manage_service.js start`
- **行為**:
  1.  檢查 BMAD API Service 是否已在運行（通過查找進程）。
  2.  如果已在運行，則輸出錯誤信息並退出。
  3.  如果未運行，則在配置的路徑 (`../bmad-api-service`) 下生成 `node server.js` 程序。
  4.  監聽子進程的 stdout 和 stderr，尋找 "listening at http://..." 消息。
  5.  一旦檢測到成功啟動的消息，則輸出成功信息，包括進程 ID。
  6.  如果在合理時間內（例如 15 秒）未啟動，則嘗試終止該進程並輸出錯誤信息。
- **輸出**:
  - **成功**:
    ```json
    {
      "success": true,
      "message": "Service started successfully.",
      "pid": 12345
    }
    ```
  - **失敗 (已在運行)**:
    ```json
    {
      "success": false,
      "message": "Service is already running.",
      "pid": 12345
    }
    ```
  - **失敗 (啟動超時)**:
    ```json
    {
      "success": false,
      "message": "Service did not start within the expected time."
    }
    ```

#### 2.2.2 `stop`

停止 BMAD API Service。

- **命令**: `node manage_service.js stop`
- **行為**:
  1.  檢查 BMAD API Service 是否正在運行。
  2.  如果未運行，則輸出錯誤信息並退出。
  3.  如果正在運行，則使用 `tree-kill` 庫向其進程 ID 發送 `SIGTERM` 信號，以優雅地終止進程及其所有子進程。
  4.  輸出成功或失敗信息。
- **輸出**:
  - **成功**:
    ```json
    {
      "success": true,
      "message": "Service stopped successfully."
    }
    ```
  - **失敗 (未運行)**:
    ```json
    {
      "success": false,
      "message": "Service is not running."
    }
    ```
  - **失敗 (終止錯誤)**:
    ```json
    {
      "success": false,
      "message": "Failed to stop service: <error details>"
    }
    ```

#### 2.2.3 `status`

檢查 BMAD API Service 的狀態。

- **命令**: `node manage_service.js status`
- **行為**:
  1.  檢查 BMAD API Service 是否正在運行。
  2.  如果未運行，則輸出狀態信息。
  3.  如果正在運行，則使用 `pidusage` 庫獲取其 CPU 和記憶體使用情況。
  4.  輸出詳細的狀態信息。
- **輸出**:
  - **未運行**:
    ```json
    {
      "running": false,
      "message": "Service is not running."
    }
    ```
  - **運行中**:
    ```json
    {
      "running": true,
      "pid": 12345,
      "cpu": "0.10%",
      "memory": "50.00 MB"
    }
    ```

#### 2.2.4 `test`

運行針對 BMAD API Service 的預定義測試。

- **命令**: `node manage_service.js test`
- **行為**:
  1.  向 BMAD API Service 的 `/agents/dispatch` 端點發送一個 `POST` 請求。
  2.  請求體來自 `config.js` 中的 `test.defaultPayload`。
  3.  處理 API 的響應，無論是成功還是錯誤。
  4.  輸出測試結果。
- **輸出**:
  - **成功**:
    ```json
    {
      "success": true,
      "message": "Test completed successfully.",
      "data": {
        // API 返回的實際數據
      }
    }
    ```
  - **失敗 (API 錯誤)**:
    ```json
    {
      "success": false,
      "message": "API Request failed with status 500",
      "error": {
        // API 返回的錯誤詳細信息
      }
    }
    ```
  - **失敗 (網絡錯誤)**:
    ```json
    {
      "success": false,
      "message": "No response received from the API. Is the service running and accessible?",
      "error": "timeout of 10000ms exceeded" // 或其他 axios 錯誤
    }
    ```

#### 2.2.5 `logs`

顯示日誌文件信息。

- **命令**: `node manage_service.js logs`
- **行為**:
  1.  輸出插件日誌文件的路徑。
  2.  指示服務日誌由服務管理器捕獲。
- **輸出**:
  ```
  Plugin logs can be found at: ./logs/plugin-combined.log
  Service logs are captured by the service manager.
  ```

### 2.3 配置

插件的行為通過 `config.js` 文件進行配置。

#### 2.3.1 `service` 配置

- `name` (string): 服務的友好名稱。
- `path` (string): 相對於插件目錄的 `bmad-api-service` 路徑。
- `script` (string): 要執行的腳本文件名 (通常是 `server.js`)。
- `processKeyword` (string): 用於識別運行中服務程序的關鍵字。
- `port` (number): 服務監聽的端口 (默認為 3000)。

#### 2.3.2 `test` 配置

- `url` (string): 測試請求的完整 URL (基於配置的端口)。
- `timeout` (number): 請求超時時間（毫秒）。
- `defaultPayload` (object): 發送到 `/agents/dispatch` 端點的默認測試數據。

#### 2.3.3 `logs` 配置

- `pluginLogPath` (string): 插件日誌文件的路徑。

## 3. 與 BMAD API Service 的交互

插件與 BMAD API Service 的交互主要通過以下方式：

1.  **進程管理**: 使用 Node.js 的 `child_process` 模組生成和終止 BMAD API Service 的 Node.js 進程。
2.  **HTTP 請求**: 使用 `axios` 庫向 BMAD API Service 的 RESTful API 端點發送 HTTP 請求。
3.  **狀態檢查**: 使用 `ps-list` 庫列出系統進程，並根據 `processKeyword` 查找 BMAD API Service 進程。
4.  **資源監控**: 使用 `pidusage` 庫獲取運行中進程的 CPU 和記憶體使用情況。

## 4. 與 MCP Toolbox 的關係

雖然 BMAD MCP Plugin 本身不是一個 MCP 服務，但它在設計上與 MCP Toolbox 生態系統保持一致：

1.  **工具化管理**: 就像 MCP Toolbox 管理其他工具一樣，此插件專門用於管理 BMAD API Service。
2.  **配置驅動**: 使用類似於 MCP Toolbox 的配置文件 (`config.js`)。
3.  **日誌記錄**: 使用 `winston` 進行日誌記錄，這與 MCP Toolbox 的日誌策略相似。
4.  **未來整合**: 可以擴展插件以使用 MCP Toolbox 的功能，例如：
    *   使用 MCP Toolbox 的文件管理工具來處理日誌。
    *   將插件的操作記錄到 MCP Toolbox 的記憶系統中。
    *   通過 MCP Toolbox 的配置管理工具來動態加載配置。

## 5. 安全性考量

- **命令執行**: 插件會生成外部進程。應確保 `config.js` 中的路徑配置正確，以防止執行意外的命令。
- **網絡請求**: `test` 命令會向本地網絡發送請求。應確保目標 URL 是預期的 BMAD API Service 地址。
- **進程終止**: `stop` 命令會終止進程。應確保 `processKeyword` 配置精確，以避免誤殺其他進程。

## 6. 向後兼容性

- 對插件的任何更改都應遵循語義化版本控制。
- 新增命令或為現有命令添加新的可選參數通常向後兼容。
- 修改現有命令的行為或輸出格式將是不兼容的更改，需要增加主版本號。

## 7. 測試策略

- 為核心模組 (`ServiceManager`, `TestRunner`) 編寫單元測試。
- 使用模擬 (mocking) 來隔離對 `ps-list`, `tree-kill`, `pidusage`, `axios` 等外部庫的調用。
- 為 `manage_service.js` 的主命令路由邏輯編寫集成測試。

## 8. 結論

BMAD MCP Plugin 是一個實用的命令行工具，旨在簡化 BMAD API Service 的開發、測試和管理。通過提供標準化的 `start`, `stop`, `status`, `test` 命令，它提高了開發效率並為自動化流程提供了基礎。此 RFC 為插件的功能和接口提供了清晰的規範，並為其未來的發展和與 MCP Toolbox 的進一步整合提供了方向。