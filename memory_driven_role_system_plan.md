# 記憶驅動的角色模板與多智體整合系統 - 詳細開發計畫

## 1. 專案概述與目標

### 1.1 專案名稱
記憶驅動的角色模板與多智體整合系統 (Memory-Driven Role Template and Multi-Agent Integration System)

### 1.2 專案目標
*   **核心目標**: 建立一個以記憶系統為核心驅動力的角色模板系統，並與 BMAD-MCP 多智體生態系統深度整合。
*   **具體目標**:
    1.  增強 MCP 記憶系統功能，提供更豐富的查詢、事件驅動和事務支持。
    2.  設計並實現一個基於記憶的角色模板系統，支持動態行為調整。
    3.  實現記憶系統與角色模板系統的深度整合，使角色能根據記憶狀態執行任務。
    4.  將該系統整合進 BMAD-MCP 多智體生態，實現智能任務分配與協作。
    5.  利用 TDD 方法確保代碼品質和可維護性。
    6.  為未來擴展（如語義搜索、圖數據庫）設計彈性架構。

## 2. 系統架構與模組設計

### 2.1 核心模組

#### 2.1.1 增強型記憶系統 (`EnhancedMCPMemorySystem`)
*   **繼承自**: `MCPStandardTool`
*   **職責**: 管理系統的持久化狀態和知識。
*   **功能增強**:
    *   **複雜查詢**: 支持按元數據、時間、重要性等多維度組合查詢。
    *   **事件驅動**: 當記憶被創建、更新、刪除時，發布事件。
    *   **事務支持**: 提供 `begin_transaction`, `commit`, `rollback` 方法。
    *   **語義搜索接口 (抽象)**: 為未來整合向量數據庫預留接口。

#### 2.1.2 角色模板定義與管理 (`RoleTemplateManager`)
*   **繼承自**: `MCPStandardTool`
*   **職責**: 管理角色模板的定義、存儲和檢索。
*   **功能**:
    *   **存儲模板**: 將角色定義存儲在記憶系統中 (`category: "roles/definitions"`)。
    *   **檢索模板**: 根據名稱或條件從記憶系統中檢索角色定義。
    *   **驗證模板**: 驗證角色定義的結構和必填字段。

#### 2.1.3 角色執行引擎 (`RoleExecutor`)
*   **職責**: 負責創建角色實例並執行其邏輯。
*   **功能**:
    *   **實例化**: 根據角色定義創建角色實例。
    *   **上下文注入**: 從記憶系統檢索上下文信息並注入到角色實例。
    *   **工具調用**: 通過 `MCPToolboxManager` 獲取並調用角色所需工具。
    *   **結果處理**: 將角色執行結果存儲回記憶系統。

#### 2.1.4 多智體協調器 (`MultiAgentCoordinator`)
*   **職責**: 與 BMAD-MCP 系統集成，負責任務分配和多角色協作。
*   **功能**:
    *   **任務路由**: 根據任務描述或記憶狀態，選擇合適的角色或角色組合。
    *   **協作管理**: 協調多個角色之間的交互和數據共享。
    *   **狀態同步**: 將協作過程中的狀態更新同步到記憶系統。

### 2.2 資料模型

#### 2.2.1 記憶條目 (Memory Entry)
*   **繼承現有結構**: `(category, key, value, metadata)`
*   **增強元數據**:
    *   `tags`: 標籤列表，便於分類和搜索。
    *   `created_by`: 創建者（角色或用戶）。
    *   `last_modified_by`: 最後修改者。
    *   `version`: 版本號，支持簡單的版本控制。

#### 2.2.2 角色模板 (Role Template)
*   **存儲於記憶系統**: `category: "roles/definitions"`
*   **結構**:
    ```json
    {
      "name": "string",
      "description": "string",
      "responsibilities": ["string"],
      "tools_needed": ["string"], 
      "interaction_mode": "string",
      "configuration": {},
      "behaviors": [
        {
          "condition": "memory_query_expression",
          "action": "string (e.g., 'adjust_priority', 'select_tool')",
          "parameters": {}
        }
      ]
    }
    ```

#### 2.2.3 角色實例 (Role Instance)
*   **生命周期**: 與任務執行周期綁定。
*   **屬性**:
    *   `template_name`: 對應的角色模板名稱。
    *   `context`: 從記憶系統注入的上下文數據。
    *   `state`: 角色實例的當前狀態（如 `idle`, `processing`, `waiting_for_input`）。

## 3. 詳細任務分解與記憶存儲

所有以下任務都將作為記憶條目存儲在 MCP 記憶系統中，`category` 為 `"project/tasks"`，`key` 為任務的唯一標識符（例如 `task_001`），`importance` 根據優先級設定。

