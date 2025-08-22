# Excel 報表轉換器系統規格

## 系統概述
構建一套支援 Excel 報表自動識別、解析、轉換和儲存的系統，具備智能報表類型判斷和契約版本金額計算功能。

## 功能需求

### 1. 輸入層功能
- 支援 `.xlsx`/`.xls` 檔案上傳
- 自動報表類型識別：
  - 日報表：檔名包含 `_write.xlsx`
  - 週報表：檔名包含「週」
  - 月報表：檔名包含「月」
- 多工作表處理：
  - 日報表：多分頁為多日資料
  - 週報表/月報表：第一分頁為封面，需跳過
- 完整來源資料記錄（所有欄位、格式、樣式）
- 重複檔案處理：重新命名儲存

### 2. 資料庫儲存
- SQLite 資料庫設計
- 完整來源資料保存
- 多工作表結構支援
- 格式快照與樣式記錄
- 檔案版本控制機制

### 3. 業務邏輯
- 契約版本自動判斷（基於填報日期）
- 金額計算邏輯
- 多工作表資料整合
- 欄位轉換邏輯：
  - 週報表：「填報人員」→「工地負責人」
  - 月報表：「填報人員」→「工地負責人」

### 4. 範本匹配系統
- 日/週/月報表範本管理
- 範本格式比對機制
- 動態欄位插入功能：
  - **單一儲存格填入**: 對於一對一或多對一的資料來源，將計算或查詢後的結果填入指定的單一儲存格。
  - **動態插入新行 (智慧插入)**: 對於一對多的資料來源 (如施工日誌項目)，系統必須能夠在指定位置動態插入足夠的**新行**，並將多筆資料逐一填入對應的儲存格中，而非合併到單一儲存格。
- 格式差異記錄與處理

### 5. 輸出功能
- CLI 工具介面
- 資料庫查詢功能
- 範本填入資料生成報表
- 保持輸入輸出資料量一致
- PDF 輸出（後期功能）

## 資料庫設計

### 主要資料表

#### 1. 統一報表資料表
```sql
-- 統一報表資料表（支援所有類型）
CREATE TABLE report_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_file_name TEXT NOT NULL,
    original_file_name TEXT NOT NULL, -- 原始檔名
    report_type TEXT NOT NULL, -- 'daily', 'weekly', 'monthly'
    sheet_name TEXT NOT NULL, -- 工作表名稱
    sheet_index INTEGER NOT NULL, -- 工作表順序
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    report_date DATE, -- 報表日期
    fill_date DATE, -- 填報日期（用於契約版本判斷）
    completion_date DATE, -- 完工日期
    actual_cost DECIMAL(15,2), -- 實際花費
    contract_version TEXT, -- 契約版本
    contract_amount DECIMAL(15,2), -- 契約金額
    snapshot_id INTEGER, -- 格式快照ID
    raw_data TEXT, -- JSON格式完整原始資料
    cell_data TEXT, -- JSON格式儲存格資料與位置
    template_id INTEGER, -- 對應的範本ID
    format_matched BOOLEAN DEFAULT FALSE, -- 是否完全匹配範本格式
    inserted_fields TEXT, -- JSON: 記錄插入的欄位
    is_cover_sheet BOOLEAN DEFAULT FALSE, -- 是否為封面
    file_hash TEXT, -- 檔案雜湊
    FOREIGN KEY (snapshot_id) REFERENCES snapshot_log(id)
);

-- 建立索引提升查詢效能
CREATE INDEX idx_report_type ON report_data(report_type);
CREATE INDEX idx_fill_date ON report_data(fill_date);
CREATE INDEX idx_file_name ON report_data(source_file_name);
```

