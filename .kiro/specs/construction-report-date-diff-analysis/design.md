# Design Document

## Overview

監造報表日期差異分析系統是一個基於資料庫的分析工具，專門用於比對相同日期的監造和營造報表，識別範本差異並將詳細結果儲存到資料庫中。系統整合 MCP_Toolbox 的現有工具，提供完整的資料讀取、比對、分析和儲存功能。

## Architecture

### System Components（擴展現有 excel_report_converter）

```
監造報表差異分析系統（基於現有系統）
├── 現有 excel_report_converter 系統
│   ├── 營造報表處理 (已存在)
│   ├── 資料庫管理 (DatabaseManager)
│   └── 範本引擎 (Template Engine)
├── 新增監造報表處理層
│   ├── 監造檔案掃描器 (Supervision File Scanner)
│   ├── 監造 Excel 解析器 (Supervision Excel Parser)
│   └── 監造資料標準化器 (Supervision Data Normalizer)
├── 擴展資料庫層
│   ├── 監造報表表 (supervision_reports)
│   ├── 差異分析表 (supervision_construction_diff)
│   ├── 監造範本分類表 (supervision_template_classifications)
│   └── 日期差異統計表 (date_diff_statistics)
├── 新增差異分析引擎
│   ├── 日期匹配器 (Date Matcher)
│   ├── 監造營造比對器 (Supervision-Construction Comparator)
│   └── 差異計算器 (Difference Calculator)
└── 擴展報告生成器
    ├── 差異查詢介面 (Diff Query Interface)
    ├── 統計分析器 (Statistical Analyzer)
    └── 視覺化工具 (Visualization Tools)
```

### Integration with Existing Systems

```
系統整合架構
├── excel_report_converter (現有系統)
│   ├── DatabaseManager → 擴展支援監造報表
│   ├── ExcelParser → 重用解析邏輯
│   ├── TemplateManager → 擴展監造範本
│   └── ReportData Model → 新增監造模型
├── MCP_Toolbox 整合
│   ├── template_detector.py → 監造範本識別
│   ├── real_data_analyzer.py → 監造資料分析
│   ├── excel_validation_manager.py → 檔案驗證
│   └── mcp_memory_system.py → 分析結果記憶
└── 新增監造差異分析模組
    ├── SupervisionReportProcessor
    ├── DateDiffAnalyzer
    └── SupervisionConstructionComparator
```

## Components and Interfaces

### 1. 資料讀取層 (Data Ingestion Layer)

#### FileScanner
```python
class FileScanner:
    def scan_directory(self, directory_path: str) -> List[FileInfo]:
        """掃描目錄並提取檔案資訊"""
        
    def extract_date_from_filename(self, filename: str) -> Optional[datetime]:
        """從檔案名稱提取日期資訊"""
        
    def categorize_file_type(self, filename: str) -> str:
        """分類檔案類型（監造/營造）"""
```

#### ExcelParser
```python
class ExcelParser:
    def parse_excel_to_database(self, file_path: str) -> Dict[str, Any]:
        """解析 Excel 檔案並準備資料庫插入資料"""
        
    def extract_structure_info(self, file_path: str) -> StructureInfo:
        """提取檔案結構資訊"""
        
    def normalize_data_format(self, raw_data: Dict) -> Dict:
        """標準化資料格式"""
```

### 2. 資料庫層 (Database Layer)

#### 資料庫結構設計（擴展現有 excel_report_converter 資料庫）

```sql
-- 監造報表專用表（新增到現有資料庫）
CREATE TABLE supervision_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    report_date DATE NOT NULL,
    file_size INTEGER,
    sheet_count INTEGER,
    total_cells INTEGER,
    structure_hash VARCHAR(64),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    -- 監造報表特有欄位
    supervision_type VARCHAR(50), -- '日報', '週報', '月報'
    project_phase VARCHAR(100),
    supervisor_name VARCHAR(100),
    construction_progress DECIMAL(5,2),
    quality_rating INTEGER, -- 1-5 品質評分
    -- 關聯到現有營造報表
    related_construction_report_id INTEGER,
    FOREIGN KEY (related_construction_report_id) REFERENCES report_data(id),
    INDEX idx_supervision_report_date (report_date),
    INDEX idx_supervision_type (supervision_type),
    INDEX idx_structure_hash (structure_hash)
);

-- 監造與營造報表差異分析表（新增）
CREATE TABLE supervision_construction_diff (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    target_date DATE NOT NULL, -- 被比對的報表日期
    supervision_report_id INTEGER,
    construction_report_id INTEGER,
    diff_type VARCHAR(50), -- 'structure', 'content', 'format', 'data'
    diff_severity INTEGER, -- 1-10 嚴重程度
    diff_details TEXT, -- JSON 格式的詳細差異
    similarity_score DECIMAL(5,4), -- 相似度分數 0-1
    -- 差異分類
    structure_changes TEXT, -- JSON: 結構變化
    field_differences TEXT, -- JSON: 欄位差異
    data_inconsistencies TEXT, -- JSON: 資料不一致
    FOREIGN KEY (supervision_report_id) REFERENCES supervision_reports(id),
    FOREIGN KEY (construction_report_id) REFERENCES report_data(id),
    INDEX idx_target_date (target_date),
    INDEX idx_diff_type (diff_type)
);

-- 監造報表範本分類表（新增）
CREATE TABLE supervision_template_classifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    template_name VARCHAR(255) NOT NULL,
    template_hash VARCHAR(64) UNIQUE,
    supervision_type VARCHAR(50), -- '日報', '週報', '月報'
    structure_pattern TEXT, -- JSON 格式
    representative_report_id INTEGER,
    similar_reports_count INTEGER DEFAULT 1,
    first_seen_date DATE,
    last_seen_date DATE,
    -- 與營造範本的關聯
    related_construction_template_id INTEGER,
    FOREIGN KEY (representative_report_id) REFERENCES supervision_reports(id),
    FOREIGN KEY (related_construction_template_id) REFERENCES report_templates(id)
);

-- 日期差異統計表（新增）
CREATE TABLE date_diff_statistics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_date DATE NOT NULL,
    supervision_reports_count INTEGER DEFAULT 0,
    construction_reports_count INTEGER DEFAULT 0,
    total_comparisons INTEGER DEFAULT 0,
    significant_diffs INTEGER DEFAULT 0,
    new_templates_found INTEGER DEFAULT 0,
    avg_similarity_score DECIMAL(5,4),
    -- 按類型統計
    daily_report_diffs INTEGER DEFAULT 0,
    weekly_report_diffs INTEGER DEFAULT 0,
    monthly_report_diffs INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_analysis_date (analysis_date)
);
```

