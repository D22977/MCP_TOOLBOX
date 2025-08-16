#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('excel_reports.db')
cursor = conn.cursor()

print("=== 查找營造和監造相同日期的資料 ===")

# 檢查complete_cell_data表格結構
cursor.execute("PRAGMA table_info(complete_cell_data)")
columns = cursor.fetchall()
print("complete_cell_data 欄位:")
for c in columns:
    print(f"  {c[1]} ({c[2]})")

print("\n=== 查找報表類型 ===")
cursor.execute("SELECT DISTINCT report_type FROM complete_cell_data")
report_types = cursor.fetchall()
print("報表類型:")
for rt in report_types:
    print(f"  - {rt[0]}")

print("\n=== 查找相同日期的營造和監造資料 ===")
query = """
SELECT DISTINCT c.report_date
FROM complete_cell_data c
WHERE c.report_type LIKE '%營造%'
AND EXISTS (
    SELECT 1 FROM complete_cell_data s 
    WHERE s.report_date = c.report_date 
    AND s.report_type LIKE '%監造%'
)
ORDER BY c.report_date
LIMIT 10
"""

cursor.execute(query)
matching_dates = cursor.fetchall()

print(f"找到 {len(matching_dates)} 個相同日期:")
for date in matching_dates:
    print(f"  - {date[0]}")

# 檢查第一個日期的詳細資料
if matching_dates:
    test_date = matching_dates[0][0]
    print(f"\n=== 檢查 {test_date} 的詳細資料 ===")
    
    # 營造資料
    cursor.execute("""
        SELECT cell_address, cell_value 
        FROM complete_cell_data 
        WHERE report_date = ? AND report_type LIKE '%營造%'
        AND cell_address LIKE 'A%'
        ORDER BY cell_address
        LIMIT 20
    """, (test_date,))
    
    construction_data = cursor.fetchall()
    print(f"營造資料 (A欄位):")
    for addr, value in construction_data:
        if value and str(value).strip():
            print(f"  {addr}: {str(value)[:50]}...")
    
    # 監造資料
    cursor.execute("""
        SELECT cell_address, cell_value 
        FROM complete_cell_data 
        WHERE report_date = ? AND report_type LIKE '%監造%'
        AND cell_address LIKE 'A%'
        ORDER BY cell_address
        LIMIT 20
    """, (test_date,))
    
    supervision_data = cursor.fetchall()
    print(f"\n監造資料 (A欄位):")
    for addr, value in supervision_data:
        if value and str(value).strip():
            print(f"  {addr}: {str(value)[:50]}...")

conn.close()