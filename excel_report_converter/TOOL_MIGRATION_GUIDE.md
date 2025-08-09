# 工具遷移指南 - 適應新資料結構

## 🎯 遷移目標
幫助現有工具適應新的正規化資料結構，遵循"不要重複造輪子"原則。

## 📊 新舊結構對比

### 舊結構 → 新結構映射
- `supervision_data` → `reports` (report_type='supervision') + `supervision_details`
- `construction_data` → `reports` (report_type='construction') + `construction_details`
- `template_definitions` → `templates`
- `complete_cell_data` → `cell_data`
- `format_repository` → `cell_formats`

## 🔧 使用資料庫適配器

### 1. 導入適配器
```python
from database_adapter import DatabaseAdapter, get_supervision_data, get_construction_data

# 使用全域適配器
adapter = DatabaseAdapter()

# 或使用便捷函數
supervision_data = get_supervision_data()
```

### 2. 查詢監造資料
```python
# 舊方式
# cursor.execute("SELECT * FROM supervision_data WHERE report_date = ?", (date,))

# 新方式（使用適配器）
supervision_data = adapter.get_supervision_data("report_date = ?", (date,))
```

### 3. 查詢營造資料
```python
# 舊方式
# cursor.execute("SELECT * FROM construction_data WHERE template_id = ?", (template_id,))

# 新方式（使用適配器）
construction_data = adapter.get_construction_data("template_id = ?", (template_id,))
```

### 4. 插入新資料
```python
# 新方式（使用適配器）
report_id = adapter.insert_report_data(
    file_name="example.xlsx",
    sheet_name="Sheet1", 
    report_type="supervision",
    report_date="2025-08-08",
    template_id=1,
    project_name="測試專案",
    supervision_content="監造內容"
)
```

## 📋 需要更新的工具清單

### 高優先級
1. **database_manager.py**
   - 更新查詢語句
   - 使用適配器介面
   - 利用外鍵關係

2. **enhanced_excel_parser.py**
   - 更新資料插入邏輯
   - 使用新的正規化結構
   - 建立適當關聯

### 中優先級
3. **template_converter/**
   - 更新範本查詢
   - 適應新的reports結構
   - 利用關聯查詢

4. **validation/**
   - 更新驗證查詢
   - 利用新的關聯結構
   - 適應資料分布

## 🔄 遷移步驟

### 步驟1: 安裝適配器
```bash
# 適配器已自動創建在 excel_report_converter/database_adapter.py
```

### 步驟2: 更新導入語句
```python
# 在需要資料庫操作的檔案中添加
from database_adapter import DatabaseAdapter, get_supervision_data, get_construction_data
```

### 步驟3: 替換查詢語句
```python
# 舊方式
conn = sqlite3.connect("excel_reports.db")
cursor = conn.cursor()
cursor.execute("SELECT * FROM supervision_data")
results = cursor.fetchall()

# 新方式
adapter = DatabaseAdapter()
results = adapter.get_supervision_data()
```

### 步驟4: 測試功能
```python
# 運行測試確保功能正常
python excel_report_converter/database_adapter.py
```

## ⚠️ 注意事項

### 資料結構變更
- 監造和營造資料現在分別存在 `reports` 主表和對應的詳細表中
- 需要使用JOIN查詢獲取完整資料
- 外鍵約束確保資料完整性

### 效能考量
- 新結構使用了索引優化查詢效能
- JOIN查詢可能比單表查詢稍慢，但資料完整性更好
- 適配器已優化常用查詢

### 向後相容性
- 適配器提供與舊介面相容的函數
- 現有程式碼可以最小修改量適應新結構
- 保留所有重要資料和功能

## 📊 遷移檢查清單

### 開發前檢查
- [ ] 確認適配器正常運作
- [ ] 測試關鍵查詢功能
- [ ] 驗證資料完整性

### 遷移過程
- [ ] 更新導入語句
- [ ] 替換資料庫查詢
- [ ] 測試所有功能
- [ ] 驗證結果正確性

### 完成後驗證
- [ ] 運行完整測試套件
- [ ] 檢查效能表現
- [ ] 確認資料一致性

## 🎉 遷移完成後的優勢

- **資料完整性**: 外鍵約束確保資料一致性
- **查詢效能**: 索引優化提升查詢速度
- **結構清晰**: 正規化設計便於維護
- **擴展性**: 新結構更容易擴展功能
- **一致性**: 統一的資料存取介面

遵循這個指南，現有工具可以順利適應新的資料結構，享受正規化設計帶來的優勢。
