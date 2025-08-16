#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('excel_reports.db')
cursor = conn.cursor()

print("=== 查找營造和監造相同日期的資料 ===")

print("\n=== 查找檔案名稱模式 ===")
cursor.execute("SELECT DISTINCT file_name FROM complete_cell_data WHERE file_name LIKE '%營造%' OR file_name LIKE '%監造%' LIMIT 10")
files = cursor.fetchall()
print("檔案名稱:")
for f in files:
    print(f"  - {f[0]}")

print("\n=== 查找工作表名稱模式 ===")
cursor.execute("SELECT DISTINCT sheet_name FROM complete_cell_data WHERE sheet_name LIKE '%2024%' LIMIT 10")
sheets = cursor.fetchall()
print("工作表名稱:")
for s in sheets:
    print(f"  - {s[0]}")

print("\n=== 查找2024年2月的資料 ===")
cursor.execute("""
    SELECT DISTINCT sheet_name, file_name
    FROM complete_cell_data 
    WHERE sheet_name LIKE '%2024-02%'
    ORDER BY sheet_name
    LIMIT 10
""")
feb_data = cursor.fetchall()

print(f"2024年2月資料:")
for sheet, file in feb_data:
    print(f"  {sheet} ({file})")

# 檢查是否有營造和監造的配對
if feb_data:
    test_sheet = feb_data[0][0]  # 取第一個日期
    print(f"\n=== 檢查 {test_sheet} 的A10~A20資料 ===")
    
    cursor.execute("""
        SELECT cell_address, cell_value, file_name
        FROM complete_cell_data 
        WHERE sheet_name = ?
        AND cell_address LIKE 'A1%'
        AND cell_value IS NOT NULL
        AND cell_value != ''
        ORDER BY cell_address
    """, (test_sheet,))
    
    a10_data = cursor.fetchall()
    print(f"A10~A19 有內容的儲存格:")
    for addr, value, filename in a10_data:
        file_type = "營造" if "營造" in filename else "監造" if "監造" in filename else "未知"
        print(f"  {addr}: {str(value)[:40]}... ({file_type})")

conn.close()