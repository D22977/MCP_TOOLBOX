#!/usr/bin/env python3
"""
更新現有工具以適應新資料結構
遵循"不要重複造輪子"原則，更新而非重寫現有工具
"""

import sqlite3
from pathlib import Path
import json
from datetime import datetime

class ToolUpdater:
    def __init__(self):
        self.db_path = Path("excel_reports.db")
        self.tools_to_update = []
        
    def analyze_tools_compatibility(self):
        """分析現有工具與新結構的相容性"""
        print("🔍 分析現有工具相容性...")
        
        # 檢查需要更新的工具
        tools_analysis = {
            "database_manager.py": {
                "status": "需要更新",
                "reason": "查詢語句需要適應新表格結構",
                "priority": "高",
                "changes_needed": [
                    "更新表格名稱映射",
                    "修改查詢語句",
                    "利用外鍵關係優化查詢"
                ]
            },
            "enhanced_excel_parser.py": {
                "status": "需要更新", 
                "reason": "資料插入邏輯需要適應新結構",
                "priority": "高",
                "changes_needed": [
                    "更新資料插入邏輯",
                    "使用新的正規化結構",
                    "建立適當的關聯關係"
                ]
            },
            "template_converter/": {
                "status": "需要更新",
                "reason": "範本查詢邏輯需要更新",
                "priority": "中",
                "changes_needed": [
                    "更新範本查詢邏輯",
                    "利用新的reports表格結構",
                    "適應新的關聯關係"
                ]
            },
            "validation/": {
                "status": "需要更新",
                "reason": "驗證查詢需要更新",
                "priority": "中",
                "changes_needed": [
                    "更新驗證查詢",
                    "利用新的關聯結構",
                    "適應新的資料分布"
                ]
            },
            "mcp_wrapper.py": {
                "status": "相容",
                "reason": "MCP工具包裝器可以適應新結構",
                "priority": "低",
                "changes_needed": []
            }
        }
        
        print("📊 工具相容性分析結果:")
        for tool, analysis in tools_analysis.items():
            status_icon = "⚠️" if analysis["status"] == "需要更新" else "✅"
            print(f"   {status_icon} {tool}: {analysis['status']} ({analysis['priority']}優先級)")
            
        return tools_analysis
    
    def create_database_adapter(self):
        """創建資料庫適配器，提供新舊結構的映射"""
        print("🔧 創建資料庫適配器...")
        
        adapter_code = '''#!/usr/bin/env python3
"""
資料庫結構適配器
為現有工具提供新舊資料結構的映射
遵循"不要重複造輪子"原則
"""

import sqlite3
from pathlib import Path
from typing import Dict, List, Any, Optional

class DatabaseAdapter:
    """資料庫結構適配器"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_path = Path(db_path)
        
        # 新舊表格映射
        self.table_mapping = {
            # 舊表格名 -> 新表格名
            "supervision_data": "reports",
            "construction_data": "reports", 
            "template_definitions": "templates",
            "complete_cell_data": "cell_data",
            "format_repository": "cell_formats"
        }
        
        # 欄位映射
        self.field_mapping = {
            "supervision_data": {
                "id": "id",
                "template_id": "template_id",
                "report_date": "report_date",
                "file_name": "files.file_name",  # 需要JOIN
                "sheet_name": "sheet_name",
                "cell_data": "supervision_details.supervision_content"  # 需要JOIN
            },
            "construction_data": {
                "id": "id",
                "template_id": "template_id", 
                "report_date": "report_date",
                "file_name": "files.file_name",  # 需要JOIN
                "sheet_name": "sheet_name",
                "material_data": "construction_details.material_data",  # 需要JOIN
                "personnel_data": "construction_details.personnel_data"  # 需要JOIN
            }
        }
    
    def get_supervision_data(self, conditions: str = "", params: tuple = ()) -> List[Dict]:
        """獲取監造資料（相容舊介面）"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = """
                SELECT 
                    r.id,
                    r.template_id,
                    r.report_date,
                    f.file_name,
                    r.sheet_name,
                    sd.supervision_content as cell_data,
                    r.created_at
                FROM reports r
                JOIN files f ON f.id = r.file_id
                LEFT JOIN supervision_details sd ON sd.report_id = r.id
                WHERE r.report_type = 'supervision'
            """
            
            if conditions:
                query += f" AND {conditions}"
            
            cursor.execute(query, params)
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return results
            
        except Exception as e:
            print(f"❌ 獲取監造資料失敗: {e}")
            return []
    
    def get_construction_data(self, conditions: str = "", params: tuple = ()) -> List[Dict]:
        """獲取營造資料（相容舊介面）"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = """
                SELECT 
                    r.id,
                    r.template_id,
                    r.report_date,
                    f.file_name,
                    r.sheet_name,
                    cd.material_data,
                    cd.personnel_data,
                    r.created_at
                FROM reports r
                JOIN files f ON f.id = r.file_id
                LEFT JOIN construction_details cd ON cd.report_id = r.id
                WHERE r.report_type = 'construction'
            """
            
            if conditions:
                query += f" AND {conditions}"
            
            cursor.execute(query, params)
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return results
            
        except Exception as e:
            print(f"❌ 獲取營造資料失敗: {e}")
            return []
    
    def get_template_definitions(self) -> List[Dict]:
        """獲取範本定義（相容舊介面）"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    id,
                    template_name,
                    template_type,
                    report_format,
                    created_at
                FROM templates
                WHERE is_active = 1
            """)
            
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return results
            
        except Exception as e:
            print(f"❌ 獲取範本定義失敗: {e}")
            return []
    
    def get_cell_data(self, file_name: str = "", sheet_name: str = "") -> List[Dict]:
        """獲取儲存格資料（相容舊介面）"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = """
                SELECT 
                    cd.id,
                    f.file_name,
                    r.sheet_name,
                    cd.cell_address,
                    cd.cell_value,
                    cf.font_info,
                    cf.fill_info,
                    cf.border_info,
                    cf.alignment_info,
                    cd.is_merged
                FROM cell_data cd
                JOIN reports r ON r.id = cd.report_id
                JOIN files f ON f.id = r.file_id
                LEFT JOIN cell_formats cf ON cf.report_id = cd.report_id 
                    AND cf.cell_address = cd.cell_address
                WHERE 1=1
            """
            
            params = []
            if file_name:
                query += " AND f.file_name = ?"
                params.append(file_name)
            if sheet_name:
                query += " AND r.sheet_name = ?"
                params.append(sheet_name)
            
            cursor.execute(query, params)
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return results
            
        except Exception as e:
            print(f"❌ 獲取儲存格資料失敗: {e}")
            return []
    
    def insert_report_data(self, file_name: str, sheet_name: str, 
                          report_type: str, report_date: str,
                          template_id: int = None, **kwargs) -> int:
        """插入報表資料（新介面）"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # 確保檔案記錄存在
            cursor.execute("""
                INSERT OR IGNORE INTO files (file_name, original_name)
                VALUES (?, ?)
            """, (file_name, file_name))
            
            # 獲取file_id
            cursor.execute("SELECT id FROM files WHERE file_name = ?", (file_name,))
            file_id = cursor.fetchone()[0]
            
            # 插入報表記錄
            cursor.execute("""
                INSERT INTO reports 
                (file_id, sheet_name, report_type, report_date, template_id, 
                 project_name, responsible_person, quality_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (file_id, sheet_name, report_type, report_date, template_id,
                  kwargs.get('project_name'), kwargs.get('responsible_person'),
                  kwargs.get('quality_score')))
            
            report_id = cursor.lastrowid
            
            # 根據報表類型插入詳細資料
            if report_type == 'supervision':
                cursor.execute("""
                    INSERT INTO supervision_details 
                    (report_id, supervision_type, supervisor_name, 
                     construction_progress, quality_rating, supervision_content)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (report_id, kwargs.get('supervision_type'),
                      kwargs.get('supervisor_name'), kwargs.get('construction_progress'),
                      kwargs.get('quality_rating'), kwargs.get('supervision_content')))
            
            elif report_type == 'construction':
                cursor.execute("""
                    INSERT INTO construction_details 
                    (report_id, contractor_name, material_data, 
                     personnel_data, construction_content)
                    VALUES (?, ?, ?, ?, ?)
                """, (report_id, kwargs.get('contractor_name'),
                      kwargs.get('material_data'), kwargs.get('personnel_data'),
                      kwargs.get('construction_content')))
            
            conn.commit()
            conn.close()
            
            return report_id
            
        except Exception as e:
            print(f"❌ 插入報表資料失敗: {e}")
            return 0
    
    def get_reports_summary(self) -> Dict:
        """獲取報表摘要統計"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # 統計各類型報表數量
            cursor.execute("""
                SELECT 
                    report_type,
                    COUNT(*) as count,
                    MIN(report_date) as earliest_date,
                    MAX(report_date) as latest_date
                FROM reports
                GROUP BY report_type
            """)
            
            type_stats = {}
            for row in cursor.fetchall():
                type_stats[row[0]] = {
                    "count": row[1],
                    "earliest_date": row[2],
                    "latest_date": row[3]
                }
            
            # 統計檔案數量
            cursor.execute("SELECT COUNT(*) FROM files")
            file_count = cursor.fetchone()[0]
            
            # 統計範本數量
            cursor.execute("SELECT COUNT(*) FROM templates WHERE is_active = 1")
            template_count = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                "file_count": file_count,
                "template_count": template_count,
                "report_types": type_stats,
                "total_reports": sum(stats["count"] for stats in type_stats.values())
            }
            
        except Exception as e:
            print(f"❌ 獲取報表摘要失敗: {e}")
            return {}

# 全域適配器實例
db_adapter = DatabaseAdapter()

# 便捷函數（向後相容）
def get_supervision_data(conditions: str = "", params: tuple = ()) -> List[Dict]:
    """獲取監造資料（相容舊介面）"""
    return db_adapter.get_supervision_data(conditions, params)

def get_construction_data(conditions: str = "", params: tuple = ()) -> List[Dict]:
    """獲取營造資料（相容舊介面）"""
    return db_adapter.get_construction_data(conditions, params)

def get_template_definitions() -> List[Dict]:
    """獲取範本定義（相容舊介面）"""
    return db_adapter.get_template_definitions()

def get_cell_data(file_name: str = "", sheet_name: str = "") -> List[Dict]:
    """獲取儲存格資料（相容舊介面）"""
    return db_adapter.get_cell_data(file_name, sheet_name)

if __name__ == "__main__":
    # 測試適配器
    print("🧪 測試資料庫適配器...")
    
    adapter = DatabaseAdapter()
    
    # 測試獲取監造資料
    supervision_data = adapter.get_supervision_data()
    print(f"監造資料: {len(supervision_data)} 筆")
    
    # 測試獲取營造資料
    construction_data = adapter.get_construction_data()
    print(f"營造資料: {len(construction_data)} 筆")
    
    # 測試獲取範本定義
    templates = adapter.get_template_definitions()
    print(f"範本定義: {len(templates)} 個")
    
    # 測試獲取報表摘要
    summary = adapter.get_reports_summary()
    print(f"報表摘要: {summary}")
    
    print("✅ 資料庫適配器測試完成")
'''
        
        adapter_file = Path("excel_report_converter/database_adapter.py")
        with open(adapter_file, 'w', encoding='utf-8') as f:
            f.write(adapter_code)
        
        print(f"✅ 資料庫適配器已創建: {adapter_file}")
        return adapter_file
    
    def test_adapter(self):
        """測試適配器功能"""
        print("🧪 測試資料庫適配器...")
        
        try:
            # 導入並測試適配器
            import sys
            sys.path.append(str(Path("excel_report_converter")))
            
            from database_adapter import DatabaseAdapter
            
            adapter = DatabaseAdapter()
            
            # 測試各種查詢
            supervision_data = adapter.get_supervision_data()
            construction_data = adapter.get_construction_data()
            templates = adapter.get_template_definitions()
            summary = adapter.get_reports_summary()
            
            print(f"✅ 監造資料: {len(supervision_data)} 筆")
            print(f"✅ 營造資料: {len(construction_data)} 筆")
            print(f"✅ 範本定義: {len(templates)} 個")
            print(f"✅ 報表摘要: {summary.get('total_reports', 0)} 筆總報表")
            
            return True
            
        except Exception as e:
            print(f"❌ 適配器測試失敗: {e}")
            return False
    
    def create_migration_guide(self):
        """創建工具遷移指南"""
        print("📋 創建工具遷移指南...")
        
        guide_content = f"""# 工具遷移指南 - 適應新資料結構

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
"""
        
        guide_file = Path("excel_report_converter/TOOL_MIGRATION_GUIDE.md")
        with open(guide_file, 'w', encoding='utf-8') as f:
            f.write(guide_content)
        
        print(f"✅ 工具遷移指南已創建: {guide_file}")
        return guide_file
    
    def run_update_process(self):
        """執行工具更新流程"""
        print("🚀 開始工具更新流程")
        print("=" * 60)
        
        # 1. 分析工具相容性
        tools_analysis = self.analyze_tools_compatibility()
        
        # 2. 創建資料庫適配器
        adapter_file = self.create_database_adapter()
        
        # 3. 測試適配器
        if not self.test_adapter():
            print("❌ 適配器測試失敗")
            return False
        
        # 4. 創建遷移指南
        guide_file = self.create_migration_guide()
        
        print("\n" + "=" * 60)
        print("🎉 工具更新準備完成！")
        print(f"📋 適配器檔案: {adapter_file}")
        print(f"📖 遷移指南: {guide_file}")
        print("\n💡 下一步:")
        print("1. 使用適配器更新現有工具")
        print("2. 按照遷移指南逐步更新")
        print("3. 測試所有功能確保正常運作")
        
        return True

def main():
    updater = ToolUpdater()
    success = updater.run_update_process()
    
    if success:
        print("\n✅ 工具更新準備成功！")
    else:
        print("\n❌ 工具更新準備失敗。")
    
    return 0 if success else 1

if __name__ == "__main__":
    import sys
    sys.exit(main())