# BMAD MCP Plugin 檔案管理

## 概述

本文檔描述了 BMAD MCP Plugin 的檔案管理策略，特別是與 MCP 工具箱的整合，以確保檔案與資料庫的關聯性，方便管理。

## 檔案結構

```
bmad-mcp-plugin/
├── manage_service.js      # 主腳本
├── package.json           # 專案相依性與腳本
├── README.md              # 專案說明文件
├── config.js              # 配置文件
├── logs/                  # 日誌文件 (使用 MCP 工具管理)
│   ├── plugin-combined.log
│   └── plugin-error.log
├── utils/                 # 工具模組
│   ├── serviceManager.js
│   ├── testRunner.js
│   ├── logger.js
│   └── ... (其他工具)
├── docs/                  # 專案文件 (使用 MCP 工具管理)
│   ├── README.md
│   ├── architecture.md
│   ├── usage.md
│   ├── configuration.md
│   └── file_management.md
└── tests/                 # 測試檔案
```

## 與 MCP 工具箱的整合

為了實現檔案與資料庫的關聯性，並方便管理，我們將使用 MCP 工具箱提供的檔案系統和記憶體管理工具。

### 1. 使用 MCP 檔案系統工具

所有與 `bmad-mcp-plugin` 專案相關的檔案操作，包括創建、讀取、寫入和刪除文件，都應通過 MCP 工具箱的 `filesystem` 工具進行。

```javascript
// utils/fileManager.js (新模組概念)
const path = require('path');

// 注意：這是一個概念性的範例，實際實現會依賴於 MCP 工具箱的 API
async function createDocumentationFile(fileName, content) {
  try {
    // 1. 使用 MCP 工具箱初始化
    const toolbox = require('MCP_Toolbox/core/mcp_toolbox_manager').get_mcp_toolbox();
    
    // 2. 獲取檔案系統工具實例
    const filesystem = toolbox.load_tool_instance('filesystem');
    
    // 3. 定義文件路徑
    const docsDir = path.resolve(__dirname, '..', 'docs');
    const filePath = path.join(docsDir, fileName);
    
    // 4. 使用 MCP 檔案系統工具創建文件
    await filesystem.write_file(filePath, content);
    
    // 5. 使用 MCP 記憶系統記錄文件元數據
    const memorySystem = toolbox.load_tool_instance('memory_system');
    await memorySystem.add_memory(
      `創建了文件: ${fileName}`,
      'bmad-mcp-plugin',
      {
        type: 'file_creation',
        project: 'bmad-mcp-plugin',
        file_path: filePath,
        file_name: fileName,
        created_at: new Date().toISOString()
      }
    );
    
    console.log(`文件 ${fileName} 已成功創建並記錄到 MCP 記憶系統。`);
  } catch (error) {
    console.error(`創建文件 ${fileName} 失敗:`, error);
  }
}
```

### 2. 日誌文件管理

`logger.js` 已經設置為將日誌寫入 `logs/` 目錄中的文件。為了更好地與 MCP 整合，我們可以擴展日誌記錄器以將重要的日誌條目存儲在 MCP 記憶系統中。

```javascript
// utils/logger.js (擴展示例)
const winston = require('winston');
const path = require('path');

const logDir = path.resolve(__dirname, '..', 'logs');
// 確保日誌目錄存在
// ... (現有代碼)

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

// 擴展日誌記錄器以與 MCP 記憶系統整合
function logWithMcpMemory(level, message, meta = {}) {
  // 記錄到文件 (現有行為)
  pluginLogger.log(level, message, meta);
  
  // 檢查是否需要記錄到 MCP 記憶
  if (meta.mcp_memory) {
    // 概念性代碼：實際實現會需要初始化 MCP 工具箱
    try {
      // const toolbox = require('MCP_Toolbox/core/mcp_toolbox_manager').get_mcp_toolbox();
      // const memorySystem = toolbox.load_tool_instance('memory_system');
      // await memorySystem.add_memory(
      //   message,
      //   'bmad-mcp-plugin',
      //   {
      //     type: 'log_entry',
      //     level: level,
      //     ...meta
      //   }
      // );
      // 注意：由於 logger.js 是同步的，而 MCP 調用可能是異步的，
      // 實際實現可能需要一個隊列或其他機制來處理異步操作。
    } catch (e) {
      // 靜默失敗，不要讓 MCP 錯誤影響主要日誌記錄
      console.warn('無法將日誌條目存儲到 MCP 記憶系統:', e);
    }
  }
}

// 導出擴展的記錄函數
module.exports = { 
  pluginLogger,
  logWithMcpMemory
};
```

### 3. 配置文件管理

`config.js` 是一個靜態配置文件。為了實現更動態的配置管理，我們可以創建一個腳本，該腳本使用 MCP 工具箱從中央配置存儲中加載配置。

