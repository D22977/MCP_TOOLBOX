# BMAD MCP Plugin 架構

## 概述

BMAD MCP Plugin 是一個 Node.js 應用程式，提供一組實用程序來直接從命令行或潛在的 MCP 啟用環境中管理和測試 BMAD API Service。它作為與 BMAD API Service 互動的便捷包裝和自動化層。

## 系統上下文 (C1)

```mermaid
graph TD
    A[BMAD MCP Plugin] --> B[BMAD API Service]
    C[用戶/CLI] --> A
```

BMAD MCP Plugin 作為用戶/命令行界面和 BMAD API Service 之間的中介。

## 容器 (C2)

```mermaid
graph TD
    A[BMAD MCP Plugin - Node.js] --> B[BMAD API Service - Node.js/Express]
    C[用戶/CLI] --> A
    A --> D[MCP 工具箱 - Python]
```

- **BMAD MCP Plugin**: 一個 Node.js 應用程式，負責解析命令行參數、管理服務生命週期和執行測試。
- **BMAD API Service**: 核心 API 服務，由插件進行管理。
- **用戶/CLI**: 使用該插件的用戶或腳本。
- **MCP 工具箱**: 一個 Python 基礎的工具集，插件可以利用它來執行某些任務。

## 組件 (C3)

### `manage_service.js`

這是插件的主要入口點。它解析命令行參數並將任務委派給相應的模組。

```javascript
// bmad-mcp-plugin/manage_service.js
const ServiceManager = require('./utils/serviceManager');
const TestRunner = require('./utils/testRunner');
const { pluginLogger } = require('./utils/logger');

async function main() {
  const args = process.argv.slice(2);
  const command = args[0];

  const serviceManager = new ServiceManager();
  const testRunner = new TestRunner();

  switch (command) {
    case 'start':
      // ... 處理啟動命令
      break;

    case 'stop':
      // ... 處理停止命令
      break;

    case 'status':
      // ... 處理狀態命令
      break;
      
    case 'test':
      // ... 處理測試命令
      break;

    case 'logs':
      // ... 處理日誌命令
      break;

    default:
      // ... 顯示使用說明
  }
}

main();
```

### `ServiceManager`

負責啟動、停止和檢查 BMAD API Service 的狀態。它使用 `ps-list` 和 `tree-kill` 來管理 Node.js 程序。

```javascript
// bmad-mcp-plugin/utils/serviceManager.js (簡化)
class ServiceManager {
  constructor() {
    this.serviceConfig = config.service;
    this.servicePath = path.resolve(__dirname, '..', this.serviceConfig.path);
    this.serviceScript = this.serviceConfig.script;
    this.processKeyword = this.serviceConfig.processKeyword;
  }

  async start() { /* ... */ }
  async stop() { /* ... */ }
  async isRunning() { /* ... */ }
  async getStatus() { /* ... */ }
}
```

### `TestRunner`

執行針對 API 的預定義測試請求以驗證功能。

```javascript
// bmad-mcp-plugin/utils/testRunner.js (簡化)
class TestRunner {
  constructor() {
    this.testConfig = config.test;
  }

  async runTest(payload = this.testConfig.defaultPayload) {
    // ...
    const response = await axios.post(this.testConfig.url, payload, {
      timeout: this.testConfig.timeout,
      headers: {
        'Content-Type': 'application/json'
      }
    });
    // ...
    return {
      success: true,
      message: 'Test completed successfully.',
      data: response.data
    };
  }
}
```

### `logger.js`

為插件提供日誌記錄功能。

```javascript
// bmad-mcp-plugin/utils/logger.js
const winston = require('winston');
const path = require('path');

const logDir = path.resolve(__dirname, '..', 'logs');
// 確保日誌目錄存在
// ...

const pluginLogger = winston.createLogger({
  level: 'info',
  format: winston.format.combine(
    winston.format.timestamp(),
    winston.format.errors({ stack: true }),
    winston.format.json()
  ),
  defaultMeta: { service: 'bmad-mcp-plugin' },
  transports: [
    new winston.transports.File({ 
      filename: path.join(logDir, 'plugin-error.log'), 
      level: 'error' 
    }),
    new winston.transports.File({ 
      filename: path.join(logDir, 'plugin-combined.log') 
    })
  ]
});

if (process.env.NODE_ENV !== 'production') {
  pluginLogger.add(new winston.transports.Console({
    format: winston.format.simple()
  }));
}

module.exports = { pluginLogger };
```

### `config.js`

集中配置設置。

```javascript
// bmad-mcp-plugin/config.js
module.exports = {
  service: {
    name: 'BMAD API Service',
    path: '../bmad-api-service', // 相對於插件目錄的路徑
    script: 'server.js',
    processKeyword: 'server.js',
    port: process.env.BMAD_PORT || 3000
  },
  test: {
    url: `http://localhost:${process.env.BMAD_PORT || 3000}/agents/dispatch`,
    timeout: 10000,
    defaultPayload: {
      agentName: 'BMAD_PM',
      task: 'Generate a sample PRD for a new feature.'
    }
  },
  logs: {
    pluginLogPath: './logs/plugin-combined.log'
  }
};
```

## 資料流

```mermaid
sequenceDiagram
    participant User as 用戶
    participant Plugin as BMAD MCP Plugin
    participant Service as BMAD API Service
    participant MCP_Toolbox as MCP 工具箱

    User->>Plugin: node manage_service.js start
    activate Plugin
    Plugin->>Plugin: 檢查服務是否已在運行
    Plugin->>Service: 生成 Node.js 程序 (server.js)
    activate Service
    Service->>Service: 啟動 Express 伺服器
    Service-->>Plugin: 輸出 "listening" 消息
    Plugin->>User: 返回啟動成功消息
    deactivate Plugin

    User->>Plugin: node manage_service.js test
    activate Plugin
    Plugin->>Plugin: 準備測試資料
    Plugin->>Service: 發送 HTTP POST 請求到 /agents/dispatch
    activate Service
    Service->>Service: 處理請求
    Service-->>Plugin: 返回 HTTP 響應
    Plugin->>User: 返回測試結果
    deactivate Service
    deactivate Plugin

    User->>Plugin: node manage_service.js stop
    activate Plugin
    Plugin->>Plugin: 查找運行中的服務程序
    Plugin->>Service: 使用 tree-kill 終止程序
    deactivate Service
    Plugin->>User: 返回停止成功消息
    deactivate Plugin
```

## 與 MCP 工具箱的整合

該插件可以利用 MCP 工具箱來執行某些任務，例如：

1.  **日誌分析**: 使用 MCP 工具箱的分析工具來分析 `plugin.log`。
2.  **配置管理**: 使用 MCP 工具箱來管理插件的配置。
3.  **報告生成**: 使用 MCP 工具箱生成服務狀態或測試結果的報告。

目前的整合是通過環境變數和文件系統進行的。未來可以考慮更緊密的整合，例如直接調用 MCP 工具箱的 API。

## 檔案管理

為了確保適當的檔案管理和與資料庫的關聯，我們將使用 MCP 工具箱的檔案管理工具。

- **日誌文件**: `logs/plugin-combined.log` 和 `logs/plugin-error.log`
- **配置文件**: `config.js`
- **腳本**: `manage_service.js` 和 `utils/` 目錄中的模組
- **文檔**: `docs/` 目錄中的文件

所有這些檔案都將通過 MCP 工具箱進行管理，其元數據將存儲在 MCP 記憶系統中。