#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('excel_reports.db')
cursor = conn.cursor()

print("=== 資料庫表格清單 ===")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
for table in tables:
    table_name = table[0]
    print(f"\n--- {table_name} ---")
    
    # 檢查表格結構
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()
    print("欄位:")
    for c in columns:
        print(f"  {c[1]} ({c[2]})")
    
    # 檢查資料筆數
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    print(f"資料筆數: {count}")
    
    # 如果有資料，顯示前幾筆
    if count > 0 and count < 1000:
        cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
        rows = cursor.fetchall()
        print("範例資料:")
        for i, row in enumerate(rows):
            print(f"  [{i+1}] {row}")

conn.close()