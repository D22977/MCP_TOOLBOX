# Design Document

## Overview

Excel 報表轉換器是一個基於 MCP (Model Context Protocol) 架構的模組化系統，專門處理日、週、月報表的自動化轉換。系統採用微服務架構，透過 12 個專門的 MCP 工具提供完整的報表處理管道，從檔案識別、格式比對、動態調整到最終的報表生成。

核心設計理念是確保輸入與輸出資料的完整性，透過範本驅動的方式處理格式差異，並提供強大的上下文記憶功能。

## Architecture

### 系統架構圖

```mermaid
graph TB
    subgraph "Kiro Environment"
        UI[Kiro UI]
    end
    
    subgraph "MCP Layer"
        FS[filesystem MCP]
        DB[sqlite MCP]
        EP[excel-processor MCP]
        TM[template-manager MCP]
        FC[format-comparator MCP]
        CC[contract-calculator MCP]
        FT[field-transformer MCP]
        RG[report-generator MCP]
        GIT[git MCP]
        LOG[logging MCP]
        VAL[validation MCP]
        BP[batch-processor MCP]
    end
    
    subgraph "Core System"
        subgraph "Data Layer"
            SQLite[(SQLite Database)]
            Templates[Template Files]
            Reports[Report Files]
        end
        
        subgraph "Business Logic"
            Parser[Excel Parser]
            Comparator[Format Comparator]
            Calculator[Contract Calculator]
            Transformer[Field Transformer]
            Generator[Report Generator]
        end
        
        subgraph "Context Management"
            Memory[Context Memory]
            Session[Session Manager]
        end
    end
    
    UI --> FS
    UI --> DB
    UI --> EP
    UI --> TM
    UI --> FC
    UI --> CC
    UI --> FT
    UI --> RG
    UI --> GIT
    UI --> LOG
    UI --> VAL
    UI --> BP
    
    FS --> Templates
    FS --> Reports
    DB --> SQLite
    EP --> Parser
    TM --> Templates
    FC --> Comparator
    CC --> Calculator
    FT --> Transformer
    RG --> Generator
    LOG --> Memory
    VAL --> Session
```

### MCP 工具架構

每個 MCP 工具都是獨立的微服務，負責特定的功能領域：

1. **filesystem MCP**: 檔案系統操作的統一介面
2. **sqlite MCP**: 資料庫操作的專門工具
3. **excel-processor MCP**: Excel 檔案解析和處理
4. **template-manager MCP**: 範本生命週期管理
5. **format-comparator MCP**: 格式差異檢測引擎
6. **contract-calculator MCP**: 契約版本和金額計算邏輯
7. **field-transformer MCP**: 欄位轉換和映射處理
8. **report-generator MCP**: 基於範本的報表生成
9. **git MCP**: 版本控制整合
10. **logging MCP**: 統一日誌和錯誤處理
11. **validation MCP**: 資料完整性驗證
12. **batch-processor MCP**: 批次處理協調器

## Components and Interfaces

### 1. Filesystem MCP Interface

```python
class FilesystemMCP:
    """檔案系統操作 MCP 工具"""
    
    async def create_directory(self, path: str) -> bool:
        """建立目錄結構"""
        
    async def list_files(self, directory: str, pattern: str = None) -> List[str]:
        """列出符合條件的檔案"""
        
    async def move_file(self, source: str, destination: str) -> bool:
        """移動檔案"""
        
    async def calculate_hash(self, filepath: str) -> str:
        """計算檔案雜湊值"""
        
    async def check_duplicate(self, filepath: str) -> Optional[str]:
        """檢查重複檔案"""
```

### 2. SQLite MCP Interface

```python
class SQLiteMCP:
    """資料庫操作 MCP 工具"""
    
    async def initialize_database(self, db_path: str) -> bool:
        """初始化資料庫結構"""
        
    async def insert_report_data(self, data: ReportData) -> int:
        """插入報表資料"""
        
    async def query_reports(self, filters: QueryFilters) -> List[ReportData]:
        """查詢報表資料"""
        
    async def update_context(self, session_id: str, context: Dict) -> bool:
        """更新上下文資訊"""
        
    async def get_context(self, session_id: str) -> Optional[Dict]:
        """獲取上下文資訊"""
```