```javascript
// utils/loadConfigFromMcp.js (新模組概念)
const localConfig = require('../config');

async function loadConfig() {
  try {
    // 1. 嘗試從 MCP 記憶系統加載配置
    const toolbox = require('MCP_Toolbox/core/mcp_toolbox_manager').get_mcp_toolbox();
    const memorySystem = toolbox.load_tool_instance('memory_system');
    
    // 2. 搜尋最新的配置記憶
    const configMemories = await memorySystem.search_memories(
      'project:bmad-mcp-plugin type:configuration',
      'bmad-mcp-plugin'
    );
    
    if (configMemories && configMemories.length > 0) {
      // 3. 使用最新的配置
      const latestConfig = JSON.parse(configMemories[0].content);
      console.log('從 MCP 記憶系統加載配置');
      return { ...localConfig, ...latestConfig };
    } else {
      // 4. 如果沒有找到，則使用本地配置
      console.log('使用本地配置文件');
      return localConfig;
    }
  } catch (error) {
    console.warn('從 MCP 記憶系統加載配置失敗，使用本地配置:', error);
    return localConfig;
  }
}

module.exports = { loadConfig };
```

然後在 `manage_service.js` 中使用它：

```javascript
// manage_service.js (修改後的概念)
const { loadConfig } = require('./utils/loadConfigFromMcp');
const ServiceManager = require('./utils/serviceManager');
const TestRunner = require('./utils/testRunner');
const { pluginLogger } = require('./utils/logger');

async function main() {
  // 1. 加載配置
  const config = await loadConfig();
  
  const args = process.argv.slice(2);
  const command = args[0];

  const serviceManager = new ServiceManager(config);
  const testRunner = new TestRunner(config);

  // ... 其餘代碼
}

main();
```

### 4. 自動化文件生成與更新

我們可以創建腳本來自動從程式碼生成文件（例如 API 端點文檔），並將其保存到 `docs` 目錄中，同時更新 MCP 記憶系統。

```javascript
// scripts/generateDocs.js (新腳本概念)
const fs = require('fs').promises;
const path = require('path');

async function generateDocumentation() {
  try {
    // 1. 初始化 MCP 工具箱
    const toolbox = require('MCP_Toolbox/core/mcp_toolbox_manager').get_mcp_toolbox();
    const filesystem = toolbox.load_tool_instance('filesystem');
    const memorySystem = toolbox.load_tool_instance('memory_system');
    
    // 2. 生成文件內容 (例如，解析 manage_service.js 以獲取命令列表)
    const commands = ['start', 'stop', 'status', 'test', 'logs'];
    let docContent = '# BMAD MCP Plugin 命令\n\n';
    docContent += '## 可用命令\n\n';
    commands.forEach(cmd => {
      docContent += `- \`${cmd}\`\n`;
    });
    
    // 3. 保存文件
    const docsDir = path.resolve(__dirname, '..', 'docs');
    const docPath = path.join(docsDir, 'commands.md');
    await filesystem.write_file(docPath, docContent);
    
    // 4. 記錄到 MCP 記憶系統
    await memorySystem.add_memory(
      '生成了 commands.md 文件',
      'bmad-mcp-plugin',
      {
        type: 'auto_doc_generation',
        project: 'bmad-mcp-plugin',
        file_path: docPath,
        file_name: 'commands.md',
        generated_at: new Date().toISOString()
      }
    );
    
    console.log('文件生成成功並記錄到 MCP 記憶系統。');
  } catch (error) {
    console.error('文件生成失敗:', error);
  }
}

// 如果直接運行此腳本
if (require.main === module) {
  generateDocumentation();
}

module.exports = { generateDocumentation };
```

## 文件格式與轉換

為了實現無縫的文件格式轉換，我們可以利用 MCP 工具箱或其他可用的工具（如 Pandoc）。

### 使用 MCP 工具箱進行格式轉換

如果 MCP 工具箱提供了文檔轉換工具，我們可以直接使用它。

```javascript
// utils/convertDoc.js (新模組概念)
const path = require('path');

async function convertDocument(inputFile, outputFormat) {
  try {
    // 1. 初始化 MCP 工具箱
    const toolbox = require('MCP_Toolbox/core/mcp_toolbox_manager').get_mcp_toolbox();
    
    // 2. 獲取文檔轉換工具 (假設存在)
    const docConverter = toolbox.load_tool_instance('doc_converter');
    
    // 3. 執行轉換
    const result = await docConverter.convert(inputFile, outputFormat);
    
    // 4. 記錄到 MCP 記憶系統
    const memorySystem = toolbox.load_tool_instance('memory_system');
    await memorySystem.add_memory(
      `文件 ${inputFile} 已轉換為 ${outputFormat}`,
      'bmad-mcp-plugin',
      {
        type: 'doc_conversion',
        project: 'bmad-mcp-plugin',
        input_file: inputFile,
        output_format: outputFormat,
        output_file: result.output_file,
        converted_at: new Date().toISOString()
      }
    );
    
    console.log(`文件 ${inputFile} 已成功轉換為 ${outputFormat}。`);
    return result;
  } catch (error) {
    console.error(`文件轉換失敗:`, error);
    throw error;
  }
}

module.exports = { convertDocument };
```

## 最佳實踐

### 1. 一致性

確保所有文件都遵循一致的結構和格式。

### 2. 版本控制

所有文件都應包含版本資訊和最後更新日期。

### 3. 自動化

盡可能自動化文件的創建、更新和轉換過程。

### 4. 可追溯性

通過 MCP 記憶系統，確保所有文件變更都是可追溯的。

### 5. 安全性

避免在文件中存儲敏感資訊，如 API 金鑰或密碼。

### 6. 與 MCP 工具箱深度整合

隨著 MCP 工具箱功能的發展，逐步將更多的檔案管理任務遷移到 MCP 工具箱上，以實現更好的集中管理和自動化。