# MCP 工具箱模組重構計畫 (Module Refactor Plan)

## 1. 概述

本文件旨在定義 MCP 工具箱核心模組的重構計畫，以解決現有的循環導入問題、提升模組化程度、增強可測試性和可維護性。

## 2. 目標

- **消除循環導入**: 通過清晰的模組分層和依賴管理，消除 `MCPMemorySystem` 與其他工具之間的循環導入。
- **提升模組化**: 將大型模組拆分為更小、更專注的組件。
- **增強可測試性**: 通過依賴注入和接口隔離，使單元測試更容易。
- **改善可維護性**: 通過清晰的職責分離和文檔，使代碼更易於理解和修改。

## 3. 核心模組重構策略

### 3.1 `MCPMemorySystem` 模組重構

#### 當前問題
- `MCPMemorySystem` 與其他工具（如 `database_manager`, `excel_processor`）存在循環導入。
- `log_action` 方法直接依賴於工具實例，導致 tightly coupled。

#### 重構方案
1.  **分層架構**:
    -   `memory_core.py`: 核心資料結構和儲存邏輯，不依賴任何工具。
    -   `memory_interface.py`: 定義 `MCPMemorySystem` 的公共 API 接口。
    -   `memory_logger.py`: 專門處理日誌記錄邏輯，接收 `MCPMemorySystem` 實例作為參數。
    -   `mcp_memory_system.py`: 整合以上組件，實現 `MCPStandardTool` 接口。

2.  **延遲導入**:
    -   在 `memory_logger.py` 的 `log_action` 函數內部導入需要的工具：
        ```python
        # memory_logger.py
        def log_action(memory_system, action, details):
            # 延遲導入工具
            from tools.database_manager import DatabaseManager
            from tools.excel_processor import ExcelProcessor
            # ... 其他需要的工具
            
            # 執行日誌記錄邏輯
            # ...
        ```

3.  **型別提示**:
    -   使用字串型別提示來避免導入時的解析錯誤：
        ```python
        # memory_interface.py
        from typing import TYPE_CHECKING
        
        if TYPE_CHECKING:
            from tools.mcp_memory_system import MCPMemorySystem
            
        def some_function(memory: 'MCPMemorySystem'):
            # ...
        ```

### 3.2 `AgentHost` 初始化參數標準化

#### 當前問題
- `AgentHost` 的 `__init__` 方法簽名不一致，導致在不同地方調用時傳入不支援的參數。

#### 重構方案
1.  **使用 `@dataclass` 或 `pydantic.BaseModel`**:
    -   定義一個 `AgentHostConfig` 資料類別來封裝所有初始化參數。
    -   在 `AgentHost.__init__` 中使用 `**kwargs` 接收參數，並根據 `AgentHostConfig` 進行驗證和賦值。

2.  **版本標記與日誌**:
    -   在 `AgentHost.__init__` 中加入版本資訊和詳細的日誌輸出，方便追蹤和除錯。

### 3.3 `OllamaMCP` 模型處理邏輯統一

#### 當前問題
- `OllamaMCP` 工具在處理模型列表和模型調用時，對於模型資訊的格式處理不一致。

#### 重構方案
1.  **統一模型資料結構**:
    -   創建一個 `OllamaModelInfo` 資料類別或函數 `extract_model_tag` 來標準化模型資訊的處理。

2.  **封裝模型選擇邏輯**:
    -   在 `OllamaMCP` 內部封裝模型選擇邏輯，避免在外部重複處理。

## 4. 開發流程與規範

### 4.1 開發流程
1.  **創建特性分支**: 為每個重構任務創建獨立的 Git 分支。
2.  **單元測試**: 為每個重構的組件編寫單元測試，確保功能不變。
3.  **集成測試**: 在本地環境中運行集成測試，確保重構後的組件能與其他模組正確協作。
4.  **代碼審查**: 提交 Pull Request 進行代碼審查。
5.  **合併**: 審查通過後合併到主分支。

### 4.2 編碼規範
-   遵循 PEP 8 編碼風格。
-   使用型別提示。
-   添加 docstring 說明函數和類別的用途、參數和返回值。
-   使用 pylint 或 flake8 進行代碼品質檢查。

## 5. 風險與緩解措施

### 5.1 風險
-   重構過程中可能引入新的 bug。
-   重構可能影響現有的依賴關係。

### 5.2 緩解措施
-   編寫全面的單元測試和集成測試。
-   進行充分的手動測試。
-   分階段合併，避免一次性引入大量變更。

## 6. 驗收標準

-   所有單元測試通過。
-   所有集成測試通過。
-   `MCP_Toolbox/setup.py` 能成功註冊所有工具。
-   `mcp-cli.py` 能正常運行並顯示所有工具。
-   `llm_health_check.py` 能正確檢查所有 LLM 服務。
-   `bmad-api-service` 能成功調用 AgentHost。