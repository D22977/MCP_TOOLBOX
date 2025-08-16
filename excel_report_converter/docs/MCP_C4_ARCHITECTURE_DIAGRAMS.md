# 🏗️ MCP工具箱驅動 - C4架構圖

**版本**: 2.0 (MCP強制版)  
**日期**: 2025-08-13  
**架構原則**: 100% MCP工具驅動，0% Python標準庫  

## 📋 **Level 1: 系統上下文圖 (MCP生態系統)**

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          MCP工具箱生態系統                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  👤 開發者/用戶                                                             │
│   │                                                                         │
│   ▼                                                                         │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │                    智能營造監造轉換器                                    │ │
│ │              (100% MCP工具驅動，禁用Python標準庫)                       │ │
│ │                                                                         │ │
│ │  🚫 禁止: sqlite3, pandas, openpyxl, os, json, csv                     │ │
│ │  ✅ 強制: 42個MCP工具 (sqlite-server, filesystem, excel-mcp...)         │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
│   │                           │                           │                 │
│   ▼                           ▼                           ▼                 │
│ ┌─────────────────┐         ┌─────────────────┐         ┌─────────────────┐ │
│ │   MCP工具箱      │         │   MCP記憶系統    │         │   MCP監控系統    │ │
│ │  (42個工具)     │         │ (memory-server) │         │(usage-monitor) │ │
│ │                 │         │                 │         │                 │ │
│ │ • sqlite-server │         │ • 快取分析結果   │         │ • 工具使用統計   │ │
│ │ • filesystem    │         │ • 映射規則儲存   │         │ • 性能監控       │ │
│ │ • excel-mcp     │         │ • 驗證結果記錄   │         │ • 錯誤追蹤       │ │
│ │ • data-analyzer │         │                 │         │                 │ │
│ └─────────────────┘         └─────────────────┘         └─────────────────┘ │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 📋 **Level 2: 容器圖 (MCP工具分層架構)**

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        MCP工具分層容器架構                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │                      智能轉換器主容器                                    │ │
│ │                   (MCP工具註冊和協調中心)                                │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
│   │                           │                           │                 │
│   ▼                           ▼                           ▼                 │
│ ┌─────────────────┐         ┌─────────────────┐         ┌─────────────────┐ │
│ │   資料層容器     │         │   處理層容器     │         │   輸出層容器     │ │
│ │                 │         │                 │         │                 │ │
│ │ MCP工具:        │         │ MCP工具:        │         │ MCP工具:        │ │
│ │ • sqlite-server │◄────────┤ • data-analyzer │────────►│ • filesystem    │ │
│ │ • database-srv  │         │ • sql-analyzer  │         │ • excel-mcp     │ │
│ │ • csv           │         │ • context7      │         │ • json          │ │
│ │                 │         │                 │         │                 │ │
│ │ 功能:           │         │ 功能:           │         │ 功能:           │ │
│ │ • 資料載入       │         │ • 智能分析       │         │ • 檔案生成       │ │
│ │ • 格式識別       │         │ • 規則生成       │         │ • 格式轉換       │ │
│ │ • 資料驗證       │         │ • 轉換處理       │         │ • 結果輸出       │ │
│ └─────────────────┘         └─────────────────┘         └─────────────────┘ │
│   │                           │                           │                 │
│   ▼                           ▼                           ▼                 │
│ ┌─────────────────┐         ┌─────────────────┐         ┌─────────────────┐ │
│ │   記憶層容器     │         │   監控層容器     │         │   整合層容器     │ │
│ │                 │         │                 │         │                 │ │
│ │ MCP工具:        │         │ MCP工具:        │         │ MCP工具:        │ │
│ │ • memory-server │         │ • usage-monitor │         │ • git           │ │
│ │                 │         │ • github        │         │ • docker        │ │
│ │                 │         │                 │         │ • xml/yaml      │ │
│ │                 │         │                 │         │                 │ │
│ │ 功能:           │         │ 功能:           │         │ 功能:           │ │
│ │ • 結果快取       │         │ • 使用統計       │         │ • 版本控制       │ │
│ │ • 規則儲存       │         │ • 性能監控       │         │ • 配置管理       │ │
│ │ • 狀態管理       │         │ • 錯誤追蹤       │         │ • 部署支援       │ │
│ └─────────────────┘         └─────────────────┘         └─────────────────┘ │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 📋 **Level 3: 組件圖 (MCP工具詳細組件)**

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        MCP工具詳細組件架構                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │                      智能欄位分析器組件                                  │ │
│ │ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐             │ │
│ │ │  格式識別組件    │ │  映射生成組件    │ │  規則學習組件    │             │ │
│ │ │                 │ │                 │ │                 │             │ │
│ │ │ MCP工具:        │ │ MCP工具:        │ │ MCP工具:        │             │ │
│ │ │ • data-analyzer │ │ • sql-analyzer  │ │ • memory-server │             │ │
│ │ │                 │ │                 │ │                 │             │ │
│ │ │ 功能:           │ │ 功能:           │ │ 功能:           │             │ │
│ │ │ • 自動格式識別   │ │ • 動態映射生成   │ │ • 規則學習快取   │             │ │
│ │ │ • 模式分析       │ │ • 關聯分析       │ │ • 經驗累積       │             │ │
│ │ └─────────────────┘ └─────────────────┘ └─────────────────┘             │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
│                                   │                                         │
│                                   ▼                                         │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │                      MCP轉換處理器集群組件                               │ │
│ │ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐             │ │
│ │ │  直接複製組件    │ │  格式轉換組件    │ │  動態內容組件    │             │ │
│ │ │                 │ │                 │ │                 │             │ │
│ │ │ MCP工具:        │ │ MCP工具:        │ │ MCP工具:        │             │ │
│ │ │ • filesystem    │ │ • excel-mcp     │ │ • csv           │             │ │
│ │ │                 │ │ • data-analyzer │ │ • json          │             │ │
│ │ │                 │ │                 │ │                 │             │ │
│ │ │ 功能:           │ │ 功能:           │ │ 功能:           │             │ │
│ │ │ • 直接資料複製   │ │ • B7→%轉換      │ │ • 安全衛生轉換   │             │ │
│ │ │ • 檔案操作       │ │ • D7→%轉換      │ │ • 動態內容處理   │             │ │
│ │ │                 │ │ • I6→元轉換     │ │                 │             │ │
│ │ └─────────────────┘ └─────────────────┘ └─────────────────┘             │ │
│ │ ┌─────────────────┐ ┌─────────────────┐                                 │ │
│ │ │  快照特殊組件    │ │  變動格組件      │                                 │ │
│ │ │                 │ │                 │                                 │ │
│ │ │ MCP工具:        │ │ MCP工具:        │                                 │ │
│ │ │ • sql-analyzer  │ │ • data-analyzer │                                 │ │
│ │ │ • memory-server │ │ • memory-server │                                 │ │
│ │ │                 │ │                 │                                 │ │
│ │ │ 功能:           │ │ 功能:           │                                 │ │
│ │ │ • A13,A17,A25   │ │ • A10空白處理   │                                 │ │
│ │ │ • 快照日期處理   │ │ • 變動格識別     │                                 │ │
│ │ └─────────────────┘ └─────────────────┘                                 │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
│                                   │                                         │
│                                   ▼                                         │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │                      MCP品質驗證器組件                                   │ │
│ │ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐             │ │
│ │ │  基本格式驗證    │ │  實體檔案比較    │ │  格式條件驗證    │             │ │
│ │ │                 │ │                 │ │                 │             │ │
│ │ │ MCP工具:        │ │ MCP工具:        │ │ MCP工具:        │             │ │
│ │ │ • sqlite-server │ │ • filesystem    │ │ • excel-mcp     │             │ │
│ │ │ • data-analyzer │ │ • excel-mcp     │ │ • sql-analyzer  │             │ │
│ │ │                 │ │                 │ │                 │             │ │
│ │ │ 功能:           │ │ 功能:           │ │ 功能:           │             │ │
│ │ │ • 基本格式檢查   │ │ • 實體檔案載入   │ │ • 百分比格式     │             │ │
│ │ │ • 關鍵欄位驗證   │ │ • 欄位比較分析   │ │ • 貨幣格式       │             │ │
│ │ │ • 分數計算       │ │ • 差異統計       │ │ • 變動格檢查     │             │ │
│ │ └─────────────────┘ └─────────────────┘ └─────────────────┘             │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 📋 **Level 4: 程式碼層級圖 (MCP工具實現細節)**

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        MCP工具程式碼實現層級                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │                      MCPToolRegistry 類別                               │ │
│ │                                                                         │ │
│ │ 屬性:                                                                   │ │
│ │ • sqlite_server: SqliteServerMCP                                       │ │
│ │ • filesystem: FilesystemMCP                                            │ │
│ │ • working_excel_mcp: WorkingExcelMCP                                   │ │
│ │ • data_analyzer: DataAnalyzerMCP                                       │ │
│ │ • memory_server: MemoryServerMCP                                       │ │
│ │ • sql_analyzer: SqlAnalyzerMCP                                         │ │
│ │ • csv_mcp: CsvMCP                                                      │ │
│ │ • json_mcp: JsonMCP                                                    │ │
│ │                                                                         │ │
│ │ 方法:                                                                   │ │
│ │ • register_tool(tool_name: str, tool_instance: MCPTool)                │ │
│ │ • get_tool(tool_name: str) -> MCPTool                                  │ │
│ │ • validate_mcp_only_usage() -> bool                                    │ │
│ │ • get_usage_statistics() -> dict                                       │ │
│ │ • check_python_stdlib_usage() -> list[str]  # 應該返回空列表           │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
│                                   │                                         │
│                                   ▼                                         │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │                IntelligentFieldAnalyzer 類別                            │ │
│ │                                                                         │ │
│ │ 屬性:                                                                   │ │
│ │ • data_analyzer_mcp: DataAnalyzerMCP                                   │ │
│ │ • sql_analyzer_mcp: SqlAnalyzerMCP                                     │ │
│ │ • memory_mcp: MemoryServerMCP                                          │ │
│ │                                                                         │ │
│ │ 方法:                                                                   │ │
│ │ • analyze_field_patterns_mcp() -> dict                                 │ │
│ │   └── 使用 data_analyzer_mcp.analyze_patterns()                        │ │
│ │ • generate_mapping_rules_mcp() -> dict                                 │ │
│ │   └── 使用 sql_analyzer_mcp.generate_mappings()                        │ │
│ │ • cache_analysis_results_mcp(results: dict) -> bool                    │ │
│ │   └── 使用 memory_mcp.store()                                          │ │
│ │ • load_cached_results_mcp() -> dict                                    │ │
│ │   └── 使用 memory_mcp.retrieve()                                       │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
│                                   │                                         │
│                                   ▼                                         │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │                MCPConversionProcessorCluster 類別                       │ │
│ │                                                                         │ │
│ │ 屬性:                                                                   │ │
│ │ • filesystem_mcp: FilesystemMCP                                        │ │
│ │ • excel_mcp: WorkingExcelMCP                                           │ │
│ │ • csv_mcp: CsvMCP                                                      │ │
│ │ • json_mcp: JsonMCP                                                    │ │
│ │ • data_analyzer_mcp: DataAnalyzerMCP                                   │ │
│ │                                                                         │ │
│ │ 方法:                                                                   │ │
│ │ • process_direct_copy_mcp(data: dict) -> dict                          │ │
│ │   └── 使用 filesystem_mcp.copy_data()                                  │ │
│ │ • process_format_conversion_mcp(data: dict) -> dict                     │ │
│ │   └── 使用 excel_mcp.convert_format()                                  │ │
│ │ • process_dynamic_content_mcp(data: dict) -> dict                       │ │
│ │   └── 使用 csv_mcp.process_content() + json_mcp.parse_rules()          │ │
│ │ • process_snapshot_special_mcp(data: dict) -> dict                      │ │
│ │   └── 使用 data_analyzer_mcp.identify_snapshot()                       │ │
│ │ • process_variable_cells_mcp(data: dict) -> dict                        │ │
│ │   └── 使用 data_analyzer_mcp.identify_variable_cells()                 │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
│                                   │                                         │
│                                   ▼                                         │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │                MCPQualityValidator 類別                                 │ │
│ │                                                                         │ │
│ │ 屬性:                                                                   │ │
│ │ • sqlite_server_mcp: SqliteServerMCP                                   │ │
│ │ • filesystem_mcp: FilesystemMCP                                        │ │
│ │ • excel_mcp: WorkingExcelMCP                                           │ │
│ │ • memory_mcp: MemoryServerMCP                                          │ │
│ │                                                                         │ │
│ │ 方法:                                                                   │ │
│ │ • validate_basic_format_mcp(file_path: str) -> float                    │ │
│ │   └── 使用 sqlite_server_mcp.validate_format()                         │ │
│ │ • compare_with_real_file_mcp(file_path: str) -> float                   │ │
│ │   └── 使用 filesystem_mcp.load_file() + excel_mcp.compare()            │ │
│ │ • validate_format_conditions_mcp(file_path: str) -> float               │ │
│ │   └── 使用 excel_mcp.check_format_conditions()                         │ │
│ │ • calculate_comprehensive_score_mcp() -> float                          │ │
│ │   └── 使用 memory_mcp.calculate_weighted_score()                       │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 🔄 **MCP工具互動序列圖**

