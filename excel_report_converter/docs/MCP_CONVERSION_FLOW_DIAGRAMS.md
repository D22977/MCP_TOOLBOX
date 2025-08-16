# 🔄 MCP工具箱驅動轉換流程圖

**版本**: 2.0 (MCP強制版)  
**日期**: 2025-08-13  
**Python標準庫使用**: 🚫 完全禁止  
**MCP工具使用**: ✅ 100%強制  

## 📋 **MCP工具箱總體轉換流程**

```mermaid
flowchart TD
    Start([開始MCP驅動轉換]) --> InitMCP[初始化MCP工具箱]
    InitMCP --> RegisterTools[註冊42個MCP工具]
    
    RegisterTools --> LoadDataMCP[使用sqlite-server載入營造資料]
    LoadDataMCP --> CheckSnapshotMCP{使用data-analyzer檢查快照?}
    
    CheckSnapshotMCP -->|是| SnapshotModeMCP[使用memory-server快照模式]
    CheckSnapshotMCP -->|否| NormalModeMCP[使用data-analyzer一般模式]
    
    SnapshotModeMCP --> AnalyzeFieldsMCP[使用sql-analyzer智能欄位分析]
    NormalModeMCP --> AnalyzeFieldsMCP
    
    AnalyzeFieldsMCP --> CacheRulesMCP[使用memory-server快取映射規則]
    CacheRulesMCP --> ProcessConversionMCP[MCP轉換處理集群]
    
    ProcessConversionMCP --> DirectCopyMCP[使用filesystem直接複製]
    ProcessConversionMCP --> FormatConvertMCP[使用working-excel-mcp格式轉換]
    ProcessConversionMCP --> DynamicContentMCP[使用csv/json動態內容]
    ProcessConversionMCP --> VariableCellMCP[使用data-analyzer變動格]
    
    DirectCopyMCP --> MergeResultsMCP[使用memory-server合併結果]
    FormatConvertMCP --> MergeResultsMCP
    DynamicContentMCP --> MergeResultsMCP
    VariableCellMCP --> MergeResultsMCP
    
    MergeResultsMCP --> ApplyTemplateMCP[使用working-excel-mcp應用範本]
    ApplyTemplateMCP --> ValidateMCP[MCP三層品質驗證]
    
    ValidateMCP --> BasicValidationMCP[使用sqlite-server基本驗證]
    ValidateMCP --> RealFileComparisonMCP[使用filesystem實體比較]
    ValidateMCP --> FormatConditionMCP[使用excel-mcp格式驗證]
    
    BasicValidationMCP --> CheckResultsMCP{MCP驗證通過?}
    RealFileComparisonMCP --> CheckResultsMCP
    FormatConditionMCP --> CheckResultsMCP
    
    CheckResultsMCP -->|通過| GenerateOutputMCP[使用working-excel-mcp生成輸出]
    CheckResultsMCP -->|失敗| ErrorAnalysisMCP[使用data-analyzer錯誤分析]
    
    ErrorAnalysisMCP --> AdjustRulesMCP[使用memory-server調整規則]
    AdjustRulesMCP --> ProcessConversionMCP
    
    GenerateOutputMCP --> UpdateStatsMCP[使用mcp-usage-monitor更新統計]
    UpdateStatsMCP --> EndMCP([MCP驅動轉換完成])
```

## 🧠 **MCP智能欄位分析流程**

```mermaid
flowchart TD
    StartAnalysisMCP([開始MCP欄位分析]) --> LoadMCPTools[載入MCP分析工具]
    
    LoadMCPTools --> DataAnalyzerMCP[data-analyzer MCP]
    LoadMCPTools --> SqlAnalyzerMCP[sql-analyzer MCP]
    LoadMCPTools --> MemoryServerMCP[memory-server MCP]
    
    DataAnalyzerMCP --> IdentifyFormatsMCP[使用data-analyzer識別格式]
    SqlAnalyzerMCP --> FindDifferencesMCP[使用sql-analyzer找差異]
    MemoryServerMCP --> LoadCachedMCP[使用memory-server載入快取]
    
    IdentifyFormatsMCP --> GenerateMappingMCP[使用data-analyzer生成映射]
    FindDifferencesMCP --> GenerateMappingMCP
    LoadCachedMCP --> GenerateMappingMCP
    
    GenerateMappingMCP --> ValidateRulesMCP[使用sql-analyzer驗證規則]
    ValidateRulesMCP --> CacheRulesMCP[使用memory-server快取規則]
    CacheRulesMCP --> ReturnRulesMCP([返回MCP映射規則])
```

## ⚙️ **MCP轉換處理器集群流程**

