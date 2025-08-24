#!/usr/bin/env python3
import sqlite3
import sys

with open('db_exploration_result.txt', 'w', encoding='utf-8') as f:
    sys.stdout = f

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
        
        # 如果有資料，顯示所有資料
        if count > 0:
            cursor.execute(f"SELECT * FROM {table_name}")
            rows = cursor.fetchall()
            print("資料內容:")
            for i, row in enumerate(rows):
                print(f"  [{i+1}] {row}")

    conn.close()