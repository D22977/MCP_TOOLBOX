#!/usr/bin/env python3
import sqlite3
import os

# 檢查所有可能的資料庫檔案
db_files = [
    'excel_reports.db',
    'databases/mcp_system.db',
    'legacy_files/excel_reports.db',
    'mcp_tools/sqlite_mcp_server.db'
]

for db_file in db_files:
    if os.path.exists(db_file):
        print(f"\n=== 檢查 {db_file} ===")
        try:
            conn = sqlite3.connect(db_file)
            cursor = conn.cursor()
            
            # 檢查表格
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            print(f"表格數量: {len(tables)}")
            
            for table in tables:
                table_name = table[0]
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                print(f"  - {table_name}: {count} 筆資料")
                
                # 檢查是否有營造或監造相關資料
                if 'construction' in table_name.lower() or 'supervision' in table_name.lower():
                    print(f"    *** 可能包含營造/監造資料 ***")
                    cursor.execute(f"PRAGMA table_info({table_name})")
                    columns = cursor.fetchall()
                    print(f"    欄位: {[c[1] for c in columns]}")
                    
                    if count > 0:
                        cursor.execute(f"SELECT * FROM {table_name} LIMIT 2")
                        rows = cursor.fetchall()
                        print(f"    範例資料: {rows}")
            
            conn.close()
        except Exception as e:
            print(f"錯誤: {e}")
    else:
        print(f"檔案不存在: {db_file}")