#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('excel_reports.db')
cursor = conn.cursor()

sheet_name = '2024-02-01(星期四)'

query = f"""
SELECT cell_address, cell_value 
FROM complete_cell_data 
WHERE sheet_name = '{sheet_name}' 
AND file_name LIKE '%(c)%'
AND cell_value IS NOT NULL 
AND cell_value != ''
ORDER BY cell_address
"""

print(f"查詢: {query}")
cursor.execute(query)
results = cursor.fetchall()

print(f"結果數量: {len(results)}")
for i, (addr, value) in enumerate(results):
    print(f"{i+1:2d}. {addr}: {str(value)[:50]}...")

conn.close()