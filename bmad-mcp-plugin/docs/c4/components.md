# BMAD MCP Plugin 組件圖 (C3)

## 主應用組件

```mermaid
graph TD
    subgraph "主應用 (manage_service.js)"
        A[main 函數]
        B[命令行參數解析]
        C[ServiceManager 實例化]
        D[TestRunner 實例化]
        E[命令路由]
    end
    
    A -- "調用" --> B
    A -- "創建" --> C
    A -- "創建" --> D
    A -- "調用" --> E
    E -- "根據命令調用" --> C
    E -- "根據命令調用" --> D
    
    style A fill:#87ceeb,stroke:#333
    style B fill:#87ceeb,stroke:#333
    style C fill:#87ceeb,stroke:#333
    style D fill:#87ceeb,stroke:#333
    style E fill:#87ceeb,stroke:#333
    
    note right of A
        應用程序的入口點。
        控制整體流程。
    end note
    
    note right of B
        解析 process.argv 以獲取用戶命令。
    end note
    
    note right of C
        創建 ServiceManager 實例以管理 BMAD API 服務。
    end note
    
    note right of D
        創建 TestRunner 實例以執行測試。
    end note
    
    note right of E
        根據解析的命令，將任務委派給
        ServiceManager 或 TestRunner。
    end note
```

## 服務管理器組件

```mermaid
graph TD
    subgraph "服務管理器 (ServiceManager)"
        F[start 方法]
        G[stop 方法]
        H[isRunning 方法]
        I[getStatus 方法]
        J[程序查找邏輯]
        K[程序生成邏輯]
        L[程序終止邏輯]
        M[資源監控邏輯]
        N[日誌記錄邏輯]
    end
    
    F -- "使用" --> K
    F -- "使用" --> J
    F -- "使用" --> N
    G -- "使用" --> L
    G -- "使用" --> J
    G -- "使用" --> N
    H -- "使用" --> J
    I -- "使用" --> J
    I -- "使用" --> M
    K -- "生成" --> K1[Node.js 子程序]
    L -- "終止" --> L1[外部程序]
    J -- "查找" --> J1[程序列表]
    M -- "監控" --> M1[程序資源]
    
    style F fill:#87ceeb,stroke:#333
    style G fill:#87ceeb,stroke:#333
    style H fill:#87ceeb,stroke:#333
    style I fill:#87ceeb,stroke:#333
    style J fill:#87ceeb,stroke:#333
    style K fill:#87ceeb,stroke:#333
    style L fill:#87ceeb,stroke:#333
    style M fill:#87ceeb,stroke:#333
    style N fill:#87ceeb,stroke:#333
    style K1 fill:#ffe4c4,stroke:#333
    style L1 fill:#ffe4c4,stroke:#333
    style J1 fill:#ffe4c4,stroke:#333
    style M1 fill:#ffe4c4,stroke:#333
    
    note right of F
        啟動 BMAD API 服務。
        首先檢查是否已在運行。
        如果未運行，則生成新的程序。
    end note
    
    note right of G
        停止 BMAD API 服務。
        查找運行中的程序並終止它。
    end note
    
    note right of H
        檢查 BMAD API 服務是否正在運行。
        通過查找程序列表實現。
    end note
    
    note right of I
        獲取 BMAD API 服務的狀態。
        包括是否運行以及資源使用情況。
    end note
    
    note right of J
        使用 ps-list 庫查找與配置的
        processKeyword 匹配的程序。
    end note
    
    note right of K
        使用 child_process.spawn 生成
        BMAD API 服務的 Node.js 程序。
    end note
    
    note right of L
        使用 tree-kill 庫終止程序
        及其所有子程序。
    end note
    
    note right of M
        使用 pidusage 庫獲取程序的
        CPU 和記憶體使用情況。
    end note
    
    note right of N
        使用插件的日誌記錄器記錄操作。
    end note
```

## 測試運行器組件

```mermaid
graph TD
    subgraph "測試運行器 (TestRunner)"
        O[runTest 方法]
        P[HTTP 請求邏輯]
        Q[響應處理邏輯]
        R[錯誤處理邏輯]
        S[日誌記錄邏輯]
    end
    
    O -- "調用" --> P
    O -- "調用" --> Q
    O -- "調用" --> R
    O -- "調用" --> S
    P -- "發送" --> P1[HTTP POST 請求]
    P1 -- "請求發送到" --> P2[BMAD API 服務 /agents/dispatch]
    Q -- "處理" --> Q1[HTTP 響應]
    R -- "處理" --> R1[HTTP 錯誤或異常]
    
    style O fill:#87ceeb,stroke:#333
    style P fill:#87ceeb,stroke:#333
    style Q fill:#87ceeb,stroke:#333
    style R fill:#87ceeb,stroke:#333
    style S fill:#87ceeb,stroke:#333
    style P1 fill:#ffe4c4,stroke:#333
    style P2 fill:#ffe4c4,stroke:#333
    style Q1 fill:#ffe4c4,stroke:#333
    style R1 fill:#ffe4c4,stroke:#333
    
    note right of O
        執行預定義的測試。
        向 BMAD API 服務發送請求。
    end note
    
    note right of P
        使用 Axios 庫發送 HTTP POST 請求
        到 BMAD API 服務的 /agents/dispatch 端點。
    end note
    
    note right of Q
        處理來自 API 的成功響應。
        解析 JSON 數據。
    end note
    
    note right of R
        處理 HTTP 錯誤（如 500）或
        網絡錯誤（如超時、連接失敗）。
    end note
    
    note right of S
        使用插件的日誌記錄器記錄測試過程
        和結果。
    end note
```