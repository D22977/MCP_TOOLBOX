# BMAD MCP Plugin 開發指南

## 概述

此文件概述了 BMAD MCP Plugin 的開發原則和指南，以確保程式碼品質、一致性和可維護性。

## 開發原則

### 1. 撰寫詳細註解

所有程式碼都應包含清晰、詳細的註解，解釋其目的、邏輯和潛在的陷阱，便於後續維護和他人理解。

```javascript
// 好的範例
/**
 * 檢查 BMAD API 服務是否正在運行。
 * 
 * 此函數使用 ps-list 庫來獲取所有正在運行的程序列表，
 * 然後根據配置的 processKeyword 查找匹配的程序。
 * 
 * @returns {Promise<{running: boolean, pid?: number}>} 
 *   一個解析為包含 running (boolean) 和可選 pid (number) 的對象的 Promise。
 */
async isRunning() {
  // ...
}

// 需要改進的範例
// 檢查服務是否運行
async isRunning() {
  // ...
}
```

### 2. 使用繁體中文

所有程式碼內的註解、變數名稱（若語意相關）及文件皆使用繁體中文，以保持專案的一致性。

```javascript
// 好的範例
const serviceManager = new ServiceManager(); // 服務管理器
const isRunning = await serviceManager.isRunning(); // 檢查是否運行

// 需要改進的範例
const svcMgr = new ServiceManager(); // svc mgr?
const running = await svcMgr.isRunning(); // what is running?
```

### 3. 使用 MCP 工具協助開發

積極整合和利用 MCP Toolbox 提供的工具和功能，特別是其記憶體管理和 LLM 整合能力，以提升開發效率和系統智慧。

```javascript
// 概念性範例：在關鍵操作後記錄到 MCP 記憶
const toolbox = require('MCP_Toolbox/core/mcp_toolbox_manager').get_mcp_toolbox();
const memorySystem = toolbox.load_tool_instance('memory_system');

async function performCriticalOperation() {
  try {
    // ... 執行關鍵操作
    const result = await someOperation();
    
    // 記錄到 MCP 記憶
    await memorySystem.add_memory(
      `關鍵操作成功完成: ${JSON.stringify(result)}`,
      'bmad-mcp-plugin',
      {
        type: 'critical_operation',
        status: 'success',
        timestamp: new Date().toISOString()
      }
    );
    
    return result;
  } catch (error) {
    // 記錄錯誤到 MCP 記憶
    await memorySystem.add_memory(
      `關鍵操作失敗: ${error.message}`,
      'bmad-mcp-plugin',
      {
        type: 'critical_operation',
        status: 'error',
        error: error.message,
        stack: error.stack,
        timestamp: new Date().toISOString()
      }
    );
    
    throw error;
  }
}
```

### 4. 多與開發者交流

在開發過程中，主動與其他開發者溝通協作，分享進度、討論問題，並積極尋求回饋，以確保專案符合需求且易於維護。

### 5. 使用 Python 開發遵守 FP8 規範

所有未來新增或整合的 Python 程式碼（例如，用於與 MCP Toolbox 互動的腳本）將遵循 FP8 (Future Python 8) 規範，確保程式碼的現代性、可讀性和可維護性。

## FP8 規範詳細說明 (適用於 Python 程式碼)

FP8 規範是一套用於現代 Python 開發的最佳實踐，旨在提高程式碼品質和可維護性。

### 1. 型別提示 (Type Hints)

所有函數和方法都應使用型別提示來明確參數和返回值的型別。

```python
# 好的範例
def add_numbers(a: int, b: int) -> int:
    """將兩個整數相加。"""
    return a + b

# 需要改進的範例
def add_numbers(a, b):
    return a + b
```

### 2. 文件字串 (Docstrings)

所有模組、類別、函數和方法都應包含描述其功能、參數、返回值和例外的文件字串。

```python
# 好的範例
def calculate_area(length: float, width: float) -> float:
    """
    計算矩形的面積。
    
    Args:
        length: 矩形的長度。
        width: 矩形的寬度。
        
    Returns:
        矩形的面積。
        
    Raises:
        ValueError: 如果長度或寬度為負數。
    """
    if length < 0 or width < 0:
        raise ValueError("長度和寬度必須為非負數。")
    return length * width
```

### 3. 現代 Python 語法

使用現代 Python 語法和特性，如 f-字串、路徑庫 (pathlib)、資料類別 (dataclasses) 等。

