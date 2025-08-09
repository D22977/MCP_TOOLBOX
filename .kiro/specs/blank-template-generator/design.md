# Design Document

## Overview

空白範本生成器是一個專門用於創建標準化Excel報表範本的系統。它基於已驗證的正常範本（2023.11.09~12 和 2023.10.28-29,31）提取結構資訊，生成六種類型的空白範本，為營造→監造轉換提供標準化基礎。

## Architecture

### System Architecture

```mermaid
graph TB
    A[正常範本檔案] --> B[範本分析器]
    B --> C[結構提取器]
    C --> D[範本標準化器]
    D --> E[空白範本生成器]
    E --> F[範本驗證器]
    F --> G[六種空白範本]
    
    H[MCP工具] --> B
    I[資料庫] --> C
    J[配置檔案] --> D
```

### Component Interaction

1. **範本分析器** 讀取正常範本檔案，使用MCP工具進行智能分析
2. **結構提取器** 從資料庫中獲取範本結構資訊，提取關鍵特徵
3. **範本標準化器** 基於配置檔案統一範本格式和結構
4. **空白範本生成器** 創建六種類型的空白範本
5. **範本驗證器** 確保生成的範本符合品質標準

## Components and Interfaces

### BlankTemplateGenerator Class

```python
class BlankTemplateGenerator:
    def __init__(self, db_path: str, config_path: str)
    def analyze_normal_templates(self, template_dates: List[str]) -> Dict[str, Any]
    def extract_template_structure(self, template_data: Dict) -> TemplateStructure
    def generate_blank_templates(self, structure: TemplateStructure) -> Dict[str, str]
    def validate_templates(self, templates: Dict[str, str]) -> ValidationResult
    def save_templates(self, templates: Dict[str, str], output_dir: str) -> bool
```

### TemplateAnalyzer Class

```python
class TemplateAnalyzer:
    def __init__(self, mcp_service: Context7Service)
    def analyze_template_file(self, file_path: str) -> TemplateAnalysis
    def extract_structure_info(self, workbook: pd.ExcelFile) -> StructureInfo
    def identify_key_fields(self, sheet_data: pd.DataFrame) -> List[KeyField]
    def compare_templates(self, templates: List[TemplateAnalysis]) -> ComparisonResult
```

### TemplateStructure Data Model

```python
@dataclass
class TemplateStructure:
    template_type: str  # 監造日報、營造日報等
    dimensions: Tuple[int, int]  # (rows, columns)
    key_fields: List[KeyField]
    formatting: FormattingInfo
    validation_rules: List[ValidationRule]
```

### KeyField Data Model

```python
@dataclass
class KeyField:
    name: str
    position: Tuple[int, int]  # (row, column)
    data_type: str
    is_required: bool
    default_value: Optional[str]
```

## Data Models

### Template Configuration

```json
{
  "template_types": {
    "監造日報": {
      "dimensions": [34, 10],
      "source_templates": ["2023-11-09", "2023-11-10", "2023-11-11", "2023-11-12"],
      "key_fields": [
        {"name": "公共工程監造報表", "position": [1, 1], "type": "title"},
        {"name": "工程名稱", "position": [3, 2], "type": "text"},
        {"name": "填報日期", "position": [5, 8], "type": "date"}
      ]
    },
    "營造日報": {
      "dimensions": [54, 10],
      "source_templates": ["2023-10-28", "2023-10-29", "2023-10-31"],
      "key_fields": [
        {"name": "建築物施工日誌", "position": [1, 1], "type": "title"},
        {"name": "工程名稱", "position": [3, 2], "type": "text"},
        {"name": "填報日期", "position": [5, 8], "type": "date"}
      ]
    }
  }
}
```

### Template Generation Process

1. **分析階段**：讀取正常範本，提取結構和格式資訊
2. **標準化階段**：統一不同範本間的差異，建立標準結構
3. **生成階段**：創建空白範本，保留格式但清空內容
4. **驗證階段**：檢查生成的範本是否符合要求
5. **儲存階段**：將範本儲存到指定目錄

## Error Handling

### Template Analysis Errors
- **檔案讀取失敗**：提供詳細錯誤訊息，建議檢查檔案路徑和權限
- **結構異常**：記錄異常詳情，使用備用範本或預設結構
- **格式不一致**：選擇最常見的格式作為標準，記錄差異

### Template Generation Errors
- **記憶體不足**：分批處理大型範本，優化記憶體使用
- **檔案寫入失敗**：檢查輸出目錄權限，提供替代路徑
- **格式轉換錯誤**：使用預設格式，記錄轉換問題

### Validation Errors
- **結構驗證失敗**：提供詳細的差異報告和修正建議
- **欄位缺失**：自動補充缺失欄位或提示使用者
- **格式錯誤**：自動修正常見格式問題

## Testing Strategy

### Unit Tests
- 測試範本分析器的結構提取功能
- 測試空白範本生成的正確性
- 測試範本驗證邏輯
- 測試錯誤處理機制

### Integration Tests
- 測試完整的範本生成流程
- 測試與MCP工具的整合
- 測試與資料庫的互動
- 測試批量範本生成

### End-to-End Tests
- 測試從正常範本到空白範本的完整轉換
- 測試生成的範本在實際使用中的可用性
- 測試範本品質和一致性
- 測試系統在不同環境下的穩定性

### Performance Tests
- 測試大量範本生成的性能
- 測試記憶體使用效率
- 測試並發處理能力
- 測試檔案I/O性能

## Implementation Considerations

### MCP Integration
- 使用Context7服務進行智能範本分析
- 利用MCP工具提供代碼建議和優化
- 整合MCP記憶系統記錄範本生成歷史

### Database Integration
- 從supervision_reports表獲取正常範本資料
- 儲存範本結構資訊到新的template_structures表
- 記錄範本生成日誌到template_generation_log表

### File Management
- 建立標準的範本目錄結構
- 使用版本控制管理範本變更
- 實施範本備份和恢復機制

### Quality Assurance
- 建立範本品質評分機制
- 實施自動化範本測試
- 提供範本使用統計和反饋