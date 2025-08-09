# Excel 報表轉換器 - 完整任務分解

## Phase 1: 基礎架構建立

### Task 1.1: 專案結構初始化
**優先級**: 高
**預估時間**: 2小時
**負責模組**: 基礎架構

**任務描述**:
建立完整的專案目錄結構和基本配置檔案

**驗收標準**:
- [ ] 建立專案目錄結構
- [ ] 建立 requirements.txt 依賴清單
- [ ] 建立基本配置檔案
- [ ] 建立測試目錄結構

**實作細節**:
```
excel_report_converter/
├── src/
│   ├── __init__.py
│   ├── database/
│   ├── input_layer/
│   ├── template_engine/    # 新增範本引擎
│   ├── business_logic/
│   └── cli/
├── templates/              # 範本檔案目錄
│   ├── daily_template.xlsx
│   ├── weekly_template.xlsx
│   └── monthly_template.xlsx
├── tests/
├── data/
├── config/
└── requirements.txt
```

### Task 1.2: 資料庫結構建立
**優先級**: 高
**預估時間**: 4小時
**負責模組**: 資料庫層

**任務描述**:
建立完整的 SQLite 資料庫結構，包含範本管理和格式差異記錄

**驗收標準**:
- [ ] 建立 report_data 主表
- [ ] 建立 snapshot_log 格式快照表
- [ ] 建立 report_templates 範本管理表
- [ ] 建立 format_differences 格式差異表
- [ ] 建立 file_management 檔案管理表
- [ ] 建立 contract_versions 契約版本表
- [ ] 建立必要的索引和外鍵約束

### Task 1.3: 基本資料模型建立
**優先級**: 高
**預估時間**: 3小時
**負責模組**: 資料庫層

**任務描述**:
建立 Python 資料模型類別，包含範本管理相關模型

**驗收標準**:
- [ ] ReportData 模型類別
- [ ] SnapshotLog 模型類別
- [ ] ReportTemplate 模型類別
- [ ] FormatDifference 模型類別
- [ ] FileManagement 模型類別
- [ ] ContractVersion 模型類別
- [ ] 基本 CRUD 操作方法

## Phase 2: 範本管理系統

### Task 2.1: 範本管理器
**優先級**: 高
**預估時間**: 4小時
**負責模組**: 範本引擎

**任務描述**:
建立報表範本管理系統，支援日/週/月報表範本的載入、解析和管理

**驗收標準**:
- [ ] 範本檔案載入功能
- [ ] 範本結構解析（欄位位置、樣式）
- [ ] 範本雜湊計算和版本控制
- [ ] 範本資料庫儲存
- [ ] 範本查詢和匹配介面

**技術實作**:
```python
class TemplateManager:
    def load_template(self, template_path: str, report_type: str) -> dict
    def parse_template_structure(self, template_data: dict) -> dict
    def register_template(self, template_info: dict) -> int
    def find_matching_template(self, report_type: str) -> dict
```

### Task 2.2: 格式比對引擎
**優先級**: 高
**預估時間**: 5小時
**負責模組**: 範本引擎

**任務描述**:
實作輸入檔案與範本的格式比對引擎，識別差異並記錄

**驗收標準**:
- [ ] 欄位位置比對
- [ ] 欄位名稱比對
- [ ] 缺失欄位檢測
- [ ] 額外欄位檢測
- [ ] 位置變更檢測
- [ ] 差異記錄儲存

**比對邏輯**:
```python
class FormatComparator:
    def compare_with_template(self, input_data: dict, template: dict) -> dict
    def detect_missing_fields(self, input_fields: list, template_fields: list) -> list
    def detect_extra_fields(self, input_fields: list, template_fields: list) -> list
    def detect_position_changes(self, input_positions: dict, template_positions: dict) -> list
```

### Task 2.3: 動態插入處理器
**優先級**: 高
**預估時間**: 4小時
**負責模組**: 範本引擎

**任務描述**:
實作動態欄位插入功能，當輸入格式與範本不匹配時自動調整

**驗收標準**:
- [ ] 缺失欄位自動插入
- [ ] 額外欄位處理策略
- [ ] 位置調整邏輯
- [ ] 插入操作記錄
- [ ] 資料完整性保證

**技術實作**:
```python
class DynamicInserter:
    def insert_missing_fields(self, data: dict, missing_fields: list) -> dict
    def handle_extra_fields(self, data: dict, extra_fields: list) -> dict
    def adjust_field_positions(self, data: dict, position_map: dict) -> dict
    def record_insertion_actions(self, actions: list) -> None
```

## Phase 3: 檔案處理核心功能

