# BMAD MCP Plugin 組件圖

```mermaid
componentDiagram
    package "BMAD MCP Plugin (Node.js)" {
        component [BMAD MCP Plugin] as plugin
        component [Service Manager] as service_manager
        component [Test Runner] as test_runner
        component [Logger] as logger
        component [Config] as config
    }
    
    package "外部庫" {
        component [ps-list] as ps_list
        component [tree-kill] as tree_kill
        component [pidusage] as pidusage
        component [axios] as axios
        component [winston] as winston
    }
    
    package "外部系統" {
        component [BMAD API Service] as bmad_api
        component [File System] as file_system
        component [User/CLI] as user
    }
    
    plugin --> service_manager : 使用
    plugin --> test_runner : 使用
    plugin --> logger : 使用
    plugin --> config : 使用
    service_manager --> ps_list : 使用
    service_manager --> tree_kill : 使用
    service_manager --> pidusage : 使用
    service_manager --> logger : 使用
    test_runner --> axios : 使用
    test_runner --> logger : 使用
    logger --> winston : 使用
    plugin --> user : 命令行交互
    service_manager --> bmad_api : 程序管理
    service_manager --> file_system : 檔案操作
    test_runner --> bmad_api : HTTP 請求
    
    note right of plugin
        主應用程式。
        解析命令行參數。
        協調 ServiceManager 和 TestRunner。
    end note
    
    note right of service_manager
        管理 BMAD API Service 的生命週期。
        負責啟動、停止和監控服務程序。
    end note
    
    note right of test_runner
        執行自動化測試。
        向 BMAD API Service 發送 HTTP 請求。
    end note
    
    note right of ps_list
        列出正在運行的程序。
    end note
    
    note right of tree_kill
        終止程序及其子程序。
    end note
    
    note right of pidusage
        獲取程序的資源使用情況 (CPU, 記憶體)。
    end note
    
    note right of axios
        發出 HTTP 請求。
    end note
```