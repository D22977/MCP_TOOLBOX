# Requirements Document

## Introduction

Excel 報表轉換器是一套專為處理日、週、月報表的自動化系統。系統能夠智能識別報表類型、解析 Excel 檔案內容、進行格式比對與動態調整，並提供基於範本的報表生成功能。核心目標是建立一個完整的報表處理管道，確保輸入與輸出資料的完整性和一致性。

## Requirements

### Requirement 1

**User Story:** 作為報表管理員，我希望系統能自動識別不同類型的 Excel 報表，以便進行分類處理。

#### Acceptance Criteria

1. WHEN 檔案名稱包含 "_write.xlsx" THEN 系統 SHALL 識別為日報表
2. WHEN 檔案名稱包含「週」或 "week" THEN 系統 SHALL 識別為週報表  
3. WHEN 檔案名稱包含「月」或 "month" THEN 系統 SHALL 識別為月報表
4. WHEN 檔案類型無法識別 THEN 系統 SHALL 標記為 "unknown" 並記錄警告

### Requirement 2

**User Story:** 作為資料處理人員，我希望系統能完整保存所有 Excel 檔案的原始資料和格式資訊，以便後續重新生成相同格式的報表。

#### Acceptance Criteria

1. WHEN 處理 Excel 檔案 THEN 系統 SHALL 擷取所有儲存格的數值、公式和樣式資訊
2. WHEN 儲存格包含樣式 THEN 系統 SHALL 記錄字體、顏色、邊框、填充等完整格式資訊
3. WHEN 檔案包含多個工作表 THEN 系統 SHALL 處理每個工作表並記錄其結構
4. WHEN 資料儲存完成 THEN 系統 SHALL 計算並儲存檔案雜湊值用於重複檢測

### Requirement 3

**User Story:** 作為系統管理員，我希望能管理報表範本，以便進行格式比對和標準化處理。

#### Acceptance Criteria

1. WHEN 註冊新範本 THEN 系統 SHALL 解析範本結構並儲存欄位位置資訊
2. WHEN 範本註冊完成 THEN 系統 SHALL 計算範本雜湊值並建立版本記錄
3. WHEN 查詢範本 THEN 系統 SHALL 根據報表類型返回對應的活躍範本
4. WHEN 範本更新 THEN 系統 SHALL 保留舊版本並標記新版本為活躍狀態

### Requirement 4

**User Story:** 作為資料分析師，我希望系統能自動比對輸入檔案與標準範本的差異，以便了解格式變化。

#### Acceptance Criteria

1. WHEN 輸入檔案與範本比對 THEN 系統 SHALL 檢測缺失欄位、額外欄位和位置變更
2. WHEN 發現格式差異 THEN 系統 SHALL 記錄差異類型、欄位名稱和位置資訊
3. WHEN 差異記錄完成 THEN 系統 SHALL 儲存比對結果到 format_differences 表
4. WHEN 格式完全匹配 THEN 系統 SHALL 標記 format_matched 為 TRUE

### Requirement 5

**User Story:** 作為報表處理人員，我希望系統能自動處理格式差異，確保資料完整性。

#### Acceptance Criteria

1. WHEN 檢測到缺失欄位 THEN 系統 SHALL 自動插入空白欄位並記錄插入操作
2. WHEN 檢測到額外欄位 THEN 系統 SHALL 保留額外欄位並記錄其位置
3. WHEN 欄位位置變更 THEN 系統 SHALL 調整位置對應並記錄變更
4. WHEN 插入操作完成 THEN 系統 SHALL 更新 inserted_fields 欄位記錄所有變更

### Requirement 6

**User Story:** 作為財務人員，我希望系統能根據填報日期自動計算對應的契約版本和金額。

#### Acceptance Criteria

1. WHEN 填報日期 <= 2024/03/26 THEN 系統 SHALL 設定契約版本為 V1，金額為 259,250,000
2. WHEN 填報日期在 2024/03/27 到 2025/05/19 之間 THEN 系統 SHALL 設定契約版本為 V2，金額為 259,055,906
3. WHEN 填報日期 >= 2025/05/20 THEN 系統 SHALL 設定契約版本為 V3，金額為 259,250,000
4. WHEN 填報日期無效或缺失 THEN 系統 SHALL 使用預設值並記錄警告

### Requirement 7

**User Story:** 作為報表編輯人員，我希望系統能處理不同報表類型的欄位轉換需求。

#### Acceptance Criteria

1. WHEN 處理週報表 THEN 系統 SHALL 將「填報人員」欄位轉換為「工地負責人」
2. WHEN 處理月報表 THEN 系統 SHALL 將「填報人員」欄位轉換為「工地負責人」
3. WHEN 處理日報表 THEN 系統 SHALL 保持所有欄位名稱不變
4. WHEN 欄位轉換完成 THEN 系統 SHALL 記錄轉換操作到資料庫

### Requirement 8

**User Story:** 作為系統操作員，我希望能處理重複檔案，避免資料覆蓋。

#### Acceptance Criteria

