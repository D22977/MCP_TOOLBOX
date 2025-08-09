# Excel 報表轉換器 - 任務分解

## Phase 1: 基礎架構建立

### Task 1.1: 專案結構初始化
**優先級**: 高
**預估時間**: 2小時
**負責模組**: 基礎架構

**任務描述**:
建立完整的專案目錄結構和基本配置檔案

**驗收標準**:
- [x] 建立專案目錄結構
- [x] 建立 requirements.txt 依賴清單
- [x] 建立基本配置檔案
- [x] 建立測試目錄結構

**實作細節**:
```
excel_report_converter/
├── src/
│   ├── __init__.py
│   ├── database/
│   ├── input_layer/
│   ├── business_logic/
│   └── cli/
├── tests/
├── data/
├── config/
└── requirements.txt
```

### Task 1.2: 資料庫結構建立
**優先級**: 高
**預估時間**: 3小時
**負責模組**: 資料庫層

**任務描述**:
建立完整的 SQLite 資料庫結構，包含所有必要的表格和索引

**驗收標準**:
- [x] 建立 report_data 主表
- [x] 建立 snapshot_log 格式快照表
- [x] 建立 file_management 檔案管理表
- [x] 建立 contract_versions 契約版本表
- [x] 建立必要的索引
- [x] 建立資料庫初始化腳本

**技術需求**:
- SQLite 3
- 支援 JSON 欄位儲存
- 外鍵約束設定

### Task 1.3: 基本資料模型建立
**優先級**: 高
**預估時間**: 2小時
**負責模組**: 資料庫層

**任務描述**:
建立 Python 資料模型類別，提供資料庫操作的 ORM 介面

**驗收標準**:
- [x] ReportData 模型類別
- [x] SnapshotLog 模型類別
- [x] FileManagement 模型類別
- [x] ContractVersion 模型類別
- [x] 基本 CRUD 操作方法
- [x] 資料驗證機制

## Phase 2: 範本管理系統

### Task 2.1: 範本管理器
**優先級**: 高
**預估時間**: 4小時
**負責模組**: 範本層

**任務描述**:
建立報表範本管理系統，支援日/週/月報表範本的載入、解析和管理

**驗收標準**:
- [x] 範本檔案載入功能
- [x] 範本結構解析（欄位位置、樣式）
- [x] 範本雜湊計算和版本控制
- [x] 範本資料庫儲存
- [x] 範本查詢和匹配介面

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
**負責模組**: 範本層

**任務描述**:
實作輸入檔案與範本的格式比對引擎，識別差異並記錄

**驗收標準**:
- [x] 欄位位置比對
- [x] 欄位名稱比對
- [x] 缺失欄位檢測
- [x] 額外欄位檢測
- [x] 位置變更檢測
- [x] 差異記錄儲存

**比對邏輯**:
```python
class FormatComparator:
    def compare_with_template(self, input_data: dict, template: dict) -> dict
    def detect_missing_fields(self, input_fields: list, template_fields: list) -> list
    def detect_extra_fields(self, input_fields: list, template_fields: list) -> list
    def detect_position_changes(self, input_positions: dict, template_positions: dict) -> list
```

## Phase 3: 檔案處理核心功能

### Task 3.1: 檔案類型識別器
**優先級**: 高
**預估時間**: 3小時
**負責模組**: 輸入層

**任務描述**:
實作檔案類型自動識別功能，根據檔名規則判斷報表類型

**驗收標準**:
- [x] 日報表識別（檔名包含 `_write.xlsx`）
- [x] 週報表識別（檔名包含「週」）
- [x] 月報表識別（檔名包含「月」）
- [x] 檔案雜湊計算
- [x] 重複檔案檢測
- [x] 檔案重新命名邏輯

**技術實作**:
```python
class FileTypeIdentifier:
    def identify_report_type(self, filename: str) -> str
    def calculate_file_hash(self, filepath: str) -> str
    def handle_duplicate_file(self, filename: str) -> str
```

### Task 2.2: Excel 檔案解析器
**優先級**: 高
**預估時間**: 4小時
**負責模組**: 輸入層

**任務描述**:
建立 Excel 檔案解析器，支援多工作表處理和完整資料擷取

**驗收標準**:
- [x] 支援 .xlsx/.xls 格式
- [x] 多工作表遍歷處理
- [x] 封面工作表跳過邏輯（週報表/月報表）
- [x] 完整儲存格資料擷取
- [x] 儲存格樣式資訊擷取
- [x] 欄位位置記錄

**技術需求**:
- openpyxl 套件
- xlrd 套件（舊版 .xls 支援）
- 樣式資訊完整保存

### Task 2.3: 格式快照生成器
**優先級**: 中
**預估時間**: 3小時
**負責模組**: 輸入層

**任務描述**:
建立格式快照功能，記錄完整的工作表結構和樣式資訊

**驗收標準**:
- [x] 完整欄位對應記錄
- [x] 儲存格樣式資訊記錄
- [x] 關鍵欄位位置識別
- [x] 工作表結構資訊
- [x] JSON 格式資料序列化

## Phase 3: 業務邏輯實作

### Task 3.1: 契約版本計算器
**優先級**: 高
**預估時間**: 2小時
**負責模組**: 業務邏輯層

**任務描述**:
實作契約版本自動判斷和金額計算邏輯

**驗收標準**:
- [x] 日期區間判斷邏輯
- [x] 契約版本自動匹配
- [x] 金額計算功能
- [x] 邊界條件處理

**契約版本規則**:
- V1: ～2024/03/26 → 259,250,000
- V2: 2024/03/27～2025/05/19 → 259,055,906  
- V3: 2025/05/20～ → 259,250,000

