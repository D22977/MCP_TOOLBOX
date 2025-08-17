# BMAD API Service 系統上下文圖 (C1)

```mermaid
graph TD
    subgraph "外部系統"
        A[客戶端應用程式] 
        B[BMAD 方法 CLI]
        C[MCP 工具箱]
    end
    
    subgraph "BMAD API 服務系統"
        D[BMAD API 服務]
    end
    
    A -- "HTTP 請求 (REST API)" --> D
    D -- "執行命令" --> B
    D -- "執行腳本/調用 API" --> C
    
    style A fill:#ffe4c4,stroke:#333
    style B fill:#ffe4c4,stroke:#333
    style C fill:#ffe4c4,stroke:#333
    style D fill:#87ceeb,stroke:#333
    
    note right of A
        任何可以發送 HTTP 請求的系統。
        例如：Web 應用、移動應用、其他後端服務。
    end note
    
    note right of B
        核心 BMAD 框架。
        作為命令行工具安裝。
        負責程式碼庫管理和 Agent 調度。
    end note
    
    note right of C
        Python 基礎工具集。
        提供 LLM 整合、記憶管理等功能。
        通過 Python 腳本或 API 與 BMAD API 服務交互。
    end note
    
    note right of D
        主系統。
        提供 RESTful API。
        協調 BMAD CLI 和 MCP 工具箱之間的交互。
    end note
```