### 3.1 階段一：記憶系統增強 (Milestone 1)

#### 任務 1.1: 實現複雜查詢構建器
*   **描述**: 開發 `QueryBuilder` 類，提供 Fluent API 來構建複雜的記憶查詢。
*   **輸入**: 查詢條件（字段、操作符、值）。
*   **輸出**: 可執行的查詢對象。
*   **存儲到記憶**:
    *   `key`: `task_memory_query_builder`
    *   `value`: 任務詳細描述、狀態、負責人
    *   `metadata.importance`: 8
    *   `metadata.assigned_to`: `Developer`

#### 任務 1.2: 實現事件驅動機制
*   **描述**: 在 `EnhancedMCPMemorySystem` 中實現觀察者模式，當記憶變更時發布事件。
*   **輸入**: 記憶變更事件（創建、更新、刪除）。
*   **輸出**: 通知所有訂閱者。
*   **存儲到記憶**:
    *   `key`: `task_memory_events`
    *   `metadata.importance`: 7

#### 任務 1.3: 實現事務支持
*   **描述**: 為 `EnhancedMCPMemorySystem` 添加事務方法。
*   **輸入**: 一系列記憶操作。
*   **輸出**: 事務提交或回滾。
*   **存儲到記憶**:
    *   `key`: `task_memory_transactions`
    *   `metadata.importance`: 6

### 3.2 階段二：角色模板系統 (Milestone 2)

#### 任務 2.1: 設計角色模板數據結構
*   **描述**: 定義角色模板的 JSON Schema。
*   **輸入**: 需求分析。
*   **輸出**: 角色模板 Schema 文件。
*   **存儲到記憶**:
    *   `key`: `task_role_template_schema`
    *   `metadata.importance`: 9

#### 任務 2.2: 實現 RoleTemplateManager 工具
*   **描述**: 開發 `RoleTemplateManager` 工具，實現存儲、檢索、驗證功能。
*   **輸入**: 角色模板定義。
*   **輸出**: 存儲/檢索結果。
*   **存儲到記憶**:
    *   `key`: `task_role_template_manager`
    *   `metadata.importance`: 8

#### 任務 2.3: 實現角色行為定義
*   **描述**: 在角色模板中定義基於記憶狀態的動態行為規則。
*   **輸入**: 行為規則定義。
*   **輸出**: 可解析的行為規則。
*   **存儲到記憶**:
    *   `key`: `task_role_behaviors`
    *   `metadata.importance`: 7

### 3.3 階段三：角色執行引擎 (Milestone 3)

#### 任務 3.1: 實現 RoleExecutor 核心邏輯
*   **描述**: 開發 `RoleExecutor`，實現實例化、上下文注入、工具調用。
*   **輸入**: 角色模板名稱、任務描述。
*   **輸出**: 角色執行結果。
*   **存儲到記憶**:
    *   `key`: `task_role_executor`
    *   `metadata.importance`: 9

#### 任務 3.2: 實現上下文注入邏輯
*   **描述**: 開發從記憶系統檢索並注入上下文的邏輯。
*   **輸入**: 角色模板、任務信息。
*   **輸出**: 注入了上下文的角色實例。
*   **存儲到記憶**:
    *   `key`: `task_context_injection`
    *   `metadata.importance`: 8

#### 任務 3.3: 實現動態行為調整
*   **描述**: 在 `RoleExecutor` 中實現根據記憶狀態調整行為的邏輯。
*   **輸入**: 角色實例、實時記憶狀態。
*   **輸出**: 調整後的執行策略。
*   **存儲到記憶**:
    *   `key`: `task_dynamic_behavior`
    *   `metadata.importance`: 7

### 3.4 階段四：多智體整合 (Milestone 4)

#### 任務 4.1: 實現 MultiAgentCoordinator
*   **描述**: 開發 `MultiAgentCoordinator`，與 BMAD API Service 集成。
*   **輸入**: 任務請求。
*   **輸出**: 分配給適當角色或角色組。
*   **存儲到記憶**:
    *   `key`: `task_multi_agent_coordinator`
    *   `metadata.importance`: 9

#### 任務 4.2: 實現任務路由邏輯
*   **描述**: 根據任務描述和記憶中的上下文，智能選擇角色。
*   **輸入**: 任務描述、系統狀態。
*   **輸出**: 選定的角色或角色列表。
*   **存儲到記憶**:
    *   `key`: `task_task_routing`
    *   `metadata.importance`: 8