### 3. Excel Processor MCP Interface

```python
class ExcelProcessorMCP:
    """Excel 檔案處理 MCP 工具"""
    
    async def identify_report_type(self, filename: str) -> str:
        """識別報表類型"""
        
    async def parse_excel_file(self, filepath: str) -> ParsedExcelData:
        """解析 Excel 檔案"""
        
    async def extract_cell_styles(self, filepath: str) -> Dict[str, CellStyle]:
        """擷取儲存格樣式"""
        
    async def detect_key_fields(self, data: ParsedExcelData) -> Dict[str, str]:
        """檢測關鍵欄位位置"""
```

### 4. Template Manager MCP Interface

```python
class TemplateManagerMCP:
    """範本管理 MCP 工具"""
    
    async def register_template(self, template_path: str, report_type: str) -> int:
        """註冊新範本"""
        
    async def get_active_template(self, report_type: str) -> Optional[Template]:
        """獲取活躍範本"""
        
    async def parse_template_structure(self, template_id: int) -> TemplateStructure:
        """解析範本結構"""
        
    async def version_template(self, template_id: int) -> int:
        """建立範本版本"""
```

### 5. Format Comparator MCP Interface

```python
class FormatComparatorMCP:
    """格式比對 MCP 工具"""
    
    async def compare_with_template(self, data: ParsedExcelData, template: Template) -> ComparisonResult:
        """與範本比對"""
        
    async def detect_differences(self, input_structure: Dict, template_structure: Dict) -> List[Difference]:
        """檢測格式差異"""
        
    async def record_differences(self, differences: List[Difference]) -> bool:
        """記錄格式差異"""
        
    async def suggest_adjustments(self, differences: List[Difference]) -> List[Adjustment]:
        """建議調整方案"""
```

### 6. Contract Calculator MCP Interface

```python
class ContractCalculatorMCP:
    """契約計算 MCP 工具"""
    
    async def calculate_version(self, fill_date: str) -> Tuple[str, Decimal]:
        """計算契約版本和金額"""
        
    async def get_version_info(self, version: str) -> ContractVersion:
        """獲取版本詳細資訊"""
        
    async def validate_date_range(self, date: str) -> bool:
        """驗證日期範圍"""
        
    async def update_version_rules(self, rules: List[ContractRule]) -> bool:
        """更新版本規則"""
```

### 7. Field Transformer MCP Interface

```python
class FieldTransformerMCP:
    """欄位轉換 MCP 工具"""
    
    async def transform_fields(self, data: Dict, report_type: str) -> Dict:
        """執行欄位轉換"""
        
    async def get_transformation_rules(self, report_type: str) -> Dict[str, str]:
        """獲取轉換規則"""
        
    async def record_transformation(self, original: str, transformed: str, report_type: str) -> bool:
        """記錄轉換操作"""
        
    async def reverse_transformation(self, transformed_data: Dict, report_type: str) -> Dict:
        """反向轉換"""
```

### 8. Report Generator MCP Interface

```python
class ReportGeneratorMCP:
    """報表生成 MCP 工具"""
    
    async def generate_from_template(self, template_id: int, data: List[ReportData]) -> str:
        """基於範本生成報表"""
        
    async def fill_template_cells(self, template: Template, data: Dict) -> FilledTemplate:
        """填入範本儲存格"""
        
    async def preserve_formatting(self, output: FilledTemplate, original_styles: Dict) -> FilledTemplate:
        """保持格式"""
        
    async def export_to_file(self, filled_template: FilledTemplate, output_path: str) -> bool:
        """匯出到檔案"""
```

## Data Models

### 核心資料模型