### 3. 差異分析引擎 (Diff Analysis Engine)

#### DateMatcher
```python
class DateMatcher:
    def find_same_date_reports(self, target_date: date) -> List[ReportRecord]:
        """查找相同日期的所有報表記錄"""
        
    def group_by_date_and_type(self, reports: List[ReportRecord]) -> Dict[date, Dict[str, List[ReportRecord]]]:
        """按日期和類型分組報表"""
```

#### StructureComparator
```python
class StructureComparator:
    def compare_structures(self, report1: ReportRecord, report2: ReportRecord) -> StructureDiff:
        """比較兩個報表的結構差異"""
        
    def calculate_similarity_score(self, diff: StructureDiff) -> float:
        """計算相似度分數"""
        
    def classify_diff_severity(self, diff: StructureDiff) -> int:
        """分類差異嚴重程度"""
```

#### DifferenceCalculator
```python
class DifferenceCalculator:
    def analyze_field_differences(self, struct1: Dict, struct2: Dict) -> List[FieldDiff]:
        """分析欄位級別的差異"""
        
    def detect_format_changes(self, report1: ReportRecord, report2: ReportRecord) -> List[FormatChange]:
        """檢測格式變化"""
        
    def generate_diff_summary(self, all_diffs: List[Diff]) -> DiffSummary:
        """生成差異摘要"""
```

## Data Models

### Core Data Models

```python
@dataclass
class ReportRecord:
    id: int
    filename: str
    file_path: str
    report_date: date
    report_type: str  # '監造' or '營造'
    structure_hash: str
    sheet_count: int
    total_cells: int
    created_at: datetime

@dataclass
class StructureDiff:
    report_id_1: int
    report_id_2: int
    diff_type: str
    added_sheets: List[str]
    removed_sheets: List[str]
    modified_sheets: List[SheetDiff]
    similarity_score: float
    severity: int

@dataclass
class SheetDiff:
    sheet_name: str
    added_columns: List[str]
    removed_columns: List[str]
    modified_columns: List[ColumnDiff]
    row_count_change: int

@dataclass
class ColumnDiff:
    column_name: str
    old_type: str
    new_type: str
    position_change: int
```

## Error Handling

### Error Categories

1. **檔案讀取錯誤**
   - 檔案損壞或無法開啟
   - 不支援的檔案格式
   - 權限不足

2. **資料庫錯誤**
   - 連接失敗
   - 插入/更新失敗
   - 查詢超時

3. **分析錯誤**
   - 日期解析失敗
   - 結構比對異常
   - 記憶體不足

### Error Handling Strategy

```python
class ErrorHandler:
    def handle_file_error(self, error: FileError, file_path: str):
        """處理檔案相關錯誤"""
        # 記錄錯誤到資料庫
        # 發送通知
        # 跳過問題檔案繼續處理
        
    def handle_database_error(self, error: DatabaseError, operation: str):
        """處理資料庫錯誤"""
        # 重試機制
        # 事務回滾
        # 錯誤記錄
        
    def handle_analysis_error(self, error: AnalysisError, context: Dict):
        """處理分析錯誤"""
        # 降級處理
        # 部分結果保存
        # 錯誤報告生成
```

## Testing Strategy

### Unit Testing
- 各個組件的獨立測試
- 資料庫操作的模擬測試
- 差異算法的準確性測試

### Integration Testing
- MCP_Toolbox 整合測試
- 端到端資料流測試
- 資料庫一致性測試

### Performance Testing
- 大量檔案處理性能測試
- 資料庫查詢優化測試
- 記憶體使用監控

### Test Data
- 使用真實的監造報表樣本
- 創建已知差異的測試案例
- 邊界條件測試資料

## Performance Considerations

### Database Optimization
- 適當的索引策略
- 查詢優化
- 分區表設計（按日期分區）

### Memory Management
- 大檔案的流式處理
- 批次處理機制
- 記憶體使用監控

### Scalability
- 支援並行處理
- 分散式分析能力
- 水平擴展設計

---

**設計版本**: 1.0.0  
**設計日期**: 2025-02-08  
**設計者**: 監造報表分析團隊