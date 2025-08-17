# BMAD API Service 組件圖 (C3)

## Web 應用組件

```mermaid
graph TD
    subgraph "Web 應用 (server.js)"
        A[Express App]
        B[路由模組 - /status]
        C[路由模組 - /codebase/flatten]
        D[路由模組 - /agents/dispatch]
        E[中介軟體 - JSON 解析]
        F[中介軟體 - 錯誤處理]
    end
    
    A -- "使用" --> B
    A -- "使用" --> C
    A -- "使用" --> D
    A -- "使用" --> E
    A -- "使用" --> F
    
    style A fill:#87ceeb,stroke:#333
    style B fill:#87ceeb,stroke:#333
    style C fill:#87ceeb,stroke:#333
    style D fill:#87ceeb,stroke:#333
    style E fill:#87ceeb,stroke:#333
    style F fill:#87ceeb,stroke:#333
    
    note right of A
        核心 Express 應用實例。
        負責應用的整體設置和啟動。
    end note
    
    note right of B
        處理 GET /status 請求。
        返回服務狀態信息。
    end note
    
    note right of C
        處理 POST /codebase/flatten 請求。
        驗證輸入並調用 ServiceManager。
    end note
    
    note right of D
        處理 POST /agents/dispatch 請求。
        驗證輸入並根據 useLLM 標誌
        調用 ServiceManager 或 Python 腳本執行器。
    end note
    
    note right of E
        Express 內置的 JSON 解析中介軟體。
        自動將請求體解析為 JavaScript 對象。
    end note
    
    note right of F
        自定義錯誤處理中介軟體。
        捕獲未處理的錯誤並返回適當的響應。
    end note
```

## 服務管理器組件

```mermaid
graph TD
    subgraph "服務管理器 (ServiceManager)"
        G[runBmadCommand]
        H[runMcpScript]
        I[ensureBmadProject]
        J[程序監控邏輯]
        K[環境變數管理]
    end
    
    G -- "使用" --> J
    H -- "使用" --> J
    H -- "使用" --> K
    I -- "使用" --> J
    
    style G fill:#87ceeb,stroke:#333
    style H fill:#87ceeb,stroke:#333
    style I fill:#87ceeb,stroke:#333
    style J fill:#87ceeb,stroke:#333
    style K fill:#87ceeb,stroke:#333
    
    note right of G
        負責執行 BMAD CLI 命令。
        生成 npx bmad-method ... 程序。
        捕獲 stdout 和 stderr。
    end note
    
    note right of H
        負責執行 MCP 工具箱 Python 腳本。
        設置 PYTHONPATH 和其他環境變數。
        生成 python ... 程序。
        捕獲 stdout 和 stderr。
    end note
    
    note right of I
        確保 bmad-project 目錄存在。
        如果不存在則創建並初始化。
    end note
    
    note right of J
        處理程序生成、監控和清理。
        設置超時。
    end note
    
    note right of K
        管理傳遞給子程序的環境變數。
        例如，設置 GOOGLE_API_KEY。
    end note
```

## Python 腳本執行器組件 (llm_query_executor.py)

```mermaid
graph TD
    subgraph "Python 腳本執行器 (llm_query_executor.py)"
        L[主函數 (main)]
        M[輸入驗證]
        N[環境檢查]
        O[MCPProxy 演示]
        P[AgentHost 初始化]
        Q[查詢執行]
        R[結果輸出]
    end
    
    L -- "調用" --> M
    L -- "調用" --> N
    L -- "調用" --> O
    L -- "調用" --> P
    L -- "調用" --> Q
    L -- "調用" --> R
    
    style L fill:#98fb98,stroke:#333
    style M fill:#98fb98,stroke:#333
    style N fill:#98fb98,stroke:#333
    style O fill:#98fb98,stroke:#333
    style P fill:#98fb98,stroke:#333
    style Q fill:#98fb98,stroke:#333
    style R fill:#98fb98,stroke:#333
    
    note right of L
        腳本的入口點。
        解析命令行參數並協調其他組件。
    end note
    
    note right of M
        驗證命令行輸入。
        確保查詢字串已提供。
    end note
    
    note right of N
        檢查必要的環境變數。
        例如，GOOGLE_API_KEY。
    end note
    
    note right of O
        演示 MCPProxy 的用法（如果可用）。
        執行測試 HTTP 請求。
    end note
    
    note right of P
        從 MCP 工具箱導入並初始化 AgentHost。
        傳遞工具註冊表路徑。
    end note
    
    note right of Q
        使用 AgentHost 執行查詢。
        調用 host.search(query)。
    end note
    
    note right of R
        將結果打印到 stdout。
        Node.js 父程序將捕獲此輸出。
    end note
```