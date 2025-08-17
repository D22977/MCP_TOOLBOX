# BMAD MCP Plugin 類別圖

```mermaid
classDiagram
    class BMADMCPPlugin {
        +main()
    }
    
    class ServiceManager {
        -serviceConfig : Object
        -servicePath : string
        -serviceScript : string
        -processKeyword : string
        +start() Promise~Object~
        +stop() Promise~Object~
        +isRunning() Promise~Object~
        +getStatus() Promise~Object~
    }
    
    class TestRunner {
        -testConfig : Object
        +runTest(payload) Promise~Object~
    }
    
    class Logger {
        +pluginLogger : winston.Logger
        +logWithMcpMemory(level, message, meta)
    }
    
    class Config {
        +service : Object
        +test : Object
        +logs : Object
    }
    
    class PsList {
        +default() Promise~Array~
    }
    
    class TreeKill {
        +default(pid, signal, callback)
    }
    
    class Axios {
        +post(url, data, config) Promise~Object~
    }
    
    BMADMCPPlugin --> ServiceManager : 使用
    BMADMCPPlugin --> TestRunner : 使用
    BMADMCPPlugin --> Logger : 使用
    BMADMCPPlugin --> Config : 使用
    ServiceManager --> PsList : 使用
    ServiceManager --> TreeKill : 使用
    ServiceManager --> Logger : 使用
    TestRunner --> Axios : 使用
    TestRunner --> Logger : 使用
    
    note right of BMADMCPPlugin
        主應用程式入口點。
        解析命令行參數並將任務委派給
        ServiceManager 或 TestRunner。
    end note
    
    note right of ServiceManager
        負責管理 BMAD API Service 的生命週期。
        包括啟動、停止、檢查狀態。
    end note
    
    note right of TestRunner
        負責執行針對 BMAD API Service 的自動化測試。
        向 /agents/dispatch 端點發送請求。
    end note
    
    note right of PsList
        外部庫，用於列出正在運行的程序。
    end note
    
    note right of TreeKill
        外部庫，用於終止程序及其子程序。
    end note
    
    note right of Axios
        外部庫，用於發出 HTTP 請求。
    end note
```