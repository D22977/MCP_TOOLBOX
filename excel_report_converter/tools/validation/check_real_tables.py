#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('excel_reports.db')
cursor = conn.cursor()

print("=== 資料庫表格 ===")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

for table in tables:
    table_name = table[0]
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    print(f"{table_name}: {count} 筆")
    
    if count > 0 and count < 10:
        cursor.execute(f"SELECT * FROM {table_name} LIMIT 2")
        rows = cursor.fetchall()
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        print(f"  欄位: {[c[1] for c in columns]}")
        print(f"  範例: {rows}")

conn.close()