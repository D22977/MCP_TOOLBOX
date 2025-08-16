#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('excel_reports.db')
cursor = conn.cursor()

print("=== 檢查2024-02-01和2024-02-20的快照資料 ===")

# 查詢2024年2月的所有工作表
cursor.execute("""
    SELECT DISTINCT sheet_name, file_name
    FROM complete_cell_data 
    WHERE sheet_name LIKE '%2024-02%'
    AND (sheet_name LIKE '%2024-02-01%' OR sheet_name LIKE '%2024-02-20%')
    ORDER BY sheet_name
""")

sheets = cursor.fetchall()
print("找到的工作表:")
for sheet, file in sheets:
    file_type = "營造" if "(c)" in file else "監造" if "(i)" in file else "未知"
    print(f"  {sheet} - {file_type}")

# 檢查2024-02-01的A10+資料
print(f"\n=== 2024-02-01 A10+資料 ===")
cursor.execute("""
    SELECT cell_address, cell_value, file_name
    FROM complete_cell_data 
    WHERE sheet_name LIKE '%2024-02-01%'
    AND file_name LIKE '%(c)%'
    AND cell_address LIKE 'A1%'
    AND cell_value IS NOT NULL
    AND cell_value != ''
    ORDER BY cell_address
""")

feb01_data = cursor.fetchall()
print(f"營造資料 A10+ ({len(feb01_data)} 個):")
for addr, value, filename in feb01_data:
    print(f"  {addr}: {str(value)[:50]}...")

# 檢查2024-02-20的A10+資料
print(f"\n=== 2024-02-20 A10+資料 ===")
cursor.execute("""
    SELECT cell_address, cell_value, file_name
    FROM complete_cell_data 
    WHERE sheet_name LIKE '%2024-02-20%'
    AND file_name LIKE '%(c)%'
    AND cell_address LIKE 'A1%'
    AND cell_value IS NOT NULL
    AND cell_value != ''
    ORDER BY cell_address
""")

feb20_data = cursor.fetchall()
print(f"營造資料 A10+ ({len(feb20_data)} 個):")
for addr, value, filename in feb20_data:
    print(f"  {addr}: {str(value)[:50]}...")

conn.close()