### Task 3.2: 資料處理管道
**優先級**: 高
**預估時間**: 4小時
**負責模組**: 業務邏輯層

**任務描述**:
建立完整的資料處理管道，整合檔案解析、資料轉換和儲存

**驗收標準**:
- [x] 檔案上傳處理流程
- [x] 多工作表資料整合
- [x] 關鍵欄位自動識別
- [x] 欄位轉換邏輯（週報表/月報表：「填報人員」→「工地負責人」）
- [x] 資料驗證機制
- [x] 錯誤處理和回滾
- [x] 處理進度追蹤

**欄位轉換規則**:
```python
FIELD_MAPPING = {
    'weekly': {
        '填報人員': '工地負責人'
    },
    'monthly': {
        '填報人員': '工地負責人'
    },
    'daily': {}  # 日報表不需要轉換
}
```

### Task 3.3: 欄位轉換處理器
**優先級**: 高
**預估時間**: 2小時
**負責模組**: 業務邏輯層

**任務描述**:
實作報表類型特定的欄位轉換邏輯，處理週報表和月報表的欄位名稱轉換

**驗收標準**:
- [x] 欄位轉換規則配置
- [x] 週報表「填報人員」→「工地負責人」轉換
- [x] 月報表「填報人員」→「工地負責人」轉換
- [x] 日報表欄位保持原樣
- [x] 轉換記錄追蹤
- [x] 可配置的轉換規則

**技術實作**:
```python
class FieldTransformer:
    def __init__(self):
        self.transformation_rules = {
            'weekly': {'填報人員': '工地負責人'},
            'monthly': {'填報人員': '工地負責人'},
            'daily': {}
        }
    
    def transform_fields(self, data: dict, report_type: str) -> dict
    def get_original_field_name(self, transformed_name: str, report_type: str) -> str
```

### Task 3.4: 重複檔案處理邏輯
**優先級**: 中
**預估時間**: 2小時
**負責模組**: 業務邏輯層

**任務描述**:
實作重複檔案的檢測和處理機制

**驗收標準**:
- [x] 檔案雜湊比對
- [x] 重複檔案重新命名
- [x] 版本號自動遞增
- [x] 重複記錄追蹤

## Phase 4: CLI 工具開發

### Task 4.1: 基本 CLI 框架
**優先級**: 中
**預估時間**: 3小時
**負責模組**: CLI 層

**任務描述**:
建立命令列介面框架，提供基本的檔案處理命令

**驗收標準**:
- [x] Click 框架整合
- [x] 基本命令結構
- [x] 檔案上傳命令
- [x] 批次處理命令
- [x] 查詢命令
- [x] 幫助文件

**命令結構**:
```bash
excel-converter upload <file_path>
excel-converter batch <directory>
excel-converter query --type daily --date 2024-01-01
excel-converter export --format csv --output report.csv
```

### Task 4.2: 進度顯示和日誌
**優先級**: 低
**預估時間**: 2小時
**負責模組**: CLI 層

**任務描述**:
實作處理進度顯示和詳細日誌記錄功能

**驗收標準**:
- [x] 進度條顯示
- [x] 處理狀態回饋
- [x] 錯誤訊息顯示
- [x] 日誌檔案記錄
- [x] 詳細模式支援

## Phase 5: 查詢和輸出功能

### Task 5.1: 資料查詢介面
**優先級**: 中
**預估時間**: 3小時
**負責模組**: 業務邏輯層

**任務描述**:
建立靈活的資料查詢介面，支援多種查詢條件

**驗收標準**:
- [x] 按報表類型查詢
- [x] 按日期範圍查詢
- [x] 按檔案來源查詢
- [x] 複合條件查詢
- [x] 分頁查詢支援
- [x] 排序功能

### Task 5.2: 資料輸出功能
**優先級**: 中
**預估時間**: 2小時
**負責模組**: 輸出層

**任務描述**:
實作多種格式的資料輸出功能

**驗收標準**:
- [x] CSV 格式輸出
- [x] JSON 格式輸出
- [x] Excel 格式輸出
- [x] 自訂欄位選擇
- [x] 格式化選項

## Phase 6: 測試和優化

### Task 6.1: 單元測試建立
**優先級**: 中
**預估時間**: 4小時
**負責模組**: 測試

**任務描述**:
建立完整的單元測試覆蓋，確保系統穩定性

**驗收標準**:
- [x] 檔案解析器測試
- [x] 資料庫操作測試
- [x] 業務邏輯測試
- [x] CLI 命令測試
- [x] 測試覆蓋率 > 80%

### Task 6.2: 整合測試和效能優化
**優先級**: 低
**預估時間**: 3小時
**負責模組**: 測試

**任務描述**:
進行整合測試和效能優化

**驗收標準**:
- [x] 端到端測試案例
- [x] 大檔案處理測試
- [x] 批次處理效能測試
- [x] 記憶體使用優化
- [x] 查詢效能優化

## Phase 7: 進階功能（後期）

### Task 7.1: PDF 輸出功能
**優先級**: 低
**預估時間**: 4小時
**負責模組**: 輸出層

**任務描述**:
實作 PDF 格式輸出功能（使用現有工具）

**驗收標準**:
- [x] 報表 PDF 生成
- [x] 格式保持
- [x] 批次 PDF 輸出
- [x] 自訂樣式支援

## 總計預估時間: 48小時
## 建議開發週期: 6-8週（每週6-8小時）

## 技術棧總結
- **語言**: Python 3.8+
- **資料庫**: SQLite 3
- **Excel處理**: openpyxl, xlrd
- **CLI框架**: Click
- **資料處理**: pandas
- **日期處理**: python-dateutil
- **測試框架**: pytest
- **PDF生成**: reportlab (後期)