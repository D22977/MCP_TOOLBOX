# 立即MCP行動計劃

## 🎯 **立即目標**
使用新安裝的MCP資料庫工具解決當前的資料庫結構問題，將範本準確率從44.7%提升到95%+

## 🔧 **已安裝的MCP資料庫工具**

### **核心資料庫工具**
1. **sqlite-server** - SQLite資料庫操作
2. **sql-analyzer** - SQL結構分析  
3. **database-server** - 多資料庫連接
4. **memory-server** - 記憶體管理
5. **data-analyzer** - 資料分析

### **現有工具**
6. **context7** - 代碼分析和改進
7. **filesystem** - 檔案系統操作

## 📋 **立即行動步驟**

### **第1步: 重啟Kiro並確認MCP工具** (立即)
```
1. 重啟Kiro IDE
2. 在命令面板搜索 "MCP" 
3. 確認新工具已載入
4. 測試sqlite-server連接
```

### **第2步: 使用sql-analyzer分析當前問題** (5分鐘)
```
目標: 分析excel_reports.db的結構問題
使用工具: sql-analyzer
預期發現:
- 資料正規化問題
- 缺乏外鍵約束
- 營造vs監造資料混淆
```

### **第3步: 使用sqlite-server查詢問題資料** (10分鐘)
```
目標: 找出B5→I7等儲存格位置對應問題
查詢重點:
- complete_cell_data表格中的位置對應
- 不同工作表的資料分布
- 營造vs監造資料的混淆情況
```

### **第4步: 使用data-analyzer分析資料品質** (10分鐘)
```
目標: 分析資料品質和分類問題
分析重點:
- 資料類型分布
- 資料完整性
- 資料一致性問題
```

### **第5步: 設計新的資料庫結構** (15分鐘)
```
基於MCP分析結果設計:
1. 範本管理表 (templates)
2. 監造資料表 (supervision_data)  
3. 營造資料表 (construction_data)
4. 儲存格映射表 (cell_mappings)
```

### **第6步: 使用database-server執行結構重建** (20分鐘)
```
1. 建立新的正規化表格
2. 遷移現有資料
3. 建立正確的關聯關係
4. 驗證資料完整性
```

### **第7步: 重新生成範本並測試** (10分鐘)
```
1. 基於新結構生成範本
2. 測試準確率
3. 目標: 達到95%+準確率
```

## 🔍 **具體MCP工具使用方法**

### **使用sql-analyzer分析結構**
```
在Kiro中:
1. 打開命令面板 (Ctrl+Shift+P)
2. 搜索 "MCP: sql-analyzer"
3. 選擇 "analyze_schema"
4. 指定資料庫: excel_reports.db
```

### **使用sqlite-server查詢資料**
```
在Kiro中:
1. 搜索 "MCP: sqlite-server"  
2. 選擇 "query"
3. 執行查詢:
   SELECT file_name, sheet_name, cell_address, cell_value 
   FROM complete_cell_data 
   WHERE cell_address IN ('B5', 'I7', 'D6')
```

### **使用data-analyzer分析品質**
```
在Kiro中:
1. 搜索 "MCP: data-analyzer"
2. 選擇 "analyze"
3. 分析complete_cell_data表格
```

## 🎯 **預期結果**

### **分析階段預期發現**
- ✅ 確認資料結構不正規化
- ✅ 發現營造vs監造資料混淆
- ✅ 找出B5→I7位置對應錯誤
- ✅ 識別缺失的關聯約束

### **重建階段預期成果**
- ✅ 正規化的資料庫結構
- ✅ 營造與監造資料分離
- ✅ 正確的儲存格位置對應
- ✅ 完整的關聯約束

### **最終目標**
- ✅ 範本準確率: 44.7% → 95%+
- ✅ 用戶滿意度: 45分 → 95分
- ✅ 資料庫結構品質: 30% → 100%

## ⚡ **緊急修復計劃**

如果MCP工具載入有問題，備用方案:

### **方案A: 手動使用現有工具**
```python
# 使用現有的Context7工具
from mcp_integration.mcp_tool_registry import MCPToolRegistry
registry = MCPToolRegistry()

# 分析資料庫管理器代碼
result = registry.call_tool("analyze_code", {
    "module_name": "database_manager"
})
```

### **方案B: 直接SQL分析**
```python
# 直接分析資料庫結構
import sqlite3
conn = sqlite3.connect('excel_reports.db')
cursor = conn.cursor()

# 分析表格結構
cursor.execute("SELECT sql FROM sqlite_master WHERE type='table'")
```

## 📊 **成功指標追蹤**

### **即時指標**
- [ ] MCP工具成功載入 (5分鐘內)
- [ ] 資料庫結構分析完成 (15分鐘內)  
- [ ] 問題根因確認 (20分鐘內)

### **短期指標**
- [ ] 新資料庫結構設計完成 (30分鐘內)
- [ ] 資料遷移完成 (45分鐘內)
- [ ] 範本重新生成 (60分鐘內)

### **最終指標**
- [ ] 範本準確率 ≥ 95%
- [ ] 用戶滿意度 ≥ 95分
- [ ] 所有儲存格位置正確對應

---

**下一步**: 立即重啟Kiro並開始使用MCP資料庫工具分析問題！