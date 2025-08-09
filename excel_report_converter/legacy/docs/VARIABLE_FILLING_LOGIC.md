# 📊 監造報表變數填入邏輯

## 🎯 變數分類

### 1️⃣ 資料庫直接填入變數
這些變數直接從資料庫中讀取，無需計算：

| 位置 | 變數名稱 | 資料來源 | 說明 |
|------|----------|----------|------|
| G3 | 填報日期 | 當前日期 | 每日報表的填報日期 |
| B3 | 天氣狀況 | 天氣資料表 | 當日天氣描述 |
| A10 | 施工項目描述 | 施工記錄表 | 當日主要施工內容 |
| F10 | 契約數量 | 契約資料表 | 契約規定的總數量 |
| H10 | 本日完成數量 | 施工記錄表 | 當日實際完成數量 |

### 2️⃣ 計算填入變數
這些變數需要通過公式計算得出：

| 位置 | 變數名稱 | 計算公式 | 說明 |
|------|----------|----------|------|
| B7 | 實際進度% | (累計完成數量 ÷ 契約數量) × 100 | 實際工程進度百分比 |
| D7 | 實際進度% | 同B7 | B7的複製值 |
| I7 | 預定進度% | (預定完成數量 ÷ 契約數量) × 100 | 按計劃應達到的進度 |
| I10 | 累計完成數量 | 前日累計 + 本日完成 | 累計完成的總數量 |
| B5 | 契約工期天數 | 完工日期 - 開工日期 | 契約規定的總工期 |
| D6 | 工期展延天數 | 實際工期 - 原定工期 | 因各種原因展延的天數 |
| B6 | 契約變更次數 | COUNT(契約變更記錄) | 累計契約變更次數 |

### 3️⃣ 條件填入變數
這些變數根據條件動態決定：

| 位置 | 變數名稱 | 填入邏輯 | 說明 |
|------|----------|----------|------|
| H5 | 預定完工日期 | 最新契約完工日期 | 會隨契約變更而更新 |
| J5 | 待確認欄位 | 待確認 | 需要確認具體業務含義 |

## 🔄 填入優先順序

### Phase 1: 基礎資料填入
1. G3 (填報日期) - 系統當前日期
2. F10 (契約數量) - 從契約資料表讀取
3. H5 (預定完工日期) - 從最新契約變更記錄讀取

### Phase 2: 當日資料填入
1. B3 (天氣狀況) - 從天氣資料或手動輸入
2. A10 (施工項目描述) - 從施工記錄表讀取
3. H10 (本日完成數量) - 從施工記錄表讀取

### Phase 3: 累計計算
1. I10 (累計完成數量) = 前日累計 + H10 (本日完成)
2. B6 (契約變更次數) = COUNT(契約變更記錄)

### Phase 4: 進度計算
1. B7 (實際進度%) = (I10 ÷ F10) × 100
2. D7 (實際進度%) = B7
3. I7 (預定進度%) = 根據工程計劃計算

### Phase 5: 工期計算
1. B5 (契約工期天數) = H5 - D5 (開工日期)
2. D6 (工期展延天數) = 實際工期 - 原定工期

## 🧮 計算公式詳細說明

### 進度計算
```python
# 實際進度計算
actual_progress = (cumulative_completed / contract_quantity) * 100

# 預定進度計算 (基於工程計劃)
planned_progress = calculate_planned_progress(current_date, project_schedule)
```

### 工期計算
```python
# 契約工期計算
contract_duration = (completion_date - start_date).days

# 展延天數計算
extension_days = sum(extension_records)
```

### 累計數量計算
```python
# 累計完成數量
cumulative_completed = previous_cumulative + today_completed
```

## 📊 資料來源對應

### 需要的資料表
1. **契約資料表**: 契約數量、完工日期、工期等
2. **施工記錄表**: 每日施工內容、完成數量等
3. **契約變更表**: 變更記錄、展延申請等
4. **工程計劃表**: 預定進度、里程碑等
5. **天氣資料表**: 每日天氣狀況

### 資料庫查詢邏輯
```sql
-- 獲取契約基本資料
SELECT contract_quantity, start_date, original_completion_date 
FROM contracts WHERE project_id = ?

-- 獲取最新完工日期
SELECT new_completion_date FROM contract_changes 
WHERE project_id = ? ORDER BY change_date DESC LIMIT 1

-- 獲取累計完成數量
SELECT SUM(completed_quantity) FROM daily_progress 
WHERE project_id = ? AND report_date <= ?

-- 獲取契約變更次數
SELECT COUNT(*) FROM contract_changes WHERE project_id = ?
```

## 🎯 實作建議

### 1. 建立資料模型
```python
@dataclass
class SupervisionReportData:
    # 基礎資料
    report_date: str          # G3
    weather: str              # B3
    construction_items: str   # A10
    
    # 契約資料
    contract_quantity: float  # F10
    completion_date: str      # H5
    contract_duration: int    # B5
    
    # 進度資料
    daily_completed: float    # H10
    cumulative_completed: float # I10
    actual_progress: float    # B7, D7
    planned_progress: float   # I7
    
    # 變更資料
    change_count: int         # B6
    extension_days: int       # D6
```

### 2. 填入順序控制
```python
def fill_supervision_template(template_path: str, data: SupervisionReportData):
    # Phase 1: 基礎資料
    fill_basic_data(template, data)
    
    # Phase 2: 當日資料
    fill_daily_data(template, data)
    
    # Phase 3: 計算資料
    calculate_and_fill(template, data)
    
    return template
```

### 3. 驗證機制
- 檢查必填欄位是否已填入
- 驗證計算結果的合理性
- 確認進度百分比不超過100%
- 檢查日期邏輯的一致性

---
**建立時間**: 2025-08-06
**用途**: Template-Based Converter 變數填入參考
**狀態**: ✅ 準備實作