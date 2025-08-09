# 資料驗證系統設計文件

## 系統概覽
資料驗證系統整合到現有的監造營造處理流程中，作為資料品質保證的前置步驟。系統基於"一百分進一百分出"原則，確保後續的範本生成和轉換處理都建立在正確的資料基礎上。

## 與現有系統的整合
```
原有流程: Excel → 資料庫 → 範本生成 → 轉換處理
新增流程: Excel → 驗證系統 → 資料庫 → 動態範本 → 填入資料 → 快照動態處理
```

### 整合點
1. **前置驗證**: 在`SupervisionReportProcessorV2`之前進行驗證
2. **範本增強**: 與`TemplateAnalyzer`結合生成動態範本
3. **轉換驗證**: 與`TemplateBasedConverter`結合驗證轉換結果
4. **快照處理**: 增強快照系統支援動態處理非標準資料

## 架構設計

### 整合架構
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Excel 檔案    │───▶│  1.驗證系統     │───▶│  一百分複製本   │
│  (監造/營造)    │    │  (100%準確性)   │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                       │
                                ▼                       ▼
                    ┌─────────────────┐    ┌─────────────────┐
                    │  2.動態範本生成 │    │  3.範本填入資料 │
                    │ (TemplateAnalyzer)│    │ (TemplateFiller) │
                    └─────────────────┘    └─────────────────┘
                                │                       │
                                ▼                       ▼
                    ┌─────────────────┐    ┌─────────────────┐
                    │  4.快照動態處理 │    │  最終輸出檔案   │
                    │  (非標準資料)   │    │                 │
                    └─────────────────┘    └─────────────────┘
```

### 核心組件

#### 1. DataValidationEngine (資料驗證引擎)
**職責**: 整合到現有流程，確保100%準確性
```python
class DataValidationEngine:
    def __init__(self):
        # 整合現有組件
        self.supervision_processor = SupervisionReportProcessorV2()
        self.template_analyzer = TemplateAnalyzer()
        self.excel_rebuilder = ExcelRebuilder()
        self.snapshot_validator = SnapshotValidator()
        self.comparison_engine = ComparisonEngine()
    
    def validate_and_process(self, excel_path: str) -> ValidationResult
    def create_perfect_copy(self, excel_path: str) -> str  # 一百分複製本
    def generate_dynamic_template(self, validated_data: dict) -> str  # 動態範本
    def fill_template_with_data(self, template_path: str, data: dict) -> str  # 填入資料
```

#### 2. ExcelRebuilder (Excel重建器)
**職責**: 從資料庫資料重建Excel檔案
```python
class ExcelRebuilder:
    def rebuild_from_database(self, record_id: int, output_path: str) -> str
    def rebuild_supervision_report(self, supervision_data: dict) -> str
    def rebuild_construction_report(self, construction_data: dict) -> str
    def preserve_formatting(self, original_path: str, rebuilt_path: str) -> None
```

#### 3. ComparisonEngine (比對引擎)
**職責**: 逐格比對原始檔案與重建檔案
```python
class ComparisonEngine:
    def compare_excel_files(self, original: str, rebuilt: str) -> ComparisonResult
    def compare_cell_by_cell(self, sheet1: DataFrame, sheet2: DataFrame) -> List[CellDifference]
    def compare_formatting(self, original: str, rebuilt: str) -> List[FormatDifference]
    def generate_difference_report(self, differences: List) -> DifferenceReport
```

#### 4. DynamicSnapshotProcessor (動態快照處理器)
**職責**: 處理非標準快照資料，動態適應不同格式
```python
class DynamicSnapshotProcessor:
    def process_non_standard_snapshot(self, snapshot_data: dict) -> ProcessedSnapshot
    def adapt_to_format_variations(self, snapshot: dict) -> StandardizedSnapshot
    def validate_supervision_construction_pair(self, date: str) -> CrossValidationResult
    def handle_anomaly_snapshots(self, anomaly_snapshots: List[dict]) -> List[ProcessedSnapshot]
    def generate_dynamic_validation_rules(self, snapshot_patterns: List[dict]) -> ValidationRules
```

## 資料模型

### ValidationResult
```python
@dataclass
class ValidationResult:
    file_path: str
    success: bool
    accuracy_score: float  # 0.0 - 1.0
    total_cells: int
    different_cells: int
    differences: List[CellDifference]
    formatting_issues: List[FormatDifference]
    snapshot_validation: Optional[SnapshotComparison]
    processing_time: float
    error_message: Optional[str]