1. WHEN 檢測到重複檔案雜湊 THEN 系統 SHALL 自動重新命名檔案
2. WHEN 重新命名檔案 THEN 系統 SHALL 在檔名後加入遞增數字 (如 _1, _2)
3. WHEN 重複檔案處理完成 THEN 系統 SHALL 更新 duplicate_count 計數器
4. WHEN 儲存重複檔案 THEN 系統 SHALL 保持原始檔案和新檔案的完整記錄

### Requirement 9

**User Story:** 作為報表生成人員，我希望能基於範本和資料庫資料生成標準格式的報表。

#### Acceptance Criteria

1. WHEN 選擇範本和資料 THEN 系統 SHALL 將資料庫資料填入對應的範本位置
2. WHEN 填入資料 THEN 系統 SHALL 保持原始範本的所有樣式和格式
3. WHEN 生成多工作表報表 THEN 系統 SHALL 正確處理每個工作表的資料
4. WHEN 報表生成完成 THEN 系統 SHALL 輸出與原始格式一致的 Excel 檔案

### Requirement 10

**User Story:** 作為系統使用者，我希望有命令列工具來執行各種報表處理操作。

#### Acceptance Criteria

1. WHEN 執行檔案處理命令 THEN 系統 SHALL 提供進度顯示和狀態回饋
2. WHEN 執行批次處理 THEN 系統 SHALL 處理指定目錄下的所有符合條件的檔案
3. WHEN 執行查詢命令 THEN 系統 SHALL 支援多種查詢條件和輸出格式
4. WHEN 命令執行失敗 THEN 系統 SHALL 提供詳細的錯誤訊息和建議解決方案

### Requirement 11

**User Story:** 作為開發人員，我希望使用 Git 進行版本控制，以便追蹤程式碼變更和協作開發。

#### Acceptance Criteria

1. WHEN 初始化專案 THEN 系統 SHALL 建立 Git 儲存庫並設定適當的 .gitignore 檔案
2. WHEN 程式碼變更 THEN 系統 SHALL 支援標準的 Git 工作流程（add, commit, push, pull）
3. WHEN 建立功能分支 THEN 系統 SHALL 支援分支管理和合併操作
4. WHEN 發布版本 THEN 系統 SHALL 使用 Git 標籤標記版本號

### Requirement 12

**User Story:** 作為系統整合人員，我希望透過多個專門的 MCP (Model Context Protocol) 工具來存取報表處理功能，以便在 Kiro 環境中進行模組化操作。

#### Acceptance Criteria

1. WHEN 系統部署 THEN 系統 SHALL 強制使用以下 MCP 工具：
   - **filesystem** MCP：檔案系統操作（建立目錄、檔案管理）
   - **sqlite** MCP：資料庫操作（建立表格、查詢、更新）
   - **excel-processor** MCP：Excel 檔案解析和處理
   - **template-manager** MCP：範本管理和比對
   - **format-comparator** MCP：格式差異檢測和記錄
   - **contract-calculator** MCP：契約版本和金額計算
   - **field-transformer** MCP：欄位轉換和映射
   - **report-generator** MCP：基於範本的報表生成
   - **git** MCP：版本控制操作
   - **logging** MCP：系統日誌和錯誤記錄
   - **validation** MCP：資料驗證和完整性檢查
   - **batch-processor** MCP：批次檔案處理

2. WHEN 執行任何系統功能 THEN 系統 SHALL 強制透過對應的 MCP 工具執行
3. WHEN MCP 工具不可用 THEN 系統 SHALL 拒絕執行對應功能並報告錯誤
4. WHEN 系統初始化 THEN 系統 SHALL 驗證所有必要的 MCP 工具都已正確配置

### Requirement 13

**User Story:** 作為系統使用者，我希望系統能記住處理過程中的上下文資訊，以便提供連續性的操作體驗。

#### Acceptance Criteria

1. WHEN 處理多個相關檔案 THEN 系統 SHALL 記住之前的處理結果和設定
2. WHEN 使用者進行查詢 THEN 系統 SHALL 記住查詢條件和結果以供後續參考
3. WHEN 範本匹配失敗 THEN 系統 SHALL 記住失敗原因並在後續操作中提供建議
4. WHEN 會話結束 THEN 系統 SHALL 將重要的上下文資訊持久化到資料庫
5. WHEN 會話重新開始 THEN 系統 SHALL 能夠恢復相關的上下文資訊

### Requirement 14

**User Story:** 作為開發人員，我希望系統遵循 Python 開發規範，以便確保程式碼品質和可維護性。

#### Acceptance Criteria

1. WHEN 編寫程式碼 THEN 系統 SHALL 遵循 PEP 8 程式碼風格規範
2. WHEN 定義函數和類別 THEN 系統 SHALL 提供完整的 docstring 文件
3. WHEN 處理例外 THEN 系統 SHALL 使用適當的例外處理機制和自訂例外類別
4. WHEN 管理依賴 THEN 系統 SHALL 使用 requirements.txt 明確列出所有依賴套件
5. WHEN 進行型別檢查 THEN 系統 SHALL 使用 type hints 提供型別註解
6. WHEN 測試程式碼 THEN 系統 SHALL 遵循 pytest 測試框架規範