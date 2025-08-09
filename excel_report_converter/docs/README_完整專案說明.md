# Excel 報表轉換器 - 完整專案說明

## 📁 專案結構

```
C:\dev\excel_report_converter\
├── 📋 核心系統
│   ├── enhanced_mcp_excel_system.py          # 主要 MCP 系統
│   ├── test_enhanced_system.py               # 系統測試腳本
│   ├── excel_report_converter_spec.md        # 系統規格文件
│   ├── validate_duplicate_records.py         # 🆕 重複記錄驗證工具
│   ├── check_weekly_monthly_data.py          # 🆕 週報月報資料檢查
│   └── context7_cli.py                       # 🆕 Context7 CLI 工具
│
├── 🔧 源碼模組 (src/)
│   ├── input_layer/                          # 輸入層
│   │   ├── enhanced_excel_parser.py          # 增強 Excel 解析器
│   │   ├── file_identifier.py                # 檔案識別器
│   │   └── format_snapshot.py                # 格式快照
│   ├── template_engine/                      # 範本引擎
│   │   ├── adaptive_table_inserter.py        # 🆕 自適應表格插入器
│   │   ├── format_comparator.py              # 格式比較器
│   │   ├── dynamic_inserter.py               # 動態插入器
│   │   └── template_manager.py               # 範本管理器
│   ├── business_logic/                       # 業務邏輯
│   │   └── output_processor.py               # 🆕 輸出處理器
│   ├── mcp_integration/                      # 🆕 MCP 整合層
│   │   ├── context7_service.py               # Context7 服務包裝器
│   │   └── __init__.py                       # 模組初始化
│   └── database/                             # 資料庫層
│       ├── database_manager.py               # 資料庫管理器
│       └── models.py                         # 資料模型
│
├── 🛠️ MCP 工具集 (mcp_tools/)
│   ├── mcp_cloud_deployment_system.py        # MCP 雲端部署
│   ├── mcp_connection_handler.py             # MCP 連接處理
│   ├── mcp_integrated_excel_system.py        # MCP Excel 整合
│   ├── mcp_monitoring_system.py              # MCP 監控系統
│   ├── mcp_performance_optimizer.py          # MCP 性能優化
│   ├── mcp_powered_excel_processor.py        # MCP Excel 處理器
│   ├── excel_report_converter_mcp.py         # MCP 報表轉換器
│   ├── minimal_mcp_test.py                   # 最小 MCP 測試
│   ├── temperature_converter_mcp.py          # 溫度轉換器範例
│   ├── test_mcp_connection.py                # MCP 連接測試
│   ├── working_mcp_server.py                 # 工作中的 MCP 伺服器
│   ├── requirements_mcp.txt                  # MCP 依賴清單
│   ├── install_mcp.md                        # MCP 安裝說明
│   └── sqlite_mcp_server.db                  # SQLite MCP 伺服器
│
├── ⚙️ 配置檔案 (mcp_configs/)
│   └── mcp_config.json                       # MCP 主配置
│
├── 🖥️ 伺服器 (mcp_servers/)
│   └── working_mcp_server.py                 # 工作伺服器
│
├── 🗃️ 資料庫 (databases/)
│   ├── mcp_system.db                         # MCP 系統資料庫
│   ├── mcp_system.db.bak                     # 資料庫備份
│   └── mcp_system.db.bak.20250801            # 歷史備份
│
├── 📚 舊版檔案 (legacy_files/)
│   ├── excel_report_converter_mcp_old.py     # 舊版 MCP 轉換器
│   ├── excel_reports.db                      # 舊版資料庫
│   ├── kiro_native_excel_processor.py        # Kiro 原生處理器
│   └── 其他舊版檔案...
│
├── 🔄 臨時檔案 (temp_files/)
│   ├── tmp_rovodev_enhanced_mcp_toolbox_v3.py
│   ├── tmp_rovodev_mcp_excel_converter.py
│   └── 其他臨時檔案...
│
├── 📊 範本檔案 (templates/)
│   ├── daily_template.xlsx                   # 日報範本
│   ├── weekly_template.xlsx                  # 週報範本
│   └── monthly_template.xlsx                 # 月報範本
│
├── 📁 測試資料 (data/)
│   └── test_daily_write.xlsx                 # 測試用日報
│
├── 🏗️ 大量測試檔案 (file_convert/)
│   └── 營造日周月報表/                        # 真實營造報表檔案
│       ├── 日報表/                           # 按月份分類的日報
│       ├── 週報/                             # 按月份分類的週報
│       ├── 月報/                             # 按月份分類的月報
│       └── 監造報表/                         # 監造相關報表
│
└── 🧪 測試檔案 (tests/)
    ├── test_complete_flow.py                 # 完整流程測試
    ├── test_enhanced_parser.py               # 解析器測試
    ├── test_mcp_complete.py                  # MCP 完整測試
    └── test_template_system.py               # 範本系統測試
```

## 🎯 核心功能

### 1. 自適應表格插入系統
- **檔案**: `src/template_engine/adaptive_table_inserter.py`
- **功能**: 當輸出資料與範本格式不同時，自動調整範本並插入表格
- **特色**: 
  - 智能格式差異分析
  - 動態欄位插入
  - 表格位置自動調整
  - 樣式保持

### 2. 完整輸出處理流程
- **檔案**: `src/business_logic/output_processor.py`
- **功能**: 處理從資料庫到最終 Excel 檔案的完整流程
- **特色**:
  - 格式匹配檢測
  - 智能範本選擇
  - 自動摘要計算
  - 錯誤處理和日誌