```python
from dataclasses import dataclass
from typing import Dict, List, Optional, Any
from datetime import datetime
from decimal import Decimal

@dataclass
class ReportData:
    """報表資料模型"""
    id: Optional[int] = None
    source_file_name: str = ""
    original_file_name: str = ""
    report_type: str = ""
    sheet_name: str = ""
    sheet_index: int = 0
    imported_at: datetime = None
    report_date: Optional[str] = None
    fill_date: Optional[str] = None
    completion_date: Optional[str] = None
    actual_cost: Optional[Decimal] = None
    contract_version: str = ""
    contract_amount: Decimal = Decimal('0')
    template_id: Optional[int] = None
    format_matched: bool = False
    inserted_fields: str = ""  # JSON
    raw_data: str = ""  # JSON
    cell_data: str = ""  # JSON
    is_cover_sheet: bool = False
    file_hash: str = ""

@dataclass
class Template:
    """範本模型"""
    id: Optional[int] = None
    template_name: str = ""
    report_type: str = ""
    template_path: str = ""
    template_hash: str = ""
    created_at: datetime = None
    is_active: bool = True
    template_structure: str = ""  # JSON
    field_positions: str = ""  # JSON
    style_template: str = ""  # JSON

@dataclass
class FormatDifference:
    """格式差異模型"""
    id: Optional[int] = None
    source_file_id: int = 0
    template_id: int = 0
    difference_type: str = ""
    field_name: str = ""
    expected_position: str = ""
    actual_position: str = ""
    action_taken: str = ""
    created_at: datetime = None

@dataclass
class ContractVersion:
    """契約版本模型"""
    id: Optional[int] = None
    version_name: str = ""
    start_date: str = ""
    end_date: Optional[str] = None
    amount: Decimal = Decimal('0')
    description: str = ""
    created_at: datetime = None

@dataclass
class CellStyle:
    """儲存格樣式模型"""
    font_name: str = ""
    font_size: int = 11
    font_bold: bool = False
    font_italic: bool = False
    font_color: Optional[str] = None
    fill_color: Optional[str] = None
    fill_pattern: Optional[str] = None
    border_top: Optional[str] = None
    border_bottom: Optional[str] = None
    border_left: Optional[str] = None
    border_right: Optional[str] = None

@dataclass
class ContextMemory:
    """上下文記憶模型"""
    session_id: str = ""
    last_processed_files: List[str] = None
    last_query_filters: Dict[str, Any] = None
    processing_errors: List[str] = None
    template_preferences: Dict[str, int] = None
    field_mapping_cache: Dict[str, Dict[str, str]] = None
    updated_at: datetime = None
```

### 資料庫結構

```sql
-- 報表資料表
CREATE TABLE report_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_file_name TEXT NOT NULL,
    original_file_name TEXT NOT NULL,
    report_type TEXT NOT NULL,
    sheet_name TEXT NOT NULL,
    sheet_index INTEGER NOT NULL,
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    report_date DATE,
    fill_date DATE,
    completion_date DATE,
    actual_cost DECIMAL(15,2),
    contract_version TEXT,
    contract_amount DECIMAL(15,2),
    template_id INTEGER,
    format_matched BOOLEAN DEFAULT FALSE,
    inserted_fields TEXT,
    raw_data TEXT,
    cell_data TEXT,
    is_cover_sheet BOOLEAN DEFAULT FALSE,
    file_hash TEXT,
    FOREIGN KEY (template_id) REFERENCES report_templates(id)
);

-- 範本管理表
CREATE TABLE report_templates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    template_name TEXT NOT NULL,
    report_type TEXT NOT NULL,
    template_path TEXT NOT NULL,
    template_hash TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    template_structure TEXT,
    field_positions TEXT,
    style_template TEXT
);

-- 格式差異記錄表
CREATE TABLE format_differences (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_file_id INTEGER,
    template_id INTEGER,
    difference_type TEXT,
    field_name TEXT,
    expected_position TEXT,
    actual_position TEXT,
    action_taken TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (source_file_id) REFERENCES report_data(id),
    FOREIGN KEY (template_id) REFERENCES report_templates(id)
);

-- 契約版本表
CREATE TABLE contract_versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    version_name TEXT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    amount DECIMAL(15,2) NOT NULL,
    description TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 檔案管理表
CREATE TABLE file_management (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    original_name TEXT NOT NULL,
    stored_name TEXT NOT NULL,
    file_path TEXT NOT NULL,
    file_size INTEGER,
    file_hash TEXT UNIQUE,
    upload_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    duplicate_count INTEGER DEFAULT 0,
    status TEXT DEFAULT 'processed'
);

-- 上下文記憶表
CREATE TABLE context_memory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT UNIQUE NOT NULL,
    last_processed_files TEXT,
    last_query_filters TEXT,
    processing_errors TEXT,
    template_preferences TEXT,
    field_mapping_cache TEXT,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 索引
CREATE INDEX idx_report_type ON report_data(report_type);
CREATE INDEX idx_fill_date ON report_data(fill_date);
CREATE INDEX idx_file_hash ON report_data(file_hash);
CREATE INDEX idx_template_type ON report_templates(report_type, is_active);
CREATE INDEX idx_session_id ON context_memory(session_id);
```