#### 任務 4.3: 實現多角色協作流程
*   **描述**: 定義和實現多個角色協同完成複雜任務的流程。
*   **輸入**: 複雜任務、參與角色。
*   **輸出**: 協作結果。
*   **存儲到記憶**:
    *   `key`: `task_multi_role_collaboration`
    *   `metadata.importance`: 8

### 3.5 階段五：TDD 與測試 (持續進行)

#### 任務 5.1: 為增強記憶系統編寫單元測試
*   **描述**: 為 `EnhancedMCPMemorySystem` 的新功能編寫單元測試。
*   **輸入**: 新功能代碼。
*   **輸出**: 測試套件。
*   **存儲到記憶**:
    *   `key`: `task_test_memory_enhancements`
    *   `metadata.importance`: 6

#### 任務 5.2: 為角色模板系統編寫單元測試
*   **描述**: 為 `RoleTemplateManager` 和 `RoleExecutor` 編寫單元測試。
*   **輸入**: 角色模板系統代碼。
*   **輸出**: 測試套件。
*   **存儲到記憶**:
    *   `key`: `task_test_role_system`
    *   `metadata.importance`: 6

#### 任務 5.3: 編寫整合測試
*   **描述**: 編寫測試用例，驗證角色系統與記憶系統、BMAD 系統的整合。
*   **輸入**: 整合後的系統。
*   **輸出**: 整合測試套件。
*   **存儲到記憶**:
    *   `key`: `task_test_integration`
    *   `metadata.importance`: 7

## 4. TDD 實施計畫

### 4.1 測試驅動開發流程
1.  **編寫測試**: 在編寫任何功能代碼之前，先為該功能編寫一個失敗的測試。
2.  **運行測試**: 確認測試失敗，證明測試本身是有效的。
3.  **編寫代碼**: 編寫最少的代碼使測試通過。
4.  **運行測試**: 確認測試通過。
5.  **重構**: 在不改變外部行為的前提下，重構代碼以提高質量。
6.  **重複**: 對下一個功能重複此過程。

### 4.2 測試文件結構
*   `tests/test_toolbox/test_enhanced_memory_system.py`: 測試增強型記憶系統。
*   `tests/test_toolbox/test_role_template_manager.py`: 測試角色模板管理器。
*   `tests/test_toolbox/test_role_executor.py`: 測試角色執行引擎。
*   `tests/test_integration/test_multi_agent_integration.py`: 測試多智體整合。

## 5. MCP 工具整合計畫

### 5.1 新工具註冊
*   所有新開發的工具（`EnhancedMCPMemorySystem`, `RoleTemplateManager`, `RoleExecutor`）都必須在 `project_tools_registry.json` 中註冊。
*   確保每個工具都遵循 `MCPStandardTool` 接口。

### 5.2 與現有工具的交互
*   `RoleExecutor` 將大量依賴 `MCPToolboxManager` 來獲取和調用其他工具。
*   `MultiAgentCoordinator` 需要與 BMAD API Service 提供的 `/agents/dispatch` 端點進行交互。

## 6. 資料庫介面設計建議

### 6.1 當前 (SQLite) 與未來 (可擴展) 架構
*   **抽象層**: 定義 `IDatabaseAdapter` 抽象接口。
*   **適配器**:
    *   `SQLiteAdapter`: 當前默認實現。
    *   `PostgreSQLAdapter`: 未來生產環境備選。
    *   `VectorDBAdapter`: 未來語義搜索實現（如 Chroma, FAISS）。
    *   `GraphDBAdapter`: 未來知識圖譜實現（如 Neo4j）。
*   **工廠模式**: 使用工廠類根據配置創建相應的資料庫適配器實例。

### 6.2 資料模型分離
*   **記憶存儲 (Memory Store)**: 使用關係型資料庫 (SQLite/PostgreSQL)。
*   **語義存儲 (Semantic Store)**: 使用向量數據庫。
*   **知識存儲 (Knowledge Store)**: 使用圖數據庫。
*   **統一接口**: 通過 `UnifiedDataStore` 類對外提供統一的數據訪問接口，內部根據數據類型路由到不同的存儲。

### 6.3 連接池與 ORM
*   **連接池**: 在適配器中實現連接池管理，提高性能。
*   **ORM**: 對於複雜的關係型數據操作，考慮引入輕量級 ORM (如 SQLAlchemy Core) 簡化開發。

## 7. 下一步行動

1.  **創建任務記憶**: 將上述所有任務存儲到 MCP 記憶系統中。
2.  **啟動 TDD**: 從 `任務 1.1` 開始，按照 TDD 流程進行開發。
3.  **持續整合**: 定期將進度和結果存儲回記憶系統，供團隊成員和 AI 助手跟蹤。