### 3. 增強版 MCP 系統
- **檔案**: `enhanced_mcp_excel_system.py`
- **功能**: 提供 5 個專業 MCP 工具
- **工具清單**:
  1. `process_excel_with_adaptation` - 完整處理流程
  2. `analyze_format_differences` - 格式差異分析
  3. `insert_adaptive_table` - 自適應表格插入
  4. `get_database_report_data` - 資料庫資料獲取
  5. `validate_template_compatibility` - 範本相容性驗證

## 🚀 快速開始

### 1. 測試系統功能
```bash
cd C:\dev\excel_report_converter
python test_enhanced_system.py
```

### 2. 啟動 MCP 服務
```bash
python enhanced_mcp_excel_system.py
```

### 3. 使用 MCP 工具處理檔案
```json
{
  "tool": "process_excel_with_adaptation",
  "arguments": {
    "file_path": "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
    "template_type": "daily",
    "output_path": "output/processed_report.xlsx"
  }
}
```

## 🔧 關鍵技術特色

### 自適應格式處理
- **問題**: 輸出資料與範本格式不匹配
- **解決**: 自動分析差異並調整範本
- **實現**: `AdaptiveTableInserter` 類別

### 智能表格插入
- **問題**: 需要在範本中插入動態表格
- **解決**: 根據原檔案結構智能插入
- **實現**: `_insert_data_tables` 方法

### MCP 工具箱整合
- **問題**: 需要標準化的工具介面
- **解決**: 完整的 MCP 協議支援
- **實現**: 5 個專業工具涵蓋所有場景

## 📊 測試資料

專案包含大量真實的營造報表檔案：
- **日報表**: 110.12 ~ 113.02 (26個月份)
- **週報表**: 2021.12 ~ 113.02 (完整週報記錄)
- **月報表**: 110.12 ~ 113.02 (完整月報記錄)
- **監造報表**: 專業監造相關報表

## 🎯 下一個 AI 接手指南

### 重要檔案優先級
1. **最高優先級**:
   - `enhanced_mcp_excel_system.py` - 主系統
   - `src/template_engine/adaptive_table_inserter.py` - 核心功能
   - `src/business_logic/output_processor.py` - 處理流程

2. **高優先級**:
   - `test_enhanced_system.py` - 測試腳本
   - `src/input_layer/enhanced_excel_parser.py` - 解析器
   - `src/database/database_manager.py` - 資料庫

3. **中優先級**:
   - `mcp_tools/` 目錄下的工具
   - `templates/` 目錄下的範本
   - 配置和測試檔案

### 常見任務
1. **新增報表類型**: 修改 `output_processor.py` 中的類型判斷
2. **調整適應規則**: 修改 `adaptive_table_inserter.py` 中的規則
3. **新增 MCP 工具**: 在 `enhanced_mcp_excel_system.py` 中註冊
4. **測試功能**: 執行 `test_enhanced_system.py`

## 📝 更新日誌

### 2024-08-04 (重複記錄問題發現 + MCP工具箱修正 + Context7整合)
- 🔍 發現SupervisionReportProcessorV2重複記錄問題
- 📊 驗證結果：73筆記錄但只有30個唯一檔案
- 🛠️ 建立驗證工具：`validate_duplicate_records.py`
- ⚠️ 確認問題：多次處理相同檔案導致重複記錄
- 🔧 **MCP工具箱路徑問題修正**：昨天AI改成Python套件導致導入失效
- ✅ **解決方案**：改用 `UnifiedMemoryStartup` 統一記憶系統
- 🆕 **Context7 MCP整合**：新增upstash/context7代碼文檔服務
- ✅ **Context7功能**：完成服務配置、包裝器類別、CLI工具
- 🎯 待解決：需要清理重複記錄並改進處理器邏輯

### 2024-08-02
- ✅ 創建自適應表格插入器
- ✅ 完善輸出處理流程
- ✅ 整合增強版 MCP 系統
- ✅ 整理所有相關檔案到專案目錄
- ✅ 創建完整測試腳本
- ✅ 建立清晰的專案結構

## ⚠️ 當前已知問題 (2024-08-04)

### 重複記錄問題 🔴 高優先級
- **問題描述**: SupervisionReportProcessorV2產生重複記錄
- **具體數據**: 73筆記錄但只有30個唯一檔案
- **影響範圍**: 週報月報資料表有29個重複雜湊值
- **驗證工具**: `validate_duplicate_records.py`
- **根本原因**: 多次處理相同檔案，日期歸類邏輯問題

### 建議解決方案
1. **立即行動**: 執行 `python validate_duplicate_records.py` 了解現狀
2. **清理重複**: 建立清理工具基於檔案雜湊值去重
3. **改進邏輯**: 強化 `_is_record_exists` 重複檢查機制
4. **優化日期**: 改進日期提取邏輯避免錯誤歸類

## 🤝 協作說明

這個專案已經完全整理，所有相關檔案都在 `C:\dev\excel_report_converter` 目錄內。下一個 AI 可以直接：

1. **優先處理重複記錄問題** - 執行 `validate_duplicate_records.py`
2. 查看 `README_完整專案說明.md` 了解整體架構
3. 執行 `test_enhanced_system.py` 驗證功能
4. 查看 `enhanced_mcp_excel_system.py` 了解主要功能
5. 根據需求修改對應模組

⚠️ **重要提醒**: 請先解決重複記錄問題再進行其他開發工作。

所有檔案都有清楚的分類和說明，方便維護和擴展。