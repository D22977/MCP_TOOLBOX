# BMAD MCP Plugin 容器圖 (C2)

```mermaid
graph TD
    subgraph "外部系統"
        A[用戶/命令行] 
        B[BMAD API 服務]
        C[檔案系統]
    end
    
    subgraph "BMAD MCP Plugin 系統"
        D[主應用 - Node.js]
        E[服務管理器 - Node.js]
        F[測試運行器 - Node.js]
        G[日誌系統 - Node.js/Winston]
        H[配置管理器 - Node.js]
    end
    
    A -- "執行命令 (node manage_service.js ...)" --> D
    D -- "委派任務" --> E
    D -- "委派任務" --> F
    D -- "讀取配置" --> H
    E -- "管理生命週期" --> B
    E -- "讀取/寫入" --> C
    E -- "寫入" --> G
    F -- "執行測試 (HTTP 請求)" --> B
    F -- "寫入" --> G
    D -- "寫入" --> G
    
    style A fill:#ffe4c4,stroke:#333
    style B fill:#ffe4c4,stroke:#333
    style C fill:#ffe4c4,stroke:#333
    style D fill:#87ceeb,stroke:#333
    style E fill:#87ceeb,stroke:#333
    style F fill:#87ceeb,stroke:#333
    style G fill:#87ceeb,stroke:#333
    style H fill:#87ceeb,stroke:#333
    
    note right of A
        開發者或自動化腳本。
        通過命令行執行插件命令。
    end note
    
    note right of B
        核心 BMAD API 服務。
        由插件啟動、停止和測試。
    end note
    
    note right of C
        本地檔案系統。
        用於讀取配置、寫入日誌等。
    end note
    
    note right of D
        主應用入口點 (manage_service.js)。
        解析命令行參數。
        根據命令委派任務給 ServiceManager 或 TestRunner。
    end note
    
    note right of E
        負責 BMAD API 服務的生命週期管理。
        包括啟動、停止、檢查狀態。
        使用外部庫 (ps-list, tree-kill) 與程序交互。
    end note
    
    note right of F
        負責執行針對 BMAD API 服務的自動化測試。
        向 /agents/dispatch 端點發送 HTTP 請求。
    end note
    
    note right of G
        集中日誌系統。
        使用 Winston 庫。
        將日誌寫入文件並（可選）輸出到控制台。
    end note
    
    note right of H
        負責讀取和管理插件配置。
        從 config.js 文件加載配置。
    end note
```