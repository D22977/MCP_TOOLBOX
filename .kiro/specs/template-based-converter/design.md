# Design Document

## Overview

基於空白範本的營造→監造轉換工具採用三層架構設計：內容分析層、範本生成層、和轉換執行層。系統利用預先分析的固定內容結構，生成可重複使用的Excel範本，然後通過占位符替換實現高效轉換，預期效率提升70-80%。

## Architecture

### System Architecture

```mermaid
graph TB
    A[營造日報Excel] --> B[內容分析器]
    B --> C[固定內容識別]
    C --> D[空白範本生成器]
    D --> E[監造日報空白範本]
    
    A --> F[資料提取器]
    F --> G[MCP增強轉換器]
    G --> H[範本填充引擎]
    E --> H
    H --> I[監造日報Excel]
    
    J[Context7 MCP] --> G
    K[轉換規則庫] --> G
    L[品質驗證器] --> I
```

### Component Architecture

1. **內容分析層 (Content Analysis Layer)**
   - FixedContentAnalyzer: 分析固定vs動態內容
   - TemplateStructureAnalyzer: 分析範本結構需求
   - OptimizationCalculator: 計算效率提升潛力

2. **範本生成層 (Template Generation Layer)**
   - BlankTemplateGenerator: 生成空白Excel範本
   - PlaceholderManager: 管理動態占位符
   - StyleManager: 處理格式化樣式

3. **轉換執行層 (Conversion Execution Layer)**
   - DataExtractor: 從營造日報提取資料
   - MCPEnhancedConverter: MCP增強的資料轉換
   - TemplateFiller: 範本填充引擎
   - QualityValidator: 轉換品質驗證

## Components and Interfaces

### FixedContentAnalyzer

```python
class FixedContentAnalyzer:
    def analyze_content_structure(self, sample_reports: List[str]) -> ContentAnalysis:
        """分析報表內容結構，識別固定vs動態內容"""
        
    def calculate_optimization_potential(self, analysis: ContentAnalysis) -> OptimizationMetrics:
        """計算範本化可節省的成本"""
        
    def generate_template_specification(self, analysis: ContentAnalysis) -> TemplateSpec:
        """生成範本規格"""
```

### BlankTemplateGenerator

```python
class BlankTemplateGenerator:
    def generate_supervision_template(self, spec: TemplateSpec) -> str:
        """生成監造日報空白範本"""
        
    def create_placeholder_system(self, dynamic_fields: List[str]) -> PlaceholderMap:
        """建立占位符系統"""
        
    def apply_fixed_formatting(self, workbook: Workbook, spec: TemplateSpec) -> None:
        """應用固定格式化"""
```

### TemplateBasedConverter

```python
class TemplateBasedConverter:
    def convert_construction_to_supervision(self, 
                                          construction_file: str, 
                                          output_path: str = None) -> ConversionResult:
        """主要轉換方法"""
        
    def extract_construction_data(self, file_path: str) -> ConstructionData:
        """提取營造日報資料"""
        
    def fill_template_with_data(self, 
                               template_path: str, 
                               data: ConstructionData) -> str:
        """使用資料填充範本"""
        
    def handle_anomaly_data_intelligently(self, 
                                        template: Workbook, 
                                        anomaly_data: dict) -> Workbook:
        """智能處理異常資料，無需額外範本 - 推薦策略"""
```

## Data Models

### ContentAnalysis

```python
@dataclass
class ContentAnalysis:
    fixed_content: Dict[str, Any]      # 完全固定的內容
    semi_fixed_content: Dict[str, Any]  # 半固定內容（標籤固定，值動態）
    dynamic_content: Dict[str, Any]     # 完全動態內容
    optimization_potential: float       # 優化潛力百分比
    template_dimensions: Tuple[int, int] # 範本尺寸（行，列）
```

### TemplateSpec

```python
@dataclass
class TemplateSpec:
    name: str
    dimensions: Tuple[int, int]
    fixed_structure: Dict[str, CellInfo]
    placeholder_mappings: Dict[str, PlaceholderInfo]
    style_definitions: Dict[str, StyleInfo]
    generation_instructions: List[str]
```

### ConversionResult

```python
@dataclass
class ConversionResult:
    success: bool
    output_file: str
    processing_time: float
    replacements_made: int
    quality_score: float
    mcp_analysis: Dict[str, Any]
    validation_report: ValidationReport
```

## Error Handling

### Error Categories

1. **檔案處理錯誤**
   - 檔案不存在或無法讀取
   - Excel格式不正確
   - 權限不足

2. **資料轉換錯誤**
   - 必要欄位缺失
   - 資料格式不符
   - MCP服務不可用

3. **範本處理錯誤**
   - 範本檔案損壞
   - 占位符不匹配
   - 格式化失敗

### Error Handling Strategy

```python
class ConversionErrorHandler:
    def handle_file_error(self, error: FileError) -> ErrorResponse:
        """處理檔案相關錯誤"""
        
    def handle_data_error(self, error: DataError) -> ErrorResponse:
        """處理資料轉換錯誤"""
        
    def handle_template_error(self, error: TemplateError) -> ErrorResponse:
        """處理範本相關錯誤"""
        
    def create_recovery_plan(self, error: ConversionError) -> RecoveryPlan:
        """建立錯誤恢復計劃"""
```

## Testing Strategy

### Unit Testing

1. **內容分析測試**
   - 測試固定內容識別準確性
   - 驗證優化潛力計算
   - 測試範本規格生成

2. **範本生成測試**
   - 驗證空白範本結構正確性
   - 測試占位符系統功能
   - 檢查格式化應用

3. **轉換功能測試**
   - 測試資料提取準確性
   - 驗證MCP增強轉換
   - 檢查範本填充結果

### Integration Testing

1. **端到端轉換測試**
   - 使用真實營造日報進行完整轉換流程測試
   - 驗證轉換時間符合2秒要求
   - 檢查輸出監造日報格式正確性

2. **批量處理測試**
   - 測試多檔案批量轉換功能
   - 驗證錯誤處理和恢復機制
   - 檢查處理進度報告

3. **MCP整合測試**
   - 測試Context7服務整合
   - 驗證智能分析功能
   - 檢查品質評估報告

### Performance Testing

1. **效率測試**
   - 測量單檔案轉換時間
   - 比較範本方式vs傳統方式效率
   - 驗證70-80%效率提升目標

2. **負載測試**
   - 測試批量處理能力
   - 驗證系統在高負載下的穩定性
   - 檢查記憶體使用情況

### Quality Assurance

1. **轉換準確性驗證**
   - 比對轉換前後資料一致性
   - 驗證格式化正確性
   - 檢查必填欄位完整性

2. **MCP品質評估**
   - 驗證MCP分析結果準確性
   - 測試智能修正功能
   - 檢查品質評分合理性

## Implementation Phases

### Phase 1: 內容分析和範本生成
- 實作FixedContentAnalyzer
- 開發BlankTemplateGenerator
- 建立占位符系統
- 生成監造日報空白範本

### Phase 2: 基礎轉換功能
- 實作DataExtractor
- 開發TemplateFiller
- 建立基本轉換流程
- 整合錯誤處理機制

### Phase 3: MCP增強和品質驗證
- 整合Context7 MCP服務
- 實作MCPEnhancedConverter
- 開發QualityValidator
- 建立驗證報告系統

### Phase 4: 批量處理和優化
- 實作批量轉換功能
- 優化處理效能
- 完善日誌記錄
- 建立監控機制