```python
# 好的範例
from pathlib import Path

file_path = Path("data") / "input.txt"
print(f"讀取檔案: {file_path}")

# 需要改進的範例
import os

file_path = os.path.join("data", "input.txt")
print("讀取檔案: " + file_path)
```

### 4. 錯誤處理

使用適當的例外處理來管理錯誤，避免使用過於寬泛的例外捕獲。

```python
# 好的範例
try:
    with open("file.txt", "r") as f:
        data = f.read()
except FileNotFoundError:
    print("找不到檔案。")
except IOError:
    print("讀取檔案時發生錯誤。")

# 需要改進的範例
try:
    with open("file.txt", "r") as f:
        data = f.read()
except Exception:
    print("發生錯誤。")
```

### 5. 測試

為所有關鍵功能編寫單元測試，確保程式碼的正確性和可靠性。

```python
# 好的範例
import unittest

def add_numbers(a, b):
    return a + b

class TestAddNumbers(unittest.TestCase):
    def test_add_positive_numbers(self):
        self.assertEqual(add_numbers(1, 2), 3)
        
    def test_add_negative_numbers(self):
        self.assertEqual(add_numbers(-1, -2), -3)
```

### 6. 程式碼風格

遵循 PEP 8 程式碼風格指南，並使用工具（如 black, flake8）進行自動格式化和檢查。

## 專案結構指南

### Node.js 程式碼

- 使用清晰的模組化結構。
- 將相關功能分組到單獨的檔案或目錄中 (如 `utils/`)。
- 遵循 Express.js 最佳實踐 (雖然這個插件本身不是 Express 應用)。

### Python 程式碼 (與 MCP 整合)

- 遵循 FP8 規範。
- 使用 `scripts/` 或 `mcp-scripts/` 目錄存放與 MCP 整合的腳本。
- 確保 Python 腳本可以直接從命令行執行，並能通過環境變數接收參數。

## 程式碼審查

所有程式碼在合併到主分支之前都應經過程式碼審查。審查應關注：

- 程式碼品質和可讀性。
- 是否符合開發原則和 FP8 規範。
- 是否正確使用了 MCP 工具。
- 是否有適當的錯誤處理和測試。

## 日誌記錄最佳實踐

- 使用適當的日誌級別 (error, warn, info, debug)。
- 在關鍵操作點記錄日誌。
- 包含足夠的上下文信息以便於調試。
- 避免記錄敏感信息。

```javascript
// 好的範例
const { pluginLogger } = require('./utils/logger');

// ...
this.log.info(`正在嘗試啟動 ${this.serviceConfig.name}...`);
// ...
this.log.error(`啟動 ${this.serviceConfig.name} 失敗: ${err.message}`);
// ...
this.log.debug(`[Service ${streamName}] ${output.trim()}`);
```

## 錯誤處理最佳實踐

- 始終使用 `async/await` 或 Promises 進行異步操作。
- 為所有異步操作提供適當的錯誤處理。
- 向用戶提供清晰的錯誤消息。
- 在適當的時候記錄錯誤堆疊追蹤。

```javascript
// 好的範例
try {
  const result = await someAsyncOperation();
  // ... 處理成功結果
} catch (error) {
  // 記錄錯誤 (包含堆疊追蹤)
  this.log.error(`操作失敗: ${error.message}`, { stack: error.stack });
  // 向調用者傳播錯誤或返回適當的錯誤響應
  throw new Error(`操作失敗: ${error.message}`);
}
```

## 測試策略

- 為核心功能編寫單元測試。
- 為 CLI 命令編寫集成測試。
- 使用模擬 (mocking) 來隔離外部依賴 (如 HTTP 請求、文件系統)。

```javascript
// tests/testServiceManager.js (概念性範例)
const ServiceManager = require('../utils/serviceManager');
const sinon = require('sinon');
const psList = require('ps-list');
const treeKill = require('tree-kill');

describe('ServiceManager', function() {
  describe('isRunning', function() {
    it('應該在找到匹配的程序時返回 true', async function() {
      // 模擬 psList 以返回一個匹配的程序
      sinon.stub(psList, 'default').resolves([{ cmd: 'node server.js', pid: 12345 }]);
      
      const serviceManager = new ServiceManager();
      const result = await serviceManager.isRunning();
      
      expect(result).to.deep.equal({ running: true, pid: 12345 });
      
      // 恢復原始函數
      psList.default.restore();
    });
  });
});
```

通過遵循這些指南，我們可以確保 BMAD MCP Plugin 是一個高品質、可維護且易於使用的工具。