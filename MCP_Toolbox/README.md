# MCP Toolbox v1.0.0

## 🎯 專案目標

**通用 Model Context Protocol (MCP) 工具集合，提供跨專案的基礎設施和支援工具**

- 提供通用的 MCP 記憶管理系統
- 支援其他專案的開發需求（特別是 excel_report_converter）
- 建立標準化的工具開發框架
- 實現 AI 記憶憲法和治理機制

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
    ├── MCP_Toolbox_軟體架構.md    # 軟體架構文件
    ├── 工具清單.md                # 工具清單
    └── MCP_記憶管理模式說明.md     # 記憶管理說明
```

## 🚀 安裝和設置

```bash
# 安裝依賴
pip install -r requirements.txt

# 啟動統一記憶系統
python load_memory.py
```

## 🔧 主要功能

### 記憶管理系統
```python
from MCP_Toolbox.systems.mcp_memory_system import get_mcp_memory_system

memory = get_mcp_memory_system()
memory.add_memory("重要資訊", metadata={'type': 'user_preference'})
```

### 統一啟動系統
```python
from MCP_Toolbox.core.unified_memory_startup import unified_memory_startup

startup_system = unified_memory_startup()
startup_system.check_existing_tools("工具描述", "類別")
```

### Excel 專案支援工具
```python
# Excel 驗證管理
from MCP_Toolbox.tools.excel_validation_manager import ExcelValidationManager
validator = ExcelValidationManager()

# 範本檢測
from MCP_Toolbox.tools.template_detector import TemplateDetector
detector = TemplateDetector()

# 真實資料分析
from MCP_Toolbox.tools.real_data_analyzer import RealDataAnalyzer
analyzer = RealDataAnalyzer()
```

## 🛠️ 工具清單

### 通用工具
- `organize_data_files.py` - 資料檔案整理
- `create_realistic_test_files.py` - 測試檔案生成
- `working_mcp_server.py` - MCP 伺服器工具

### Excel 專案支援工具
- `excel_validation_manager.py` - Excel 驗證管理
- `real_data_analyzer.py` - 真實資料分析
- `template_detector.py` - 範本檢測器
- `snapshot_analyzer.py` - 快照分析器
- `real_file_validator.py` - 真實檔案驗證

## 📊 記憶憲法規則

1. **規則 2.1**: 強制使用 MCP 工具箱
2. **規則 2.2**: 工具記憶登記制
3. **規則 2.3**: 工具重複檢查
4. **規則 2.4**: 記憶任務清單

## 🔗 服務專案

### excel_report_converter
MCP_Toolbox 為 excel_report_converter 專案提供專用的 Excel 處理工具：

```python
# 在 excel_report_converter 中使用
sys.path.append('MCP_Toolbox')
from MCP_Toolbox.tools.excel_validation_manager import ExcelValidationManager
```

## ⚙️ 配置

配置檔案位於 `config/` 目錄：
- `toolbox_config.json` - 主要工具箱配置
- `memory_constitution.json` - 記憶憲法規則

## 🧪 測試

```bash
# 執行工具箱測試
python test_toolbox.py

# 測試記憶系統
python load_memory.py

# 測試範本檢測器
python MCP_Toolbox/tools/template_detector.py "資料目錄路徑"
```

## 📚 文件

- [軟體架構文件](docs/MCP_Toolbox_軟體架構.md)
- [工具清單](docs/工具清單.md)
- [記憶管理模式說明](docs/MCP_記憶管理模式說明.md)

## 🤝 貢獻

1. 遵循記憶憲法規則
2. 新工具必須註冊到工具註冊表
3. 更新相關文件
4. 記錄到記憶系統

## 📄 授權

MIT License

---

**版本**: 1.0.0  
**維護者**: MCP 工具箱團隊