```mermaid
flowchart TD
    StartProcessingMCP([開始MCP處理]) --> ReceiveDataMCP[使用memory-server接收資料]
    ReceiveDataMCP --> ReceiveRulesMCP[使用memory-server接收規則]
    
    ReceiveRulesMCP --> RouteProcessorsMCP{MCP處理器路由}
    
    RouteProcessorsMCP --> DirectCopyProcMCP[filesystem MCP直接複製]
    RouteProcessorsMCP --> FormatConvertProcMCP[working-excel-mcp格式轉換]
    RouteProcessorsMCP --> DynamicContentProcMCP[csv/json MCP動態內容]
    RouteProcessorsMCP --> SnapshotSpecialProcMCP[data-analyzer MCP快照特殊]
    RouteProcessorsMCP --> VariableCellProcMCP[sql-analyzer MCP變動格]
    
    DirectCopyProcMCP --> DirectCopyFlowMCP[filesystem MCP複製流程]
    FormatConvertProcMCP --> FormatConvertFlowMCP[excel MCP轉換流程]
    DynamicContentProcMCP --> DynamicContentFlowMCP[csv/json MCP內容流程]
    SnapshotSpecialProcMCP --> SnapshotSpecialFlowMCP[data-analyzer MCP快照流程]
    VariableCellProcMCP --> VariableCellFlowMCP[sql-analyzer MCP變動流程]
    
    DirectCopyFlowMCP --> CollectResultsMCP[使用memory-server收集結果]
    FormatConvertFlowMCP --> CollectResultsMCP
    DynamicContentFlowMCP --> CollectResultsMCP
    SnapshotSpecialFlowMCP --> CollectResultsMCP
    VariableCellFlowMCP --> CollectResultsMCP
    
    CollectResultsMCP --> MergeResultsMCP[使用memory-server合併結果]
    MergeResultsMCP --> ReturnResultsMCP([返回MCP轉換結果])
```

## 🎨 **MCP格式轉換處理詳細流程**

```mermaid
flowchart TD
    StartFormatMCP([MCP格式轉換開始]) --> LoadExcelMCP[使用working-excel-mcp載入]
    LoadExcelMCP --> CheckCellTypeMCP{使用data-analyzer檢查儲存格}
    
    CheckCellTypeMCP -->|B7, D7| PercentageConversionMCP[working-excel-mcp百分比轉換]
    CheckCellTypeMCP -->|I6| CurrencyConversionMCP[working-excel-mcp貨幣轉換]
    CheckCellTypeMCP -->|其他| NoConversionMCP[無需MCP轉換]
    
    PercentageConversionMCP --> ValidateNumberMCP{data-analyzer驗證數字}
    ValidateNumberMCP -->|有效| ConvertToPercentMCP[excel-mcp轉換百分比]
    ValidateNumberMCP -->|無效| FormatErrorMCP[memory-server記錄錯誤]
    
    ConvertToPercentMCP --> AddPercentSymbolMCP[excel-mcp添加%符號]
    AddPercentSymbolMCP --> FormatCompleteMCP[MCP格式轉換完成]
    
    CurrencyConversionMCP --> ValidateCurrencyMCP{data-analyzer驗證貨幣}
    ValidateCurrencyMCP -->|有效| AddCommasMCP[excel-mcp添加千分位]
    ValidateCurrencyMCP -->|無效| FormatErrorMCP
    
    AddCommasMCP --> AddCurrencySymbolMCP[excel-mcp添加\"元\"字]
    AddCurrencySymbolMCP --> FormatCompleteMCP
    
    NoConversionMCP --> FormatCompleteMCP
    FormatErrorMCP --> LogErrorMCP[memory-server記錄錯誤]
    LogErrorMCP --> FormatCompleteMCP
    
    FormatCompleteMCP --> SaveResultMCP[filesystem MCP儲存結果]
    SaveResultMCP --> ReturnFormattedMCP([返回MCP格式化結果])
```

## ✅ **MCP三層品質驗證流程**

