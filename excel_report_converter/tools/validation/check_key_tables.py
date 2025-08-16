#!/usr/bin/env python3
"""
檢查關鍵資料表
"""

import sqlite3

def check_key_tables():
    """檢查關鍵資料表是否存在"""
    db_path = "excel_report_converter/excel_reports.db"
    
    key_tables = [
        'supervision_data', 
        'construction_data', 
        'template_definitions',
        'cell_mappings',
        'format_repository'
    ]
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔍 檢查關鍵資料表...")
        
        for table in key_tables:
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,))
            exists = cursor.fetchone()
            
            if exists:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                status = "✅ 有資料" if count > 0 else "❌ 空的"
                print(f"  {table}: 存在，{count} 筆記錄 {status}")
            else:
                print(f"  {table}: ❌ 不存在")
        
        # 檢查是否有類似的表格
        print("\n🔍 搜尋相關表格...")
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND (name LIKE '%supervision%' OR name LIKE '%construction%' OR name LIKE '%template%')")
        related_tables = cursor.fetchall()
        
        if related_tables:
            print("📋 找到相關表格:")
            for table in related_tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
                count = cursor.fetchone()[0]
                print(f"  - {table[0]}: {count} 筆記錄")
        else:
            print("❌ 沒有找到相關表格")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 檢查時發生錯誤: {str(e)}")

if __name__ == "__main__":
    check_key_tables()