### Task 3.1: 檔案類型識別器
**優先級**: 高
**預估時間**: 3小時
**負責模組**: 輸入層

**任務描述**:
實作檔案類型自動識別功能，根據檔名規則判斷報表類型

**驗收標準**:
- [ ] 日報表識別（檔名包含 `_write.xlsx`）
- [ ] 週報表識別（檔名包含「週」）
- [ ] 月報表識別（檔名包含「月」）
- [ ] 檔案雜湊計算
- [ ] 重複檔案檢測
- [ ] 檔案重新命名邏輯

### Task 3.2: Excel 檔案解析器
**優先級**: 高
**預估時間**: 4小時
**負責模組**: 輸入層

**任務描述**:
建立 Excel 檔案解析器，支援多工作表處理和完整資料擷取

**驗收標準**:
- [ ] 支援 .xlsx/.xls 格式
- [ ] 多工作表遍歷處理
- [ ] 封面工作表跳過邏輯（週報表/月報表）
- [ ] 完整儲存格資料擷取
- [ ] 儲存格樣式資訊擷取
- [ ] 欄位位置記錄

### Task 3.3: 格式快照生成器
**優先級**: 中
**預估時間**: 3小時
**負責模組**: 輸入層

**任務描述**:
建立格式快照功能，記錄完整的工作表結構和樣式資訊

**驗收標準**:
- [ ] 完整欄位對應記錄
- [ ] 儲存格樣式資訊記錄
- [ ] 關鍵欄位位置識別
- [ ] 工作表結構資訊
- [ ] JSON 格式資料序列化

## Phase 4: 業務邏輯實作

### Task 4.1: 契約版本計算器
**優先級**: 高
**預估時間**: 2小時
**負責模組**: 業務邏輯層

**任務描述**:
實作契約版本自動判斷和金額計算邏輯

**驗收標準**:
- [ ] 日期區間判斷邏輯
- [ ] 契約版本自動匹配
- [ ] 金額計算功能
- [ ] 邊界條件處理

**契約版本規則**:
- V1: ～2024/03/26 → 259,250,000
- V2: 2024/03/27～2025/05/19 → 259,055,906  
- V3: 2025/05/20～ → 259,250,000

### Task 4.2: 欄位轉換處理器
**優先級**: 高
**預估時間**: 2小時
**負責模組**: 業務邏輯層

**任務描述**:
實作報表類型特定的欄位轉換邏輯

**驗收標準**:
- [ ] 欄位轉換規則配置
- [ ] 週報表「填報人員」→「工地負責人」轉換
- [ ] 月報表「填報人員」→「工地負責人」轉換
- [ ] 日報表欄位保持原樣
- [ ] 轉換記錄追蹤

### Task 4.3: 整合資料處理管道
**優先級**: 高
**預估時間**: 5小時
**負責模組**: 業務邏輯層

**任務描述**:
建立完整的資料處理管道，整合範本匹配、格式比對、動態插入

**驗收標準**:
- [ ] 檔案上傳處理流程
- [ ] 範本匹配邏輯
- [ ] 格式差異處理
- [ ] 動態欄位插入
- [ ] 多工作表資料整合
- [ ] 關鍵欄位自動識別
- [ ] 資料驗證機制
- [ ] 錯誤處理和回滾

### Task 4.4: 重複檔案處理邏輯
**優先級**: 中
**預估時間**: 2小時
**負責模組**: 業務邏輯層

**任務描述**:
實作重複檔案的檢測和處理機制

**驗收標準**:
- [ ] 檔案雜湊比對
- [ ] 重複檔案重新命名
- [ ] 版本號自動遞增
- [ ] 重複記錄追蹤

## Phase 5: 輸出生成系統

### Task 5.1: 範本填入引擎
**優先級**: 高
**預估時間**: 4小時
**負責模組**: 輸出層

**任務描述**:
實作基於範本的報表生成功能，將資料庫資料填入範本

**驗收標準**:
- [ ] 範本載入和解析
- [ ] 資料庫資料查詢
- [ ] 資料填入範本邏輯
- [ ] 樣式保持功能
- [ ] 多工作表支援
- [ ] 輸出檔案生成

**技術實作**:
```python
class TemplateRenderer:
    def load_template(self, template_id: int) -> dict
    def fill_template_with_data(self, template: dict, data: list) -> dict
    def preserve_formatting(self, output: dict, original_styles: dict) -> dict
    def generate_output_file(self, filled_template: dict, output_path: str) -> str
```

### Task 5.2: 資料查詢介面
**優先級**: 中
**預估時間**: 3小時
**負責模組**: 業務邏輯層

**任務描述**:
建立靈活的資料查詢介面，支援多種查詢條件

