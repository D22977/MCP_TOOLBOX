# BMAD API Service 類別圖

```mermaid
classDiagram
    class ExpressApp {
        +use(middleware)
        +get(path, callback)
        +post(path, callback)
        +listen(port, callback)
    }
    
    class BMADAPIService {
        -expressApp : ExpressApp
        -port : number
        +start()
        +stop()
    }
    
    class ServiceManager {
        +runBmadCommand(command, args) Promise~Object~
        +runMcpScript(scriptName, args, envVars) Promise~Object~
        +ensureBmadProject() Promise~void~
    }
    
    class TestRunner {
        +runTest(payload) Promise~Object~
    }
    
    class Logger {
        +info(message)
        +error(message)
        +debug(message)
    }
    
    class Config {
        +service : Object
        +test : Object
        +logs : Object
    }
    
    class AgentHost {
        -registryPath : string
        +search(query) Promise~string~
    }
    
    class MCPProxy {
        +get(url) Promise~Object~
    }
    
    BMADAPIService --> ExpressApp : uses
    BMADAPIService --> ServiceManager : uses
    BMADAPIService --> Logger : uses
    ServiceManager --> AgentHost : creates/uses
    ServiceManager --> MCPProxy : creates/uses
    TestRunner --> Logger : uses
    ServiceManager --> Logger : uses
    BMADAPIService --> Config : uses
    
    note right of BMADAPIService
        主應用程式類別。
        負責初始化 Express 應用，
        設置路由和中介軟體，
        並管理服務生命週期。
    end note
    
    note right of ServiceManager
        服務管理器類別。
        負責執行 BMAD 命令和 MCP 腳本，
        管理子程序。
    end note
    
    note right of TestRunner
        測試運行器類別。
        負責向 BMAD API 發送測試請求
        並驗證響應。
    end note
    
    note right of AgentHost
        MCP 工具箱中的類別。
        負責與 LLM 互動並執行搜索。
    end note
    
    note right of MCPProxy
        MCP 工具箱中的類別。
        負責通過代理發出 HTTP 請求。
    end note
```