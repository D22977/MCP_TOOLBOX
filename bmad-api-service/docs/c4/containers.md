# BMAD API Service 容器圖 (C2)

```mermaid
graph TD
    subgraph "外部系統"
        A[客戶端應用程式] 
        B[BMAD 方法 CLI]
        C[MCP 工具箱]
    end
    
    subgraph "BMAD API 服務系統"
        D[Web 應用 - Node.js/Express]
        E[服務管理器 - Node.js]
        F[測試運行器 - Node.js]
        G[Python 腳本執行器 - Node.js]
        H[日誌系統 - Node.js/Winston]
    end
    
    A -- "HTTP 請求 (REST API)" --> D
    D -- "調用" --> E
    D -- "調用" --> F
    D -- "調用" --> G
    D -- "寫入" --> H
    E -- "生成程序" --> B
    E -- "生成程序" --> G
    G -- "執行" --> C
    F -- "HTTP 請求" --> D
    E -- "寫入" --> H
    F -- "寫入" --> H
    G -- "寫入" --> H
    
    style A fill:#ffe4c4,stroke:#333
    style B fill:#ffe4c4,stroke:#333
    style C fill:#ffe4c4,stroke:#333
    style D fill:#87ceeb,stroke:#333
    style E fill:#87ceeb,stroke:#333
    style F fill:#87ceeb,stroke:#333
    style G fill:#87ceeb,stroke:#333
    style H fill:#87ceeb,stroke:#333
    
    note right of A
        任何可以發送 HTTP 請求的系統。
    end note
    
    note right of B
        核心 BMAD 框架命令行工具。
    end note
    
    note right of C
        Python 基礎工具集，提供 LLM 整合。
    end note
    
    note right of D
        主 Web 應用。
        處理 HTTP 請求和響應。
        公開 RESTful API 端點。
    end note
    
    note right of E
        管理與外部程序（BMAD CLI, Python 腳本）的交互。
        負責生成子程序並管理其生命週期。
    end note
    
    note right of F
        執行針對 BMAD API 的自動化測試。
        向 /agents/dispatch 端點發送請求。
    end note
    
    note right of G
        負責執行與 MCP 工具箱整合的 Python 腳本。
        設置必要的環境變數（如 PYTHONPATH, GOOGLE_API_KEY）。
    end note
    
    note right of H
        集中日誌系統。
        處理來自所有容器的日誌消息。
    end note
```