**驗收標準**:
- [ ] 按報表類型查詢
- [ ] 按日期範圍查詢
- [ ] 按檔案來源查詢
- [ ] 複合條件查詢
- [ ] 分頁查詢支援
- [ ] 排序功能

### Task 5.3: 多格式輸出功能
**優先級**: 中
**預估時間**: 3小時
**負責模組**: 輸出層

**任務描述**:
實作多種格式的資料輸出功能

**驗收標準**:
- [ ] Excel 格式輸出（基於範本）
- [ ] CSV 格式輸出
- [ ] JSON 格式輸出
- [ ] 自訂欄位選擇
- [ ] 格式化選項

## Phase 6: CLI 工具開發

### Task 6.1: 基本 CLI 框架
**優先級**: 中
**預估時間**: 3小時
**負責模組**: CLI 層

**任務描述**:
建立命令列介面框架，提供基本的檔案處理命令

**驗收標準**:
- [ ] Click 框架整合
- [ ] 基本命令結構
- [ ] 範本管理命令
- [ ] 檔案上傳命令
- [ ] 批次處理命令
- [ ] 查詢命令
- [ ] 輸出生成命令

**命令結構**:
```bash
excel-converter template register <template_path> --type daily
excel-converter upload <file_path>
excel-converter batch <directory>
excel-converter query --type daily --date 2024-01-01
excel-converter generate --template daily --output report.xlsx
```

### Task 6.2: 進度顯示和日誌
**優先級**: 低
**預估時間**: 2小時
**負責模組**: CLI 層

**任務描述**:
實作處理進度顯示和詳細日誌記錄功能

**驗收標準**:
- [ ] 進度條顯示
- [ ] 處理狀態回饋
- [ ] 錯誤訊息顯示
- [ ] 日誌檔案記錄
- [ ] 詳細模式支援

## Phase 7: 測試和優化

### Task 7.1: 單元測試建立
**優先級**: 中
**預估時間**: 5小時
**負責模組**: 測試

**任務描述**:
建立完整的單元測試覆蓋，包含範本匹配系統測試

**驗收標準**:
- [ ] 範本管理器測試
- [ ] 格式比對引擎測試
- [ ] 動態插入處理器測試
- [ ] 檔案解析器測試
- [ ] 資料庫操作測試
- [ ] 業務邏輯測試
- [ ] CLI 命令測試
- [ ] 測試覆蓋率 > 80%

### Task 7.2: 整合測試和效能優化
**優先級**: 低
**預估時間**: 4小時
**負責模組**: 測試

**任務描述**:
進行整合測試和效能優化，特別關注範本匹配效能

**驗收標準**:
- [ ] 端到端測試案例
- [ ] 範本匹配效能測試
- [ ] 大檔案處理測試
- [ ] 批次處理效能測試
- [ ] 記憶體使用優化
- [ ] 查詢效能優化

## Phase 8: 進階功能（後期）

### Task 8.1: PDF 輸出功能
**優先級**: 低
**預估時間**: 4小時
**負責模組**: 輸出層

**任務描述**:
實作 PDF 格式輸出功能

**驗收標準**:
- [ ] 報表 PDF 生成
- [ ] 格式保持
- [ ] 批次 PDF 輸出
- [ ] 自訂樣式支援

## 總計預估時間: 62小時
## 建議開發週期: 8-10週（每週6-8小時）

## 核心創新功能總結

### 🎯 範本匹配系統
- **智能格式比對**：自動比較輸入檔案與標準範本
- **動態欄位插入**：當格式不匹配時自動調整
- **完整差異記錄**：追蹤所有格式變更和插入操作
- **資料完整性保證**：確保輸入輸出資料量一致

### 📊 資料處理流程
1. **檔案上傳** → **類型識別** → **範本匹配**
2. **格式比對** → **差異檢測** → **動態插入**
3. **資料擷取** → **欄位轉換** → **資料庫儲存**
4. **查詢資料** → **範本填入** → **報表生成**

### 🔧 技術棧總結
- **語言**: Python 3.8+
- **資料庫**: SQLite 3
- **Excel處理**: openpyxl, xlrd
- **CLI框架**: Click
- **資料處理**: pandas
- **日期處理**: python-dateutil
- **測試框架**: pytest
- **PDF生成**: reportlab (後期)

## 關鍵特色
✅ **範本驅動**：基於標準範本進行資料處理
✅ **格式自適應**：自動處理格式差異
✅ **完整追蹤**：記錄所有處理過程
✅ **資料一致性**：保證輸入輸出資料完整性
✅ **多報表支援**：統一處理日/週/月報表