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
- **BMAD API Service**: 提供 LLM 整合、工具註冊和記憶管理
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
├── services/                       # 獨立的服務
│   └── tool_search_api/            # 工具搜索 API 服務
│       ├── main.py                 # FastAPI 應用入口
│       ├── search_logic.py         # 關鍵字搜索邏輯
│       ├── agent_host.py           # LLM Agent 主機
│       └── tool_adapter.py         # 工具適配器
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

### 4. 工具搜索 API 服務
- **FastAPI 服務**: 提供 `/search` (關鍵字) 和 `/intelligent-search` (LLM) 端點。
- **AgentHost**: 整合 Google LLM (Gemini) 和 `langgraph-bigtool`，實現語義搜索和智能工具調用。
- **工具適配器**: 將 `project_tools_registry.json` 中的工具定義轉換為可執行的 `StructuredTool` 物件。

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

### 工具搜索 API (外部 HTTP 服務)
```bash
# 關鍵字搜索
GET /search?q=<query>

# 智能語義搜索 (LLM 驅動)
GET /intelligent-search?q=<query>

# 獲取工具數量
GET /tools/count
```

## 🚀 使用方式

### 啟動系統
```bash
# 啟動工具搜索 API 服務 (推薦方式)
cd services/tool_search_api
pip install -r requirements.txt
uvicorn main:app --reload

# 載入統一記憶系統 (供 Python 應用內部調用)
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

# 使用工具箱管理器加載其他工具
from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager
toolbox = MCPToolboxManager()
excel_parser = toolbox.load_tool_instance('excel_parser')
```

### 作為 MCP 服務被調用
其他 MCP 兼容的客戶端（如 Qwen CLI, Gemini CLI, BMAD API Service）可以通過 HTTP 請求與 `Tool Search API` 交互：
```bash
# 搜索工具
curl "http://localhost:8000/search?q=excel"

# 智能搜索工具
curl "http://localhost:8000/intelligent-search?q=如何處理 Excel 文件？"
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

## 📚 文件

### 主要文件
- [README (此文件)](README.md)
- [軟體架構文件](MCP_Toolbox_軟體架構.md)
- [記憶管理模式說明](MCP_記憶管理模式說明.md)
- [與 BMAD 整合指南](integration_with_bmad.md)
- [RFC](rfc_mcp_toolbox.md)

### 報告文件
- [專案進度報告](reports/)
- [AI 記憶簡報](ai_memory_briefing.md)

---
**版本**: 1.0.0  
**更新日期**: 2025-08-17  
**維護者**: MCP 工具箱團隊