# BMAD MCP Plugin 配置

## 概述

BMAD MCP Plugin 的配置通過 `config.js` 文件進行管理。此文件包含服務路徑、測試設置和日誌配置等設置。

## 配置文件結構

`config.js` 文件導出一個包含以下主要部分的對象：

```javascript
// bmad-mcp-plugin/config.js
module.exports = {
  service: {
    // 服務相關配置
  },
  test: {
    // 測試相關配置
  },
  logs: {
    // 日誌相關配置
  }
};
```

## 服務配置 (`service`)

此部分定義了如何與 BMAD API Service 進行交互。

```javascript
service: {
  name: 'BMAD API Service', // 服務的友好名稱
  path: '../bmad-api-service', // 相對於插件目錄的 bmad-api-service 路徑
  script: 'server.js', // 要執行的腳本文件名
  processKeyword: 'server.js', // 用於識別運行中服務程序的關鍵字
  port: process.env.BMAD_PORT || 3000 // 服務監聽的端口
}
```

### 詳細說明

- **`name`**: 服務的顯示名稱，用於日誌和錯誤消息。
- **`path`**: `bmad-api-service` 目錄的路徑。默認值是相對於插件目錄的 `../bmad-api-service`。如果您的目錄結構不同，請修改此路徑。
- **`script`**: 在 `bmad-api-service` 目錄中要執行的主腳本文件名。通常為 `server.js`。
- **`processKeyword`**: 用於在程序列表中識別 BMAD API Service 程序的關鍵字。這在 `ServiceManager` 檢查服務是否已在運行時使用。默認為 `server.js`。
- **`port`**: BMAD API Service 監聽的端口。默認為 3000。可以通過設置環境變量 `BMAD_PORT` 來覆蓋此值。

## 測試配置 (`test`)

此部分定義了運行預定義測試時使用的設置。

```javascript
test: {
  url: `http://localhost:${process.env.BMAD_PORT || 3000}/agents/dispatch`, // 測試請求的 URL
  timeout: 10000, // 請求超時時間（毫秒）
  defaultPayload: { // 發送到 /agents/dispatch 端點的默認測試數據
    agentName: 'BMAD_PM',
    task: 'Generate a sample PRD for a new feature.'
  }
}
```

### 詳細說明

- **`url`**: 發送測試請求的完整 URL。它使用 `service.port` 配置的相同端口。
- **`timeout`**: 在終止請求之前等待服務響應的時間（以毫秒為單位）。默認為 10 秒。
- **`defaultPayload`**: 發送到 `/agents/dispatch` 端點的默認 JSON 對象。此對象必須包含 `agentName` 和 `task` 字段。
  - `agentName`: 要調度的 BMAD Agent 的名稱（例如 `BMAD_PM`, `BMAD_BA`）。
  - `task`: 要分配給 Agent 的任務描述。

## 日誌配置 (`logs`)

此部分定義了插件日誌文件的位置。

```javascript
logs: {
  pluginLogPath: './logs/plugin-combined.log' // 插件日誌文件的路徑
}
```

### 詳細說明

- **`pluginLogPath`**: 存儲插件日誌的文件路徑。默認為 `./logs/plugin-combined.log`。

## 環境變量

插件還可以通過環境變量進行配置，這些變量會覆蓋 `config.js` 中的默認值：

- **`BMAD_PORT`**: 覆蓋服務和測試 URL 的默認端口 (3000)。

## 配置示例

以下是一個自定義配置的示例，假設 `bmad-api-service` 位於不同的路徑，並且您希望使用不同的端口和測試任務：

```javascript
// bmad-mcp-plugin/config.js
module.exports = {
  service: {
    name: 'BMAD API Service',
    path: '../../projects/bmad/bmad-api-service', // 自定義路徑
    script: 'server.js',
    processKeyword: 'server.js',
    port: process.env.BMAD_PORT || 8080 // 自定義端口
  },
  test: {
    url: `http://localhost:${process.env.BMAD_PORT || 8080}/agents/dispatch`,
    timeout: 15000, // 增加超時時間
    defaultPayload: {
      agentName: 'BMAD_BA',
      task: 'Analyze requirements for the new user authentication module.' // 自定義測試任務
    }
  },
  logs: {
    pluginLogPath: './logs/bmad-plugin.log' // 自定義日誌文件名
  }
};
```

## 最佳實踐

1.  **環境特定配置**: 對於不同的環境（開發、測試、生產），請使用環境變量來覆蓋配置值，而不是維護多個 `config.js` 文件。
2.  **敏感信息**: 不要在 `config.js` 中硬編碼敏感信息（如 API 密鑰）。請使用環境變量或安全的密鑰管理系統。
3.  **與 MCP 工具箱整合**: 考慮使用 MCP 工具箱的配置管理工具來動態加載和管理配置，而不是靜態文件。這可以提供更大的靈活性和集中管理。