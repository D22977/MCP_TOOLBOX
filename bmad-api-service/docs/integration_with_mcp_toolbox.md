# 與 MCP 工具箱的整合 (更新版)

## 概述

BMAD API 服務旨在與 MCP 工具箱深度整合。這種整合使 BMAD Agents 能夠利用由 MCP 工具箱管理的標準化工具集，包括 LLM 功能、記憶系統和網路代理。

## 目前的整合

### 1. LLM 查詢執行

`/agents/dispatch` 端點可以將任務調度到 BMAD Agents，並可選擇通過 MCP 工具箱使用 LLM。
當 `useLLM=true` 時，API 服務會調用 `mcp-scripts/llm_query_executor.py` Python 腳本。

### 2. Python 腳本執行

該服務使用一個輔助函數 `runMcpScript` 來執行位於 `mcp-scripts` 目錄中的 Python 腳本。此函數設置必要的環境變數，包括 `GOOGLE_API_KEY`、`MCP_API_KEY_GOOGLE_GEMINI` (供 MCPProxy 使用) 和 `PYTHONPATH`。

### 3. `llm_query_executor.py`

此腳本在 Node.js 服務和 MCP 工具箱的功能之間充當橋樑。它接收一個查詢，初始化 MCP 工具箱環境，並執行任務。

#### 腳本功能

1.  **輸入驗證**: 檢查是否提供了查詢字串。
2.  **環境檢查**: 檢查 `GOOGLE_API_KEY` 環境變數是否已設置（`AgentHost` 所需）。
3.  **示範 MCPProxy**: 如果可用，初始化 `MCPProxy` 並進行測試調用。
4.  **初始化 AgentHost**: 從 MCP 工具箱導入 `AgentHost` 並初始化它 (注意：當前版本的 MCP Toolbox 中 `AgentHost` 並未實現，此腳本主要作為整合示範)。
5.  **執行查詢**: 使用 `host.search(query)` 執行查詢 (注意：當前版本的 MCP Toolbox 中 `AgentHost` 並未實現)。
6.  **輸出結果**: 將結果打印到 stdout，Node.js 將捕獲此輸出。

#### 已識別的問題和改進

在我們之前的測試中，發現 `llm_query_executor.py` 存在一些問題，特別是與 Python 模組導入路徑相關的問題。我們已經修改了腳本以解決這些問題：

```python
# 在 llm_query_executor.py 的導入部分
try:
    # 添加 MCP_Toolbox 目錄到 sys.path
    mcp_toolbox_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'MCP_Toolbox'))
    if mcp_toolbox_path not in sys.path:
        sys.path.insert(0, mcp_toolbox_path)
    
    # 從 MCP_Toolbox 導入標準工具和網路代理
    from core.mcp_standard_tool import MCPStandardTool # 導入標準接口
    from core.network.mcp_proxy import MCPProxy, MCPProxyError # 導入網路代理
except ImportError as e:
    print(f"Error importing MCP components: {e}", file=sys.stderr)
    sys.exit(1)
```

這項修改確保了腳本能夠正確找到並導入 MCP Toolbox 的核心組件。

## 計畫的整合與改進

### 1. 深化工具調用

未來的整合將不僅限於 LLM 查詢。`llm_query_executor.py` 或類似的腳本將被擴展，以支持調用 MCP Toolbox 中註冊的任何標準工具（如 `database_manager`, `mcp_memory_system` 等）。

### 2. 利用 MCPMemorySystem

在 BMAD API Service 中集成 MCP Toolbox 的 `MCPMemorySystem`，實現 Agent 執行歷史、狀態和上下文的持久化和恢復。

### 3. 配置

允許在 BMAD API 服務的環境中配置 API 金鑰（例如，`GOOGLE_API_KEY`）。這可以通過 `.env` 檔案或環境變數來完成。

## 整合流程圖 (更新版)

```mermaid
sequenceDiagram
    participant Client as 客戶端
    participant BMAD_API as BMAD API 服務
    participant MCP_Toolbox as MCP 工具箱 (Python)
    participant LLM as LLM (Google Gemini)

    Client->>BMAD_API: POST /agents/dispatch {agentName, task, useLLM: true}
    activate BMAD_API
    BMAD_API->>BMAD_API: 驗證請求和環境變數 (GOOGLE_API_KEY)
    
    BMAD_API->>MCP_Toolbox: 執行 llm_query_executor.py 腳本
    activate MCP_Toolbox
    
    MCP_Toolbox->>MCP_Toolbox: 設置 PYTHONPATH 和環境變數
    MCP_Toolbox->>MCP_Toolbox: 導入 MCPStandardTool, MCPProxy
    MCP_Toolbox->>MCP_Toolbox: 初始化 MCPProxy (如果可用)
    MCP_Toolbox->>MCP_Toolbox: (未來) 初始化 AgentHost 或直接使用工具
    
    alt 如果有 LLM 查詢 (當前版本未實現)
        MCP_Toolbox->>LLM: 通過 AgentHost 向 LLM 發送查詢
        activate LLM
        LLM-->>MCP_Toolbox: 返回查詢結果
        deactivate LLM
    end
    
    MCP_Toolbox->>BMAD_API: 將結果打印到 stdout
    deactivate MCP_Toolbox
    
    BMAD_API->>Client: 返回 LLM 結果
    deactivate BMAD_API
```

## 使用 MCP 工具進行檔案管理

為了符合專案開發原則並確保檔案與資料庫的關聯性，我們將使用 MCP 工具箱提供的工具來建立和管理所有文檔。

### 檔案管理策略

1.  **使用 MCP 工具**: 所有文檔創建和修改都將通過 MCP 工具箱的工具進行 (未來可以開發專門的檔案管理工具)。
2.  **記憶系統追蹤**: 每個文檔的路徑、創建時間、修改時間和元數據都將存儲在 MCP 工具箱的記憶系統中。
3.  **標準化**: 所有新創建或整合的 Python 代碼將遵循 PEP 8 規範，確保程式碼的可讀性和可維護性。

### 實施步驟

1.  **初始化**: 在 `server.js` 中，通過 `runMcpScript` 調用 Python 腳本與 MCP Toolbox 交互。
2.  **創建文檔**: 使用 Python 腳本和 MCP Toolbox 工具創建 `docs` 目錄和其中的文件。
3.  **記錄元數據**: 在創建或修改文件時，使用 MCP 記憶系統記錄相關的元數據。