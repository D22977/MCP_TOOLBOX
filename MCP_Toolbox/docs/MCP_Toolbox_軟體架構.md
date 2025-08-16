# MCP_Toolbox 軟體架構文件

## 📋 專案概述

**MCP_Toolbox** 是一個通用的 Model Context Protocol (MCP) 工具集合，提供跨專案的基礎設施和支援工具。

### 🎯 專案目標
- 提供通用的 MCP 記憶管理系統
- 支援其他專案的開發需求
- 建立標準化的工具開發框架
- 實現 AI 記憶憲法和治理機制

### 🔗 服務對象
- **excel_report_converter**: 提供 Excel 處理相關的專用工具
- **其他 MCP 專案**: 提供通用基礎設施
- **AI 開發流程**: 提供記憶管理和工具註冊服務

## 🏗️ 系統架構

```
MCP_Toolbox/
├── core/                           # 核心系統
│   ├── unified_memory_startup.py   # 統一記憶啟動系統
│   ├── auto_memory_loader.py       # 自動記憶載入器
│   ├── enhanced_mcp_manager.py     # 增強 MCP 管理器
│   └── mcp_toolbox_manager.py      # 工具箱管理器
├── systems/                        # 系統服務
│   ├── mcp_memory_system.py        # MCP 記憶管理系統
│   └── mcp_file_lifecycle_manager.py # 檔案生命週期管理
├── tools/                          # 工具集合
│   ├── [通用工具]
│   │   ├── organize_data_files.py  # 資料檔案整理
│   │   ├── create_realistic_test_files.py # 測試檔案生成
│   │   └── working_mcp_server.py   # MCP 伺服器工具
│   └── [Excel 專案支援工具]
│       ├── excel_validation_manager.py # Excel 驗證管理
│       ├── real_data_analyzer.py   # 真實資料分析
│       ├── real_file_validator.py  # 真實檔案驗證
│       ├── snapshot_analyzer.py    # 快照分析器
│       └── template_detector.py    # 範本檢測器
├── config/                         # 配置檔案
│   ├── toolbox_config.json        # 工具箱配置
│   └── memory_constitution.json   # 記憶憲法
├── data/                          # 資料存儲
│   ├── local_memory.json         # 本地記憶存儲
│   ├── project_tools_registry.json # 專案工具註冊表
│   └── ai_memory_briefing.md      # AI 記憶簡報
└── docs/                          # 文件
    ├── MCP_記憶管理模式說明.md     # 記憶管理說明
    └── reports/                   # 報告目錄
```

## 🔧 核心組件

### 1. 記憶管理系統
- **MCPMemorySystem**: 核心記憶管理類
- **支援提供者**: Mem0 (主要) + 本地存儲 (備用)
- **記憶類型**: 用戶偏好、AI承諾、工具註冊、任務記憶等
- **功能**: CRUD操作、智能搜尋、專案關聯

### 2. 統一啟動系統
- **UnifiedMemoryStartup**: 統一記憶啟動管理
- **記憶憲法執行**: 強制工具使用規則
- **工具註冊管理**: 專案工具關聯式記憶
- **任務記憶管理**: 任務生命週期追蹤

### 3. Excel 專案支援工具
- **excel_validation_manager.py**: 為 excel_report_converter 提供驗證服務
- **real_data_analyzer.py**: 分析真實營造報表資料
- **template_detector.py**: 檢測範本與快照模式
- **snapshot_analyzer.py**: 深度分析快照檔案

## 📊 記憶憲法規則

### 規則 2.1: 強制使用 MCP 工具箱
- 開發過程中必須使用 MCP 工具箱
- 系統自動檢查和執行

### 規則 2.2: 工具記憶登記制
- 創建的工具必須登記在記憶中
- 以專案方式進行關聯式記憶
- 詳細記錄工具資訊和元數據

### 規則 2.3: 工具重複檢查
- 創建工具前先搜尋現有工具
- 避免重複開發
- 提供現有工具建議

### 規則 2.4: 記憶任務清單
- 記憶系統等於 task.md list
- 完成後與人類確認後刪除
- 任務狀態追蹤和生命週期管理

## 🔌 API 介面

### 記憶管理 API
```python
# 基本記憶操作
memory.add_memory(content, user_id, metadata)
memory.search_memories(query, user_id, limit)
memory.get_all_memories(user_id)
memory.update_memory(memory_id, content)
memory.delete_memory(memory_id)

# 專業記憶操作
memory.add_mcp_operation_memory(operation, result)
memory.add_excel_processing_memory(file_path, result)
```

### 工具管理 API
```python
# 工具檢查和註冊
startup_system.check_existing_tools(description, category)
startup_system.register_new_tool(tool_info, project_name)

# 任務記憶管理
task_id = startup_system.create_task_memory(description, project_name)
startup_system.complete_task_memory(task_id, notes)
```

## 🚀 使用方式

### 啟動系統
```bash
# 載入統一記憶系統
python load_memory.py
```

### 在其他專案中使用
```python
# 導入 MCP 工具箱
sys.path.append('MCP_Toolbox')
from MCP_Toolbox.core.unified_memory_startup import unified_memory_startup
from MCP_Toolbox.tools.excel_validation_manager import ExcelValidationManager

# 初始化系統
startup_system = unified_memory_startup()

# 使用 Excel 支援工具
validator = ExcelValidationManager()
```

## 📈 擴展性設計

### 新工具添加流程
1. 檢查現有工具 (憲法規則 2.3)
2. 創建工具實現
3. 註冊到工具註冊表 (憲法規則 2.2)
4. 記錄到記憶系統
5. 更新文件

### 新專案支援
1. 在 `tools/` 目錄創建專案特定工具
2. 更新工具註冊表
3. 建立專案關聯記憶
4. 提供 API 介面

## 🔒 安全和隱私

### 資料保護
- 敏感資訊不存儲在記憶中
- 適當的用戶隔離機制
- 定期備份重要記憶

### 系統限制
- 記憶搜尋結果數量限制
- 本地存儲性能考量
- 錯誤處理和降級機制

## 📝 維護和監控

### 記憶系統健康檢查
- 記憶統計監控
- 提供者狀態檢查
- 自動降級機制

### 工具註冊表管理
- 定期清理過期工具
- 工具使用統計
- 專案關聯維護

---

**版本**: 1.0.0  
**更新日期**: 2025-02-08  
**維護者**: MCP 工具箱團隊