#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('excel_reports.db')
cursor = conn.cursor()

print("complete_cell_data 表格結構:")
cursor.execute("PRAGMA table_info(complete_cell_data)")
columns = cursor.fetchall()
for col in columns:
    print(f"  {col[1]} ({col[2]})")

print("\n範例資料:")
cursor.execute("SELECT * FROM complete_cell_data LIMIT 5")
rows = cursor.fetchall()
for i, row in enumerate(rows):
    print(f"  [{i+1}] {row}")

print("\n檢查是否有2024年2月資料:")
cursor.execute("SELECT COUNT(*) FROM complete_cell_data")
total = cursor.fetchone()[0]
print(f"總資料筆數: {total}")

conn.close()