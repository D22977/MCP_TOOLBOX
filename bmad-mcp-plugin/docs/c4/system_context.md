# BMAD MCP Plugin 系統上下文圖 (C1)

```mermaid
graph TD
    subgraph "外部系統"
        A[用戶/命令行] 
        B[BMAD API 服務]
    end
    
    subgraph "BMAD MCP Plugin 系統"
        C[BMAD MCP Plugin]
    end
    
    A -- "執行命令" --> C
    C -- "管理生命週期/執行測試" --> B
    
    style A fill:#ffe4c4,stroke:#333
    style B fill:#ffe4c4,stroke:#333
    style C fill:#87ceeb,stroke:#333
    
    note right of A
        開發者或自動化腳本。
        通過命令行與插件交互。
    end note
    
    note right of B
        核心 BMAD API 服務。
        由插件進行管理。
    end note
    
    note right of C
        主系統。
        提供命令行界面來管理 BMAD API 服務。
    end note
```