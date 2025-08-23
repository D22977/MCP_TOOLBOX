# Copilot 治理規範 (初版)

## 1. 概述

本文檔定義了在 MCP-BMAD 生態系統中，如何利用 Copilot (或其他外部 AI) 作為治理層來審核 Agent 行為、提供優化建議以及處理異常情況的規範。

## 2. 治理角色

Copilot 在治理層中可以扮演以下角色：

1.  **審核者 (Auditor)**: 分析系統執行日誌 (`audit_trace.json`)，識別異常模式、錯誤和潛在風險。
2.  **顧問 (Advisor)**: 基於歷史數據和最佳實踐，為 Agent 的行為和任務分配提供優化建議。
3.  **協調者 (Coordinator)**: 在複雜任務或 Agent 間衝突時，提供高層次的協調策略。
4.  **安全守護者 (Security Guardian)**: 監控系統調用，識別潛在的安全威脅或不合規操作。

## 3. 審核流程

### 3.1. 數據來源

*   **`audit_trace.json`**: 系統核心審計日誌，記錄所有 Agent 調用、工具執行、記憶讀寫等操作。
*   **`mcp_memory.db`**: 系統記憶數據庫，包含任務狀態、配置、歷史記錄等。
*   **`registry.yaml`**: 系統 Agent 和插件的配置與治理規則。

### 3.2. 審核觸發

審核可以通過以下方式觸發：

1.  **定時觸發**: `copilot_audit.py` 腳本定期運行，檢查最新的審計日誌。
2.  **事件驅動**: 當系統檢測到特定事件 (如錯誤率上升、任務失敗) 時，主動調用 `copilot_audit.py`。
3.  **手動觸發**: 開發者或管理員手動運行審核腳本。

### 3.3. 審核任務

`copilot_audit.py` 腳本的職責包括：

1.  **讀取日誌**: 從 `audit_trace.json` 或數據庫中讀取指定時間段或事件的審計數據。
2.  **格式化數據**: 將原始審計數據整理成 Copilot 易於理解的格式 (如 Markdown 表格、JSON 結構)。
3.  **調用 Copilot**: 將格式化後的數據和審核請求 (例如："請分析這些日誌，找出可能的錯誤模式") 通過 CLI 或 API 發送給 Copilot。
4.  **接收建議**: 接收 Copilot 返回的分析結果和建議。
5.  **執行建議**: 根據 Copilot 的建議執行相應操作，例如：
    *   記錄警告或錯誤到系統日誌。
    *   更新 `registry.yaml` 中的配置或治理規則。
    *   觸發告警通知。
    *   自動修復某些已知問題 (需謹慎實現)。

## 4. 治理規則示例

`registry.yaml` 中定義的治理規則可以與 Copilot 的審核能力結合：

*   **規則 `human_review_on_error`**:
    *   **描述**: 當 Agent 執行出錯時，記錄錯誤並通知人工審核。
    *   **Copilot 審核**: Copilot 可以分析錯誤日誌，判斷是否為偶發錯誤、配置問題還是代碼缺陷，並提供初步診斷和修復建議。

*   **規則 `log_error`**:
    *   **描述**: 僅記錄錯誤。
    *   **Copilot 審核**: Copilot 可以進行趨勢分析，如果某類錯誤頻繁出現，即使規則是 `log_error`，Copilot 也可以建議提升其優先級或修改處理方式。

## 5. 與 Conductor 的關係 (未來展望)

如果未來引入 `conductor-oss/conductor` 作為底層工作流引擎：

*   **Conductor** 負責執行穩定、確定性的任務流程。
*   **Copilot** 通過 `copilot_bridge.py` 和 `copilot_audit.py` 來定義、優化和審核這些流程。
*   `registry.yaml` 可以擴展，包含 Conductor 工作流的 ID 與 Agent/任務的映射關係。
*   Copilot 可以生成或修改 Conductor 的工作流定義 (JSON)，並提交給 Conductor 執行。

## 6. 安全與隱私

*   **數據最小化**: 傳遞給 Copilot 的審計數據應經過脫敏處理，只包含必要的信息。
*   **訪問控制**: 確保只有授權的腳本和人員可以觸發 Copilot 審核。
*   **審計跟踪**: 對 Copilot 的審核請求和建議本身也應被記錄和審計。