#### 2. 格式快照表
```sql
CREATE TABLE snapshot_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_name TEXT NOT NULL,
    sheet_name TEXT NOT NULL,
    report_type TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    column_mapping TEXT, -- JSON: 完整欄位對應 {"A1": {"name": "欄位名稱", "value": "資料"}, ...}
    style_info TEXT,     -- JSON: 完整樣式資訊 {"A1": {"font": {...}, "fill": {...}, "border": {...}}}
    cell_positions TEXT, -- JSON: 關鍵欄位位置 {"填報日期": "B2", "完工日期": "C2", "實際花費": "D2", "填報人員": "E2"}
    sheet_structure TEXT, -- JSON: 工作表結構資訊
    file_hash TEXT,      -- 檔案雜湊值
    format_version TEXT, -- 格式版本標識
    total_rows INTEGER,  -- 總行數
    total_cols INTEGER   -- 總列數
);
```

#### 3. 範本管理表
```sql
CREATE TABLE report_templates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    template_name TEXT NOT NULL,
    report_type TEXT NOT NULL, -- 'daily', 'weekly', 'monthly'
    template_path TEXT NOT NULL,
    template_hash TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    template_structure TEXT, -- JSON: 完整範本結構
    field_positions TEXT, -- JSON: 欄位位置對應
    style_template TEXT -- JSON: 樣式範本
);

-- 格式差異記錄表
CREATE TABLE format_differences (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_file_id INTEGER,
    template_id INTEGER,
    difference_type TEXT, -- 'missing_column', 'extra_column', 'position_change'
    field_name TEXT,
    expected_position TEXT,
    actual_position TEXT,
    action_taken TEXT, -- 'inserted', 'ignored', 'mapped'
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (source_file_id) REFERENCES report_data(id),
    FOREIGN KEY (template_id) REFERENCES report_templates(id)
);
```

#### 4. 檔案管理表
```sql
CREATE TABLE file_management (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    original_name TEXT NOT NULL,
    stored_name TEXT NOT NULL,
    file_path TEXT NOT NULL,
    file_size INTEGER,
    file_hash TEXT UNIQUE,
    upload_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    duplicate_count INTEGER DEFAULT 0, -- 重複次數
    status TEXT DEFAULT 'processed' -- 'processing', 'processed', 'error'
);
```

#### 3. 契約版本表
```sql
CREATE TABLE contract_versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    version_name TEXT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    amount DECIMAL(15,2) NOT NULL,
    description TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 預設資料
INSERT INTO contract_versions (version_name, start_date, end_date, amount, description) VALUES
('V1', '1900-01-01', '2024-03-26', 259250000, '第一版契約'),
('V2', '2024-03-27', '2025-05-19', 259055906, '第二版契約'),
('V3', '2025-05-20', '2099-12-31', 259250000, '第三版契約');
```

## 技術架構

### 核心模組

#### 1. 檔案掃描器 (file_scanner.py)
- 自動檔案類型識別
- 關鍵字匹配邏輯
- MCP 元件檢測

#### 2. Excel 解析器 (excel_parser.py)
- openpyxl/xlrd 整合
- 格式資訊擷取
- 儲存格樣式記錄

#### 3. 契約計算器 (contract_calculator.py)
- 日期區間判斷
- 版本自動匹配
- 金額計算邏輯

#### 4. CLI 主程式 (main.py)
- 命令列介面
- 批次處理功能
- 進度顯示

## 實作優先順序

### Phase 1: 基礎架構
1. 資料庫結構建立
2. 基本 Excel 讀取功能
3. 簡單 CLI 介面

### Phase 2: 核心功能
1. 報表類型自動識別
2. 格式快照功能
3. 契約計算邏輯

### Phase 3: 進階功能
1. 批次處理
2. 錯誤處理機制
3. 資料驗證

### Phase 4: 優化與測試
1. 效能優化
2. 完整測試覆蓋
3. 文件完善

## 技術需求

### 依賴套件
- openpyxl: Excel 檔案處理
- sqlite3: 資料庫操作
- click: CLI 框架
- pandas: 資料處理
- python-dateutil: 日期處理

### 開發環境
- Python 3.8+
- SQLite 3
- 支援 Windows CLI 環境