```mermaid
sequenceDiagram
    participant User as 👤 用戶
    participant Main as IntelligentConverter
    participant Registry as MCPToolRegistry
    participant SqliteMCP as sqlite-server
    participant DataMCP as data-analyzer
    participant ExcelMCP as working-excel-mcp
    participant MemoryMCP as memory-server
    participant FilesystemMCP as filesystem
    
    User->>Main: 開始轉換(date)
    Main->>Registry: 初始化MCP工具箱
    Registry->>SqliteMCP: 註冊sqlite-server
    Registry->>DataMCP: 註冊data-analyzer
    Registry->>ExcelMCP: 註冊working-excel-mcp
    Registry->>MemoryMCP: 註冊memory-server
    Registry->>FilesystemMCP: 註冊filesystem
    
    Main->>SqliteMCP: 載入營造資料(date)
    SqliteMCP-->>Main: 返回資料
    
    Main->>DataMCP: 分析欄位模式(data)
    DataMCP-->>Main: 返回分析結果
    
    Main->>MemoryMCP: 快取分析結果
    MemoryMCP-->>Main: 確認快取
    
    Main->>ExcelMCP: 載入Excel範本
    ExcelMCP-->>Main: 返回範本
    
    Main->>ExcelMCP: 執行格式轉換(B7→%, D7→%, I6→元)
    ExcelMCP-->>Main: 返回轉換結果
    
    Main->>SqliteMCP: 驗證轉換結果
    SqliteMCP-->>Main: 返回驗證分數
    
    Main->>FilesystemMCP: 儲存輸出檔案
    FilesystemMCP-->>Main: 確認儲存
    
    Main->>MemoryMCP: 記錄統計資料
    MemoryMCP-->>Main: 確認記錄
    
    Main-->>User: 轉換完成(>95%準確率)
```

