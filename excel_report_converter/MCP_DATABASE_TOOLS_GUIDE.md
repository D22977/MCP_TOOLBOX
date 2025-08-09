# MCP資料庫工具使用指南

## 🔧 已安裝的MCP工具

### sqlite-server
- **描述**: SQLite資料庫操作工具
- **命令**: @modelcontextprotocol/server-sqlite
- **自動批准**: query, execute, analyze

### sql-analyzer
- **描述**: SQL結構分析工具
- **命令**: j4c0bs/mcp-server-sql-analyzer
- **自動批准**: analyze_schema, suggest_improvements

### database-server
- **描述**: 多資料庫連接工具 (SQLite, SQL Server, PostgreSQL)
- **命令**: executeautomation/mcp-database-server
- **自動批准**: connect, query, schema

### memory-server
- **描述**: 記憶體管理工具
- **命令**: @modelcontextprotocol/server-memory
- **自動批准**: store, retrieve, search

### data-analyzer
- **描述**: 資料分析工具
- **命令**: zcaceres/mcp-server-data
- **自動批准**: analyze, transform, validate

## 📋 使用方法

### 1. SQLite資料庫分析
```
使用 sqlite-server 工具:
- 查詢資料庫結構
- 執行SQL語句
- 分析資料品質
```

### 2. SQL結構分析
```
使用 sql-analyzer 工具:
- 分析資料庫架構
- 提供改進建議
- 檢測設計問題
```

### 3. 多資料庫管理
```
使用 database-server 工具:
- 連接不同類型的資料庫
- 統一的查詢介面
- 跨資料庫操作
```

### 4. 資料分析
```
使用 data-analyzer 工具:
- 資料品質分析
- 資料轉換
- 資料驗證
```

## 🎯 針對當前問題的使用建議

### 問題1: 資料庫結構設計不當
```
1. 使用 sql-analyzer 分析當前結構問題
2. 使用 sqlite-server 查詢資料分布
3. 根據分析結果重新設計結構
```

### 問題2: 營造vs監造資料混淆
```
1. 使用 data-analyzer 分析資料類型
2. 設計分離的資料表結構
3. 使用 database-server 執行資料遷移
```

### 問題3: 儲存格位置對應錯誤
```
1. 使用 sqlite-server 查詢位置對應關係
2. 分析B5→I7等位置問題
3. 建立正確的對應表
```

## 🚀 立即行動步驟

1. **重啟Kiro** - 載入新的MCP工具
2. **測試連接** - 確認工具可用性
3. **分析當前資料庫** - 使用sql-analyzer
4. **重新設計結構** - 基於分析結果
5. **實施改進** - 使用database-server執行

---
*配置檔案位置: .kiro/settings/mcp.json*
