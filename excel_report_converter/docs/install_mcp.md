# Excel Report Converter MCP 安裝指南

## 系統需求
- Python 3.8+
- Windows 10/11
- 足夠的磁碟空間儲存 Excel 檔案和資料庫

## 安裝步驟

### 1. 安裝 Python 依賴套件
```bash
pip install -r requirements_mcp.txt
```

### 2. 建立專案目錄結構
```bash
mkdir C:\dev\PluginMover\excel_report_converter
cd C:\dev\PluginMover\excel_report_converter

# 建立子目錄
mkdir templates
mkdir data
mkdir tests
```

### 3. 複製 MCP 檔案
將以下檔案複製到專案目錄：
- `excel_report_converter_mcp.py` - 主要 MCP 伺服器
- `requirements_mcp.txt` - 依賴套件清單
- `mcp_config.json` - MCP 配置檔案

### 4. 配置 Kiro MCP 設定

#### 方法 A: 工作區層級配置
在 `.kiro/settings/mcp.json` 中加入：
```json
{
  "mcpServers": {
    "excel-report-converter": {
      "command": "python",
      "args": ["C:\\dev\\PluginMover\\excel_report_converter\\excel_report_converter_mcp.py"],
      "env": {
        "PYTHONPATH": "C:\\dev\\PluginMover\\excel_report_converter",
        "EXCEL_DB_PATH": "excel_reports.db",
        "TEMPLATES_DIR": "templates",
        "DATA_DIR": "data"
      },
      "disabled": false,
      "autoApprove": [
        "process_excel_file",
        "query_reports",
        "get_database_stats"
      ]
    }
  }
}
```

#### 方法 B: 使用者層級配置
在 `~/.kiro/settings/mcp.json` 中加入相同配置

### 5. 測試 MCP 伺服器
```bash
# 直接執行測試
python excel_report_converter_mcp.py

# 或使用 MCP 測試工具
python -m mcp.server.stdio excel_report_converter_mcp.py
```

## 使用方式

### 1. 註冊報表範本
```python
# 在 Kiro 中使用
register_template(
    template_path="C:\\dev\\PluginMover\\templates\\daily_template.xlsx",
    report_type="daily"
)
```

### 2. 處理 Excel 檔案
```python
# 處理單個檔案
process_excel_file(
    filepath="C:\\dev\\PluginMover\\data\\daily_report_write.xlsx"
)
```

### 3. 查詢報表資料
```python
# 查詢所有日報表
query_reports(report_type="daily")

# 查詢特定日期範圍
query_reports(
    report_type="weekly",
    start_date="2024-01-01",
    end_date="2024-01-31"
)
```

### 4. 獲取統計資訊
```python
get_database_stats()
```

## 可用工具

### process_excel_file
- **功能**: 處理 Excel 報表檔案
- **參數**: 
  - `filepath`: Excel 檔案完整路徑
- **回傳**: 處理結果和統計資訊

### register_template
- **功能**: 註冊報表範本
- **參數**:
  - `template_path`: 範本檔案路徑
  - `report_type`: 報表類型 (daily/weekly/monthly)
- **回傳**: 範本 ID 和註冊結果

### query_reports
- **功能**: 查詢報表資料
- **參數**:
  - `report_type`: 報表類型（可選）
  - `start_date`: 開始日期（可選）
  - `end_date`: 結束日期（可選）
- **回傳**: 符合條件的報表資料清單

### get_database_stats
- **功能**: 獲取資料庫統計資訊
- **參數**: 無
- **回傳**: 各表格的記錄數量

## 資料庫結構

### report_data
- 主要報表資料表
- 儲存所有解析後的報表資料
- 包含契約版本和金額計算

### report_templates
- 範本管理表
- 儲存已註冊的報表範本
- 支援範本版本控制

### format_differences
- 格式差異記錄表
- 追蹤輸入檔案與範本的差異
- 記錄自動調整操作

### contract_versions
- 契約版本表
- 預設包含 V1、V2、V3 版本
- 支援動態金額計算

## 檔案類型識別規則

- **日報表**: 檔名包含 `_write.xlsx`
- **週報表**: 檔名包含「週」或 "week"
- **月報表**: 檔名包含「月」或 "month"

## 特殊處理邏輯

1. **多工作表處理**:
   - 日報表：處理所有工作表
   - 週報表/月報表：跳過第一個工作表（封面）

2. **欄位轉換**:
   - 週報表/月報表：「填報人員」→「工地負責人」
   - 日報表：保持原始欄位名稱

3. **契約版本計算**:
   - 基於填報日期自動判斷契約版本
   - 自動計算對應金額

## 故障排除

### 常見問題

1. **MCP 伺服器無法啟動**
   - 檢查 Python 路徑是否正確
   - 確認所有依賴套件已安裝
   - 檢查檔案權限

2. **Excel 檔案解析失敗**
   - 確認檔案格式正確（.xlsx/.xls）
   - 檢查檔案是否損壞
   - 確認檔案未被其他程式開啟

3. **資料庫操作失敗**
   - 檢查資料庫檔案權限
   - 確認磁碟空間充足
   - 檢查 SQLite 版本相容性

### 日誌檢查
MCP 伺服器會在控制台輸出詳細的錯誤訊息，請檢查：
- 檔案路徑是否正確
- 權限是否足夠
- 依賴套件是否完整

## 進階配置

### 自訂資料庫路徑
在環境變數中設定：
```bash
set EXCEL_DB_PATH=C:\custom\path\excel_reports.db
```

### 自訂範本目錄
```bash
set TEMPLATES_DIR=C:\custom\templates
```

### 自訂資料目錄
```bash
set DATA_DIR=C:\custom\data
```