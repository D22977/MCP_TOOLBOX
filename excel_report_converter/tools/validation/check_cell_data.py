#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('excel_reports.db')
cursor = conn.cursor()

print("=== complete_cell_data 表格結構 ===")
cursor.execute("PRAGMA table_info(complete_cell_data)")
columns = cursor.fetchall()
for c in columns:
    print(f"  {c[1]} ({c[2]})")

print("\n=== 檢查A10-A20資料 ===")
cursor.execute("SELECT DISTINCT cell_address FROM complete_cell_data WHERE cell_address LIKE 'A1%' ORDER BY cell_address")
addresses = cursor.fetchall()
print(f"A1x 儲存格地址: {len(addresses)}個")
for addr in addresses[:10]:
    print(f"  - {addr[0]}")

print("\n=== 檢查日期資料 ===")
cursor.execute("SELECT DISTINCT report_date FROM complete_cell_data WHERE report_date LIKE '2024-02%' ORDER BY report_date")
dates = cursor.fetchall()
print(f"2024年2月日期: {len(dates)}個")
for date in dates[:10]:
    print(f"  - {date[0]}")

print("\n=== 檢查報表類型 ===")
cursor.execute("SELECT DISTINCT report_type FROM complete_cell_data")
types = cursor.fetchall()
print(f"報表類型: {len(types)}個")
for t in types:
    print(f"  - {t[0]}")

conn.close()