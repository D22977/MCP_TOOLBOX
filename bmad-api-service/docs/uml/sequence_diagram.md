# BMAD API Service 序列圖

## 啟動服務

```mermaid
sequenceDiagram
    participant User as 用戶
    participant BMADAPIService as BMAD API Service
    participant ServiceManager as ServiceManager
    participant BMADCLI as BMAD Method CLI
    participant FileSystem as 檔案系統

    User->>BMADAPIService: node server.js
    activate BMADAPIService
    BMADAPIService->>ServiceManager: ensureBmadProject()
    activate ServiceManager
    ServiceManager->>FileSystem: 檢查 bmad-project 目錄是否存在
    FileSystem-->>ServiceManager: 回應
    ServiceManager->>FileSystem: (如果需要) 創建 bmad-project 目錄
    ServiceManager->>BMADCLI: (如果需要) 執行 bmad-method install
    activate BMADCLI
    BMADCLI-->>ServiceManager: 完成
    deactivate BMADCLI
    ServiceManager-->>BMADAPIService: 完成
    deactivate ServiceManager
    BMADAPIService->>BMADAPIService: 設置 Express 路由
    BMADAPIService->>BMADAPIService: app.listen(3000)
    BMADAPIService-->>User: 伺服器啟動於 http://localhost:3000
    deactivate BMADAPIService
```

## 調度 Agent (不使用 LLM)

```mermaid
sequenceDiagram
    participant Client as 客戶端
    participant BMADAPIService as BMAD API Service
    participant ServiceManager as ServiceManager
    participant BMADProject as BMAD 專案

    Client->>BMADAPIService: POST /agents/dispatch {agentName: "BMAD_PM", task: "Generate PRD", useLLM: false}
    activate BMADAPIService
    BMADAPIService->>BMADAPIService: 驗證請求
    BMADAPIService->>BMADAPIService: 模擬 Agent 處理
    BMADAPIService-->>Client: 回應 {agent: "BMAD_PM", task: "...", status: "dispatched"}
    deactivate BMADAPIService
```

## 調度 Agent (使用 LLM)

```mermaid
sequenceDiagram
    participant Client as 客戶端
    participant BMADAPIService as BMAD API Service
    participant ServiceManager as ServiceManager
    participant PythonScript as llm_query_executor.py
    participant MCPToolbox as MCP 工具箱
    participant LLM as Google Gemini

    Client->>BMADAPIService: POST /agents/dispatch {agentName: "BMAD_PM", task: "Generate PRD", useLLM: true}
    activate BMADAPIService
    BMADAPIService->>BMADAPIService: 驗證請求
    BMADAPIService->>BMADAPIService: 檢查 GOOGLE_API_KEY
    BMADAPIService->>ServiceManager: runMcpScript("llm_query_executor.py", ["Generate PRD"])
    activate ServiceManager
    ServiceManager->>PythonScript: 執行 Python 程序
    activate PythonScript
    PythonScript->>PythonScript: 導入 AgentHost
    PythonScript->>PythonScript: 初始化 AgentHost
    PythonScript->>MCPToolbox: (如果可用) 初始化 MCPProxy
    activate MCPToolbox
    MCPToolbox-->>PythonScript: MCPProxy 初始化完成
    deactivate MCPToolbox
    PythonScript->>LLM: 通過 AgentHost 發送查詢
    activate LLM
    LLM-->>PythonScript: 返回結果
    deactivate LLM
    PythonScript->>ServiceManager: 將結果打印到 stdout
    deactivate PythonScript
    ServiceManager->>BMADAPIService: 返回 Python 程序的 stdout
    deactivate ServiceManager
    BMADAPIService-->>Client: 回應 {agent: "BMAD_PM", task: "...", status: "completed_with_llm", result: "..."}
    deactivate BMADAPIService
```

## 扁平化程式碼庫

```mermaid
sequenceDiagram
    participant Client as 客戶端
    participant BMADAPIService as BMAD API Service
    participant ServiceManager as ServiceManager
    participant BMADCLI as BMAD Method CLI
    participant FileSystem as 檔案系統

    Client->>BMADAPIService: POST /codebase/flatten {inputDir: "...", outputFile: "..."}
    activate BMADAPIService
    BMADAPIService->>BMADAPIService: 驗證請求
    BMADAPIService->>ServiceManager: runBmadCommand("flatten", ["-i", "...", "-o", "..."])
    activate ServiceManager
    ServiceManager->>BMADCLI: 執行 npx bmad-method flatten ...
    activate BMADCLI
    BMADCLI->>FileSystem: 讀取 inputDir
    activate FileSystem
    FileSystem-->>BMADCLI: 返回檔案
    deactivate FileSystem
    BMADCLI->>FileSystem: 寫入 outputFile
    activate FileSystem
    FileSystem-->>BMADCLI: 完成
    deactivate FileSystem
    BMADCLI-->>ServiceManager: 完成
    deactivate BMADCLI
    ServiceManager->>BMADAPIService: 返回命令輸出
    deactivate ServiceManager
    BMADAPIService-->>Client: 回應 {message: "Codebase flattened successfully", ...}
    deactivate BMADAPIService
```