```mermaid
flowchart TD
    StartValidationMCP([開始MCP驗證]) --> Layer1MCP[第一層：sqlite-server基本驗證]
    
    Layer1MCP --> CheckBasicFormatMCP[使用data-analyzer檢查格式]
    CheckBasicFormatMCP --> ValidateKeyFieldsMCP[使用sql-analyzer驗證欄位]
    ValidateKeyFieldsMCP --> CalculateBasicScoreMCP[使用data-analyzer計算分數]
    
    CalculateBasicScoreMCP --> Layer2MCP[第二層：filesystem實體比較]
    
    Layer2MCP --> FindRealFileMCP[使用filesystem尋找實體檔案]
    FindRealFileMCP --> LoadRealFileMCP[使用working-excel-mcp載入]
    LoadRealFileMCP --> CompareFieldsMCP[使用data-analyzer比較欄位]
    CompareFieldsMCP --> CalculateComparisonScoreMCP[使用sql-analyzer計算分數]
    
    CalculateComparisonScoreMCP --> Layer3MCP[第三層：excel-mcp格式驗證]
    
    Layer3MCP --> CheckPercentageFormatMCP[使用excel-mcp檢查百分比]
    CheckPercentageFormatMCP --> CheckCurrencyFormatMCP[使用excel-mcp檢查貨幣]
    CheckCurrencyFormatMCP --> CheckVariableCellsMCP[使用data-analyzer檢查變動格]
    CheckVariableCellsMCP --> CalculateFormatScoreMCP[使用sql-analyzer計算格式分數]
    
    CalculateFormatScoreMCP --> ComprehensiveEvaluationMCP[使用data-analyzer綜合評估]
    
    ComprehensiveEvaluationMCP --> WeightedScoreMCP[使用sql-analyzer加權計算]
    WeightedScoreMCP --> CheckThresholdMCP{memory-server檢查閾值 >= 90%?}
    
    CheckThresholdMCP -->|是| ValidationPassedMCP[MCP驗證通過]
    CheckThresholdMCP -->|否| ValidationFailedMCP[MCP驗證失敗]
    
    ValidationPassedMCP --> GenerateSuccessReportMCP[使用filesystem生成成功報告]
    ValidationFailedMCP --> GenerateFailureReportMCP[使用filesystem生成失敗報告]
    
    GenerateSuccessReportMCP --> EndValidationMCP([MCP驗證結束])
    GenerateFailureReportMCP --> EndValidationMCP
```

## 📊 **MCP錯誤處理和重試流程**

```mermaid
flowchart TD
    ErrorDetectedMCP([MCP檢測到錯誤]) --> ClassifyErrorMCP{使用data-analyzer錯誤分類}
    
    ClassifyErrorMCP -->|格式錯誤| FormatErrorHandlerMCP[excel-mcp格式錯誤處理]
    ClassifyErrorMCP -->|資料錯誤| DataErrorHandlerMCP[sql-analyzer資料錯誤處理]
    ClassifyErrorMCP -->|MCP工具錯誤| MCPErrorHandlerMCP[mcp-usage-monitor工具錯誤處理]
    
    FormatErrorHandlerMCP --> AnalyzeFormatIssueMCP[使用excel-mcp分析格式問題]
    AnalyzeFormatIssueMCP --> AdjustFormatRulesMCP[使用memory-server調整格式規則]
    AdjustFormatRulesMCP --> RetryConversionMCP[重試MCP轉換]
    
    DataErrorHandlerMCP --> AnalyzeDataIssueMCP[使用sql-analyzer分析資料問題]
    AnalyzeDataIssueMCP --> AdjustMappingRulesMCP[使用memory-server調整映射規則]
    AdjustMappingRulesMCP --> RetryConversionMCP
    
    MCPErrorHandlerMCP --> LogMCPErrorMCP[使用mcp-usage-monitor記錄MCP錯誤]
    LogMCPErrorMCP --> CheckRetryCountMCP{memory-server檢查重試次數 < 3?}
    
    CheckRetryCountMCP -->|是| RetryConversionMCP
    CheckRetryCountMCP -->|否| ReportFailureMCP[使用filesystem報告失敗]
    
    RetryConversionMCP --> CheckRetryResultMCP{MCP重試成功?}
    CheckRetryResultMCP -->|成功| RecordSuccessMCP[使用memory-server記錄成功]
    CheckRetryResultMCP -->|失敗| IncrementRetryCountMCP[使用memory-server增加重試次數]
    
    IncrementRetryCountMCP --> CheckRetryCountMCP
    RecordSuccessMCP --> UpdateStatsMCP[使用mcp-usage-monitor更新統計]
    ReportFailureMCP --> UpdateStatsMCP
    
    UpdateStatsMCP --> EndErrorHandlingMCP([MCP錯誤處理結束])
```

## 🔄 **MCP批量轉換流程**

