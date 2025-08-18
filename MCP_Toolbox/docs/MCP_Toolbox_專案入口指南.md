# MCP Toolbox 專案入口指南

## 📋 專案概覽

**MCP_Toolbox** 是一個通用的 Model Context Protocol (MCP) 工具集合，提供跨專案的基礎設施和支援工具。本指南旨在幫助新使用者快速了解專案結構和入門方式。

## 🗺️ 專案地圖

### 核心目錄結構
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
├── services/                      # 服務
│   └── tool_search_api/           # 工具搜尋 API 服務
├── docs/                          # 文件
│   ├── MCP_Toolbox_軟體架構.md    # 軟體架構文件
│   ├── 工具清單.md                # 工具清單
│   └── MCP_記憶管理模式說明.md     # 記憶管理說明
├── launch_portable_mcp_suite.py   # 主啟動器
└── test_toolbox.py               # 測試框架
```

## 🚀 快速開始

### 1. 啟動工具箱
```bash
# 使用主啟動器列出所有可用服務
python launch_portable_mcp_suite.py list

# 啟動特定服務 (例如工具搜尋 API)
python launch_portable_mcp_suite.py start tool_21
```

### 2. 使用記憶系統
```python
from MCP_Toolbox.core.unified_memory_startup import unified_memory_startup

# 啟動統一記憶系統
startup_system = unified_memory_startup()

# 添加記憶
startup_system.memory_system.add_memory("重要資訊", metadata={'type': 'user_preference'})
```

### 3. 使用 Excel 支援工具
```python
from MCP_Toolbox.tools.excel_validation_manager import ExcelValidationManager
from MCP_Toolbox.tools.template_detector import TemplateDetector
from MCP_Toolbox.tools.real_data_analyzer import RealDataAnalyzer

# Excel 驗證管理
validator = ExcelValidationManager()

# 範本檢測
detector = TemplateDetector()

# 真實資料分析
analyzer = RealDataAnalyzer()
```

## 🧪 測試與驗證

### 執行完整測試
```bash
python test_toolbox.py
```

### 單獨測試組件
```bash
# 測試記憶系統
python -c "from MCP_Toolbox.systems.mcp_memory_system import MCPMemorySystem; memory = MCPMemorySystem(); print('Memory system initialized:', memory.memory_enabled)"

# 測試檔案生命週期管理器
python -c "from MCP_Toolbox.systems.mcp_file_lifecycle_manager import MCPFileLifecycleManager; manager = MCPFileLifecycleManager(); print('File manager initialized')"
```

## 📚 關鍵文件

### 核心文件
1. [README.md](../README.md) - 專案主頁
2. [MCP_Toolbox_軟體架構.md](MCP_Toolbox_軟體架構.md) - 軟體架構詳細說明
3. [工具清單.md](工具清單.md) - 所有工具的詳細列表
4. [MCP_記憶管理模式說明.md](MCP_記憶管理模式說明.md) - 記憶管理系統詳細說明

### 配置文件
1. [toolbox_config.json](../config/toolbox_config.json) - 工具箱配置
2. [memory_constitution.json](../config/memory_constitution.json) - 記憶憲法
3. [project_tools_registry.json](../data/project_tools_registry.json) - 工具註冊表

## 🔧 開發指南

### 新增工具
1. 在 `tools/` 目錄創建工具實現
2. 更新 [project_tools_registry.json](../data/project_tools_registry.json)
3. 在 [工具清單.md](工具清單.md) 中添加說明
4. 通過 [test_toolbox.py](../test_toolbox.py) 驗證

### 記憶系統使用
1. 遵循記憶憲法規則
2. 使用統一啟動系統初始化
3. 記錄重要操作到記憶系統
4. 定期檢查記憶統計

## 📈 專案狀態

### 當前版本
- **版本**: 2.3.0
- **狀態**: Integrating core services
- **工具總數**: 26 個

### 主要專案
1. **excel_report_converter** - Excel 報表轉換器 (16 個工具)
2. **community_tools** - 社區工具 (5 個工具)
3. **mcp_toolbox_core** - 工具箱核心 (2 個工具)
4. **bmad_integration** - BMAD 整合 (3 個工具)

## 🤝 貢獻指南

### 貢獻步驟
1. 遵循記憶憲法規則
2. 新工具必須註冊到工具註冊表
3. 更新相關文件
4. 記錄到記憶系統
5. 通過測試驗證

### 編碼規範
- 使用 Python 3.8+
- 遵循 PEP 8 代碼風格
- 提供完整的 docstring
- 包含單元測試

---
**維護者**: MCP 工具箱團隊  
**最後更新**: 2025-08-18