```

### CellDifference
```python
@dataclass
class CellDifference:
    sheet_name: str
    row: int
    column: int
    original_value: Any
    rebuilt_value: Any
    difference_type: str  # 'content', 'format', 'type'
    severity: str  # 'critical', 'major', 'minor'
```

### SnapshotComparison
```python
@dataclass
class SnapshotComparison:
    date: str
    supervision_file: str
    construction_file: str
    matching_fields: List[str]
    different_fields: List[FieldDifference]
    consistency_score: float
    validation_status: str  # 'passed', 'failed', 'warning'
```

## 驗證流程設計

### 主要驗證流程
```mermaid
graph TD
    A[讀取Excel檔案] --> B[解析並儲存到資料庫]
    B --> C[從資料庫重建Excel]
    C --> D[逐格比對原始vs重建]
    D --> E[檢查快照資料]
    E --> F[生成驗證報告]
    
    G[批量處理] --> H[處理檔案清單]
    H --> I[並行驗證]
    I --> J[彙總結果]
    J --> K[生成統計報告]
```

### 四步驟整合流程

#### 步驟1: 製作一百分複製本
**問題發現**: 現有系統未完整讀取Excel資料
- Excel檔案: 29個工作表，15,680個儲存格
- 資料庫記錄: 僅約900 bytes，明顯不完整

**解決方案**:
1. **完整資料讀取**: 修改`SupervisionReportProcessorV2`讀取所有工作表的所有儲存格
2. **格式資訊保存**: 儲存儲存格格式、合併資訊、樣式等
3. **結構化儲存**: 建立新的資料庫結構支援完整資料
4. **重建驗證**: 從資料庫重建Excel檔案並逐格比對
5. **迭代修正**: 直到達到100%一致性為止

**新增資料庫結構**:
```sql
-- 完整儲存格資料表
CREATE TABLE complete_cell_data (
    id INTEGER PRIMARY KEY,
    file_name TEXT,
    sheet_name TEXT,
    row_index INTEGER,
    column_index INTEGER,
    cell_value TEXT,
    cell_format TEXT,
    cell_style TEXT,
    is_merged BOOLEAN,
    merge_range TEXT
);

-- 工作表結構資訊
CREATE TABLE sheet_structure (
    id INTEGER PRIMARY KEY,
    file_name TEXT,
    sheet_name TEXT,
    total_rows INTEGER,
    total_columns INTEGER,
    used_range TEXT,
    sheet_properties TEXT
);
```

#### 步驟2: 生成動態範本
1. 基於驗證過的資料，使用`TemplateAnalyzer`分析結構
2. 識別固定內容和動態欄位
3. 生成可重複使用的動態範本
4. 範本包含完整的格式和結構資訊
5. 驗證範本能正確重現原始檔案

#### 步驟3: 範本填入資料
1. 使用動態範本作為基礎
2. 從資料庫讀取要填入的資料
3. 使用`TemplateFiller`將資料填入範本
4. 保持所有格式和結構完整性
5. 生成最終的輸出檔案

#### 步驟4: 快照動態處理
1. 使用`DynamicSnapshotProcessor`處理非標準快照
2. 動態適應不同的快照格式變化
3. 建立監造營造報表的對應關係
4. 處理異常快照資料
5. 生成統一的驗證結果

## 錯誤處理策略

### 錯誤分類
1. **Critical**: 資料完全無法重建
2. **Major**: 重要欄位內容不一致
3. **Minor**: 格式或非關鍵內容差異

### 錯誤恢復機制
1. **自動修復**: 對於已知的格式問題
2. **建議修復**: 提供具體的修復步驟
3. **人工介入**: 標記需要人工檢查的項目

## 性能優化

### 並行處理
- 使用多執行緒處理多個檔案
- 資料庫操作使用連接池
- 大檔案分段處理

### 記憶體管理
- 分批載入大型Excel檔案
- 及時釋放不需要的資料
- 使用生成器處理大量資料

### 快取機制
- 快取範本分析結果
- 快取常用的資料庫查詢
- 快取檔案元資料

## 測試策略

### 單元測試
- 每個組件的獨立測試
- 模擬資料的邊界測試
- 錯誤情況的處理測試

### 整合測試
- 完整驗證流程測試
- 資料庫整合測試
- 快照驗證測試

### 驗收測試
- 使用真實的監造營造報表
- 驗證準確率達到99.5%
- 性能基準測試

## 部署和維護

### 配置管理
- 驗證參數可配置
- 資料庫連接設定
- 檔案路徑配置

### 監控和日誌
- 詳細的驗證日誌
- 性能監控指標
- 錯誤追蹤和報警

### 維護工具
- 資料庫清理工具
- 驗證結果歸檔
- 系統健康檢查