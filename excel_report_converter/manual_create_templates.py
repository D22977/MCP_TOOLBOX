#!/usr/bin/env python3
"""
手動建立範本定義
"""

import sys
sys.path.append('src/intelligent_converter')

from mcp_wrapper import sqlite_server_mcp

def manual_create_templates():
    """手動建立範本定義"""
    print("🔧 手動建立範本定義表格...")
    
    database_path = "excel_reports.db"
    
    # 1. 建立 template_definitions 表格
    print("建立 template_definitions 表格...")
    create_template_sql = """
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
        sqlite_server_mcp.execute_query(create_template_sql, database_path)
        print("✅ template_definitions 表格建立成功")
    except Exception as e:
        print(f"❌ template_definitions 建立失敗: {e}")
    
    # 2. 插入快照範本定義
    print("插入快照範本定義...")
    snapshot_data = [
        ('snapshot', 'A10:J10', 'single', 'dynamic', 'A10單獨儲存格，可動態插入到A無限'),
        ('snapshot', 'A11:J13', 'merged', 'dynamic', 'A11:J13合併儲存格，會因A10+插入而下位移'),
        ('snapshot', 'A14', 'single', 'title', 'A14固定標題列'),
    ]
    
    for template_type, cell_range, merge_type, content_type, description in snapshot_data:
        insert_sql = """
        INSERT INTO template_definitions (template_type, cell_range, merge_type, content_type, description)
        VALUES (?, ?, ?, ?, ?)
        """
        try:
            sqlite_server_mcp.execute_query(insert_sql, database_path)
            print(f"✅ 插入: {template_type} - {cell_range}")
        except Exception as e:
            print(f"❌ 插入失敗: {e}")
    
    # 3. 插入普通範本定義
    print("插入普通範本定義...")
    normal_data = [
        ('normal', 'A10:J12', 'merged', 'dynamic', 'A10:J12合併儲存格，彙總插入'),
        ('normal', 'A13', 'single', 'title', 'A13固定標題列'),
    ]
    
    for template_type, cell_range, merge_type, content_type, description in normal_data:
        insert_sql = """
        INSERT INTO template_definitions (template_type, cell_range, merge_type, content_type, description)
        VALUES (?, ?, ?, ?, ?)
        """
        try:
            sqlite_server_mcp.execute_query(insert_sql, database_path)
            print(f"✅ 插入: {template_type} - {cell_range}")
        except Exception as e:
            print(f"❌ 插入失敗: {e}")
    
    # 4. 驗證結果
    print("\n🔍 驗證結果...")
    count_query = "SELECT COUNT(*) as count FROM template_definitions"
    result = sqlite_server_mcp.execute_query(count_query, database_path)
    count = result[0]['count'] if result else 0
    print(f"📊 template_definitions: {count} 筆資料")
    
    # 顯示內容
    select_query = "SELECT * FROM template_definitions"
    templates = sqlite_server_mcp.execute_query(select_query, database_path)
    print("\n📋 範本定義內容:")
    for template in templates:
        print(f"  {template['template_type']}: {template['cell_range']} ({template['merge_type']}) - {template['description']}")

if __name__ == "__main__":
    manual_create_templates()