## 📊 **MCP工具依賴關係圖**

```mermaid
graph TD
    A[IntelligentConverter] --> B[MCPToolRegistry]
    
    B --> C[sqlite-server]
    B --> D[filesystem]
    B --> E[working-excel-mcp]
    B --> F[data-analyzer]
    B --> G[memory-server]
    B --> H[sql-analyzer]
    B --> I[csv]
    B --> J[json]
    
    A --> K[IntelligentFieldAnalyzer]
    K --> F
    K --> H
    K --> G
    
    A --> L[MCPConversionProcessorCluster]
    L --> D
    L --> E
    L --> I
    L --> J
    L --> F
    
    A --> M[MCPQualityValidator]
    M --> C
    M --> D
    M --> E
    M --> G
    
    A --> N[MCPProgressTracker]
    N --> G
    N --> C
    N --> O[mcp-usage-monitor]
    
    style A fill:#ff9999
    style B fill:#99ccff
    style C fill:#99ff99
    style D fill:#99ff99
    style E fill:#99ff99
    style F fill:#99ff99
    style G fill:#99ff99
    style H fill:#99ff99
    style I fill:#99ff99
    style J fill:#99ff99
    style O fill:#ffcc99
```

---

**文檔版本**: 2.0 (MCP強制版)  
**最後更新**: 2025-08-13  
**架構原則**: 100% MCP工具驅動  
**Python標準庫**: 完全禁止使用  
**維護者**: AI Assistant  