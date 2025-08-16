#!/usr/bin/env python3
"""
測試資料庫範本定義系統建立
"""

import sys
sys.path.append('src/intelligent_converter')

from mcp_wrapper import sqlite_server_mcp

def test_create_tables():
    """測試建立表格"""
    print("🔧 測試建立範本定義表格...")
    
    database_path = "excel_reports.db"
    
    # 建立 template_definitions 表格
    create_sql = """
    CREATE TABLE IF NOT EXISTS template_definitions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        template_type TEXT NOT NULL,
        cell_range TEXT NOT NULL,
        merge_type TEXT NOT NULL,
        content_type TEXT NOT NULL,
        description TEXT,
        created_date TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    try:
        sqlite_server_mcp.execute_query(create_sql, database_path)
        print("  ✅ template_definitions 表格建立成功")
        
        # 插入測試資料
        insert_sql = """
        INSERT INTO template_definitions (template_type, cell_range, merge_type, content_type, description)
        VALUES (?, ?, ?, ?, ?)
        """
        
        test_data = ('snapshot', 'A10:J10', 'single', 'dynamic', 'A10單獨儲存格測試')
        sqlite_server_mcp.execute_query(insert_sql, database_path, test_data)
        print("  ✅ 測試資料插入成功")
        
        # 查詢驗證
        select_sql = "SELECT * FROM template_definitions WHERE template_type = 'snapshot'"
        results = sqlite_server_mcp.execute_query(select_sql, database_path)
        print(f"  📊 查詢結果: {len(results)} 筆資料")
        
        return True
        
    except Exception as e:
        print(f"  ❌ 測試失敗: {e}")
        return False

if __name__ == "__main__":
    print("🧪 測試資料庫範本定義系統")
    print("=" * 40)
    
    success = test_create_tables()
    
    if success:
        print("\n🎉 測試成功！可以繼續建立完整系統")
    else:
        print("\n❌ 測試失敗，需要檢查MCP連接")