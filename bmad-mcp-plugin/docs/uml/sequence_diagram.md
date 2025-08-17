# BMAD MCP Plugin 序列圖

## 啟動服務

```mermaid
sequenceDiagram
    participant User as 用戶
    participant Plugin as BMAD MCP Plugin
    participant ServiceManager as ServiceManager
    participant ProcessManager as 程序管理 (ps-list, tree-kill)
    participant BMADService as BMAD API Service
    participant FileSystem as 檔案系統

    User->>Plugin: node manage_service.js start
    activate Plugin
    Plugin->>ServiceManager: new ServiceManager()
    ServiceManager->>ServiceManager: 初始化配置
    Plugin->>ServiceManager: serviceManager.start()
    activate ServiceManager
    ServiceManager->>ServiceManager: 檢查服務是否已在運行 (isRunning)
    ServiceManager->>ProcessManager: psList()
    activate ProcessManager
    ProcessManager-->>ServiceManager: 返回程序列表
    deactivate ProcessManager
    ServiceManager->>ServiceManager: 如果服務已在運行，則返回錯誤
    ServiceManager->>FileSystem: 檢查 bmad-api-service 目錄
    activate FileSystem
    FileSystem-->>ServiceManager: 確認目錄存在
    deactivate FileSystem
    ServiceManager->>BMADService: 生成 node server.js 程序
    activate BMADService
    ServiceManager->>ServiceManager: 設置 stdout/stderr 監聽器
    BMADService->>BMADService: 初始化並啟動 Express 伺服器
    BMADService->>ServiceManager: 輸出 "listening at http://..."
    ServiceManager->>ServiceManager: 捕獲 "listening" 消息
    ServiceManager-->>Plugin: 返回 {success: true, message: "Service started successfully.", pid: ...}
    deactivate ServiceManager
    Plugin-->>User: 輸出 JSON 結果
    deactivate Plugin
```

## 停止服務

```mermaid
sequenceDiagram
    participant User as 用戶
    participant Plugin as BMAD MCP Plugin
    participant ServiceManager as ServiceManager
    participant ProcessManager as 程序管理 (ps-list, tree-kill)
    participant BMADService as BMAD API Service

    User->>Plugin: node manage_service.js stop
    activate Plugin
    Plugin->>ServiceManager: new ServiceManager()
    ServiceManager->>ServiceManager: 初始化配置
    Plugin->>ServiceManager: serviceManager.stop()
    activate ServiceManager
    ServiceManager->>ServiceManager: 檢查服務是否正在運行 (isRunning)
    ServiceManager->>ProcessManager: psList()
    activate ProcessManager
    ProcessManager-->>ServiceManager: 返回程序列表
    deactivate ProcessManager
    ServiceManager->>ServiceManager: 如果服務未運行，則返回錯誤
    ServiceManager->>ProcessManager: treeKill(pid, 'SIGTERM')
    activate ProcessManager
    ProcessManager->>BMADService: 發送 SIGTERM 信號
    BMADService->>BMADService: 優雅地關閉
    BMADService-->>ProcessManager: 程序終止
    ProcessManager-->>ServiceManager: treeKill 回調
    deactivate ProcessManager
    ServiceManager-->>Plugin: 返回 {success: true, message: "Service stopped successfully."}
    deactivate ServiceManager
    Plugin-->>User: 輸出 JSON 結果
    deactivate Plugin
```

## 檢查狀態

```mermaid
sequenceDiagram
    participant User as 用戶
    participant Plugin as BMAD MCP Plugin
    participant ServiceManager as ServiceManager
    participant ProcessManager as 程序管理 (ps-list, pidusage)
    participant BMADService as BMAD API Service

    User->>Plugin: node manage_service.js status
    activate Plugin
    Plugin->>ServiceManager: new ServiceManager()
    ServiceManager->>ServiceManager: 初始化配置
    Plugin->>ServiceManager: serviceManager.getStatus()
    activate ServiceManager
    ServiceManager->>ServiceManager: 檢查服務是否正在運行 (isRunning)
    ServiceManager->>ProcessManager: psList()
    activate ProcessManager
    ProcessManager-->>ServiceManager: 返回程序列表
    deactivate ProcessManager
    ServiceManager->>ServiceManager: 如果服務未運行，則返回 {running: false}
    ServiceManager->>ProcessManager: pidusage(pid)
    activate ProcessManager
    ProcessManager->>BMADService: 查詢 CPU 和記憶體使用情況
    BMADService-->>ProcessManager: 返回使用情況數據
    ProcessManager-->>ServiceManager: 返回使用情況數據
    deactivate ProcessManager
    ServiceManager-->>Plugin: 返回 {running: true, pid: ..., cpu: "...", memory: "..."}
    deactivate ServiceManager
    Plugin-->>User: 輸出 JSON 結果
    deactivate Plugin
```

## 執行測試

```mermaid
sequenceDiagram
    participant User as 用戶
    participant Plugin as BMAD MCP Plugin
    participant TestRunner as TestRunner
    participant HttpClient as HTTP 客戶端 (axios)
    participant BMADService as BMAD API Service

    User->>Plugin: node manage_service.js test
    activate Plugin
    Plugin->>TestRunner: new TestRunner()
    TestRunner->>TestRunner: 初始化配置
    Plugin->>TestRunner: testRunner.runTest()
    activate TestRunner
    TestRunner->>HttpClient: axios.post(/agents/dispatch, payload)
    activate HttpClient
    HttpClient->>BMADService: HTTP POST 請求
    activate BMADService
    BMADService->>BMADService: 處理請求
    BMADService-->>HttpClient: HTTP 響應
    deactivate BMADService
    HttpClient-->>TestRunner: 返回響應
    deactivate HttpClient
    TestRunner->>TestRunner: 處理響應
    TestRunner-->>Plugin: 返回 {success: true, message: "Test completed successfully.", data: ...}
    deactivate TestRunner
    Plugin-->>User: 輸出 JSON 結果
    deactivate Plugin
```