## Error Handling

### 錯誤處理策略

系統採用分層錯誤處理機制，每個 MCP 工具都有專門的錯誤處理邏輯：

```python
class ExcelReportError(Exception):
    """基礎例外類別"""
    pass

class FileProcessingError(ExcelReportError):
    """檔案處理錯誤"""
    pass

class TemplateMatchingError(ExcelReportError):
    """範本匹配錯誤"""
    pass

class FormatComparisonError(ExcelReportError):
    """格式比對錯誤"""
    pass

class ContractCalculationError(ExcelReportError):
    """契約計算錯誤"""
    pass

class DatabaseOperationError(ExcelReportError):
    """資料庫操作錯誤"""
    pass

class MCPConnectionError(ExcelReportError):
    """MCP 連接錯誤"""
    pass
```

### 錯誤恢復機制

1. **自動重試**: 對於暫時性錯誤，系統會自動重試最多 3 次
2. **回滾機制**: 資料庫操作失敗時自動回滾到之前狀態
3. **上下文保存**: 錯誤發生時保存當前處理狀態
4. **錯誤記錄**: 所有錯誤都會記錄到 logging MCP 中
5. **用戶通知**: 透過 Kiro UI 提供友善的錯誤訊息

## Testing Strategy

### 測試架構

```python
# 單元測試結構
tests/
├── unit/
│   ├── test_filesystem_mcp.py
│   ├── test_sqlite_mcp.py
│   ├── test_excel_processor_mcp.py
│   ├── test_template_manager_mcp.py
│   ├── test_format_comparator_mcp.py
│   ├── test_contract_calculator_mcp.py
│   ├── test_field_transformer_mcp.py
│   ├── test_report_generator_mcp.py
│   ├── test_git_mcp.py
│   ├── test_logging_mcp.py
│   ├── test_validation_mcp.py
│   └── test_batch_processor_mcp.py
├── integration/
│   ├── test_end_to_end_processing.py
│   ├── test_mcp_communication.py
│   └── test_context_memory.py
├── fixtures/
│   ├── sample_daily_report.xlsx
│   ├── sample_weekly_report.xlsx
│   ├── sample_monthly_report.xlsx
│   └── templates/
└── conftest.py
```

### 測試策略

1. **單元測試**: 每個 MCP 工具都有完整的單元測試
2. **整合測試**: 測試 MCP 工具之間的協作
3. **端到端測試**: 完整的報表處理流程測試
4. **效能測試**: 大檔案和批次處理的效能測試
5. **錯誤測試**: 各種錯誤情況的處理測試

### 測試覆蓋率目標

- 單元測試覆蓋率: > 90%
- 整合測試覆蓋率: > 80%
- 關鍵路徑覆蓋率: 100%

## 設計決策和理由

### 1. MCP 微服務架構

**決策**: 採用 12 個專門的 MCP 工具而非單一工具
**理由**: 
- 模組化設計，易於維護和擴展
- 每個工具專注於特定功能領域
- 支援獨立部署和更新
- 提高系統的可測試性

### 2. 範本驅動設計

**決策**: 使用範本作為格式標準進行比對和生成
**理由**:
- 確保輸入輸出格式一致性
- 支援動態格式調整
- 便於管理多種報表格式
- 提供標準化的處理流程

### 3. 上下文記憶機制

**決策**: 實作會話級別的上下文記憶
**理由**:
- 提供連續性的使用者體驗
- 減少重複操作和配置
- 支援智能建議和錯誤恢復
- 提高系統的易用性

### 4. 強制 Python 規範

**決策**: 嚴格遵循 PEP 8 和 Python 最佳實踐
**理由**:
- 確保程式碼品質和可讀性
- 便於團隊協作和維護
- 支援自動化工具和 IDE 整合
- 提高系統的專業性和可靠性