```mermaid
flowchart TD
    StartBatchMCP([開始MCP批量轉換]) --> LoadBatchConfigMCP[使用json MCP載入批量配置]
    LoadBatchConfigMCP --> GetDateRangeMCP[使用sql-analyzer獲取日期範圍]
    
    GetDateRangeMCP --> InitializeProgressMCP[使用memory-server初始化進度]
    InitializeProgressMCP --> StartLoopMCP[開始MCP日期循環]
    
    StartLoopMCP --> GetNextDateMCP[使用sql-analyzer獲取下一日期]
    GetNextDateMCP --> CheckDateExistsMCP{使用sqlite-server檢查日期資料?}
    
    CheckDateExistsMCP -->|存在| ProcessSingleDateMCP[MCP處理單日轉換]
    CheckDateExistsMCP -->|不存在| SkipDateMCP[使用memory-server跳過日期]
    
    ProcessSingleDateMCP --> SingleConversionFlowMCP[MCP單日轉換流程]
    SingleConversionFlowMCP --> RecordResultMCP[使用memory-server記錄結果]
    
    SkipDateMCP --> RecordSkipMCP[使用memory-server記錄跳過]
    RecordResultMCP --> UpdateProgressMCP[使用mcp-usage-monitor更新進度]
    RecordSkipMCP --> UpdateProgressMCP
    
    UpdateProgressMCP --> CheckMoreDatesMCP{使用sql-analyzer檢查更多日期?}
    CheckMoreDatesMCP -->|是| GetNextDateMCP
    CheckMoreDatesMCP -->|否| GenerateBatchReportMCP[使用filesystem生成批量報告]
    
    GenerateBatchReportMCP --> CalculateBatchStatsMCP[使用data-analyzer計算統計]
    CalculateBatchStatsMCP --> SaveBatchResultsMCP[使用filesystem儲存結果]
    SaveBatchResultsMCP --> EndBatchMCP([MCP批量轉換完成])
```

## 📈 **MCP監控和統計流程**

```mermaid
flowchart TD
    StartMonitoringMCP([開始MCP監控]) --> InitializeMetricsMCP[使用memory-server初始化指標]
    InitializeMetricsMCP --> StartTrackingMCP[使用mcp-usage-monitor開始追蹤]
    
    StartTrackingMCP --> TrackConversionMCP[追蹤MCP轉換事件]
    TrackConversionMCP --> RecordMetricsMCP[使用memory-server記錄指標]
    
    RecordMetricsMCP --> UpdateCountersMCP[使用sql-analyzer更新計數器]
    UpdateCountersMCP --> CalculateRatesMCP[使用data-analyzer計算成功率]
    CalculateRatesMCP --> MeasurePerformanceMCP[使用mcp-usage-monitor測量性能]
    
    MeasurePerformanceMCP --> CheckThresholdsMCP{使用data-analyzer檢查閾值}
    CheckThresholdsMCP -->|正常| ContinueMonitoringMCP[繼續MCP監控]
    CheckThresholdsMCP -->|異常| TriggerAlertMCP[使用memory-server觸發警報]
    
    TriggerAlertMCP --> LogAlertMCP[使用filesystem記錄警報]
    LogAlertMCP --> NotifyAdminMCP[使用github通知管理員]
    NotifyAdminMCP --> ContinueMonitoringMCP
    
    ContinueMonitoringMCP --> GenerateReportMCP{使用memory-server需要報告?}
    GenerateReportMCP -->|是| CreateReportMCP[使用filesystem創建報告]
    GenerateReportMCP -->|否| TrackConversionMCP
    
    CreateReportMCP --> SaveReportMCP[使用filesystem儲存報告]
    SaveReportMCP --> TrackConversionMCP
```

## 🔧 **MCP工具使用統計流程**

```mermaid
flowchart TD
    StartMCPStatsMCP([開始MCP工具統計]) --> InitMCPMonitorMCP[初始化mcp-usage-monitor]
    InitMCPMonitorMCP --> TrackToolUsageMCP[追蹤42個MCP工具使用]
    
    TrackToolUsageMCP --> SqliteServerStatsMCP[sqlite-server使用統計]
    TrackToolUsageMCP --> FilesystemStatsMCP[filesystem使用統計]
    TrackToolUsageMCP --> ExcelMCPStatsMCP[working-excel-mcp使用統計]
    TrackToolUsageMCP --> DataAnalyzerStatsMCP[data-analyzer使用統計]
    TrackToolUsageMCP --> MemoryServerStatsMCP[memory-server使用統計]
    
    SqliteServerStatsMCP --> CalculateMCPEfficiencyMCP[計算MCP工具效率]
    FilesystemStatsMCP --> CalculateMCPEfficiencyMCP
    ExcelMCPStatsMCP --> CalculateMCPEfficiencyMCP
    DataAnalyzerStatsMCP --> CalculateMCPEfficiencyMCP
    MemoryServerStatsMCP --> CalculateMCPEfficiencyMCP
    
    CalculateMCPEfficiencyMCP --> GenerateMCPReportMCP[生成MCP使用報告]
    GenerateMCPReportMCP --> OptimizeMCPUsageMCP[優化MCP工具使用]
    OptimizeMCPUsageMCP --> EndMCPStatsMCP([MCP統計完成])
```

---

**文檔版本**: 2.0 (MCP強制版)  
**最後更新**: 2025-08-13  
**MCP工具覆蓋率**: 100%  
**Python標準庫使用**: 0% (完全禁止)  
**維護者**: AI Assistant  