# Excel Report Converter 專案

## 🏛️ 專案憲法 (給下一個 Kiro 的指引)

### 📋 專案概述
監造報表與營造報表處理系統，實現Excel檔案解析、資料庫儲存、差異比對等功能。

### 🎯 當前專案狀態
- **階段**: 驗證與優化階段
- **最後更新**: 2024年8月4日
- **核心成就**: SupervisionReportProcessorV2 完美成功，處理50個檔案，產生207個記錄

### 📚 重要檔案位置

#### 🔧 核心工具
- `src/supervision_report_processor_v2.py` - 主要處理器 (V2版本，已完成)
- `src/database/database_manager.py` - 資料庫管理器
- `src/input_layer/enhanced_excel_parser.py` - Excel解析器

#### 📊 檢查工具
- `check_weekly_monthly_data.py` - 週報月報資料檢查
- `validate_duplicate_records.py` - 重複記錄驗證
- `check_a_xlsx.py` - 單檔檢查工具

#### 📋 專案文件
- `PROJECT_TOOLS_INVENTORY.md` - 完整工具清單 ⭐ **必讀**
- `README.md` - 本檔案 (專案憲法)

### 🏛️ 開發憲法條款

#### 第一條：不破壞原則
- ❌ 不能亂改別人的程式碼
- ✅ 要先理解再修改
- ✅ 保持向後相容性

#### 第二條：測試驅動原則
- ✅ 先測試再實作
- ✅ 每個功能都要有驗證機制
- ✅ 漸進式改進，小步快跑

#### 第三條：資料完整性原則
- ✅ 不能遺失任何資料
- ✅ 所有操作都要能追蹤來源
- ✅ 重複資料檢查機制

#### 第四條：MCP工具優先原則
- ✅ 多使用MCP協助開發
- ✅ 記錄重要進展到記憶系統
- ✅ 優先使用現有工具而非重新造輪子

### 🎯 當前已知問題

#### 1. 重複記錄問題 ⚠️ **待解決**
- **問題**: 發現73筆記錄但只有30個唯一檔案
- **原因**: 重複讀取驗證的結果
- **影響**: 資料庫有重複記錄
- **驗證工具**: `validate_duplicate_records.py`

#### 2. 日期歸類問題
- **問題**: 多個檔案被歸類到同一日期
- **例子**: 2024-03-11有18筆週報記錄
- **需要**: 改進日期提取邏輯

### 📊 專案數據摘要

#### 處理成果
- ✅ 總檔案: 50個 (100%成功)
- ✅ 總記錄: 207個 (包含重複)
- ✅ 日報: 177個
- ✅ 週報: 57個 (實際30個唯一檔案)
- ✅ 月報: 16個

#### 資料庫狀態
- 主表: `supervision_reports`
- 記錄數: 73筆週報月報記錄
- 唯一檔案: 30個
- 重複記錄: 29個相同雜湊值

### 🚀 下一步建議行動

#### 優先級1: 清理重複記錄
```bash
# 使用驗證工具檢查
python validate_duplicate_records.py

# 建議建立清理工具
# 需要新建: clean_duplicate_records.py
```

#### 優先級2: 改進處理器
- 強化 `_is_record_exists` 方法
- 優化日期提取邏輯
- 基於檔案雜湊值避免重複處理

#### 優先級3: 差異比對系統
- 完善 `ReportComparisonSystem`
- 建立營造報表資料
- 實現真正的監造vs營造比對

### 🔍 快速診斷指令

```bash
# 檢查專案狀態
python check_weekly_monthly_data.py

# 驗證重複記錄
python validate_duplicate_records.py

# 檢查單一檔案
python check_a_xlsx.py [檔案路徑]

# 執行主處理器
python src/supervision_report_processor_v2.py
```

### 📝 給下一個 Kiro 的話

1. **先讀 `PROJECT_TOOLS_INVENTORY.md`** - 了解所有可用工具
2. **執行 `validate_duplicate_records.py`** - 了解當前資料狀況
3. **遵守開發憲法** - 不要重新造輪子，使用現有工具
4. **記錄進展** - 更新這個 README.md 和工具清單
5. **優先解決重複記錄問題** - 這是當前最重要的技術債務

### 🧠 MCP記憶系統狀態
- ✅ 已記錄V2處理器成功
- ✅ 已記錄207個記錄處理成果
- ✅ 已記錄重複記錄問題發現
- 💾 本地記憶存儲: `MCP_Toolbox/data/local_memory.json`

---
**專案維護者**: Kiro AI Assistant  
**最後更新**: 2024年8月4日  
**專案狀態**: 🟡 驗證階段 (有已知問題待解決)  
**下次重點**: 清理重複記錄，改進處理器邏輯