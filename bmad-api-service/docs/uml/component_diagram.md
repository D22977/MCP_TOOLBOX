# BMAD API Service 組件圖

```mermaid
componentDiagram
    package "BMAD API Service (Node.js)" {
        component [BMAD API Service] as bmad_api
        component [Service Manager] as service_manager
        component [Test Runner] as test_runner
        component [Logger] as logger
        component [Config] as config
    }
    
    package "外部系統" {
        component [BMAD Method CLI] as bmad_cli
        component [MCP Toolbox (Python)] as mcp_toolbox
        component [Google Gemini] as gemini
        component [Client Applications] as clients
    }
    
    bmad_api --> service_manager : 使用
    bmad_api --> test_runner : 使用
    bmad_api --> logger : 使用
    bmad_api --> config : 使用
    service_manager --> bmad_cli : 執行命令
    service_manager --> mcp_toolbox : 執行腳本
    mcp_toolbox --> gemini : API 請求
    clients --> bmad_api : HTTP 請求
    
    note right of bmad_api
        核心 Express 應用。
        處理 HTTP 請求和響應。
        管理應用生命週期。
    end note
    
    note right of service_manager
        管理與外部程序的交互。
        執行 BMAD CLI 命令。
        執行 MCP Python 腳本。
    end note
    
    note right of test_runner
        執行針對 API 的自動化測試。
    end note
    
    note right of mcp_toolbox
        提供 LLM 整合和工具。
        包含 AgentHost 和 MCPProxy。
    end note
```