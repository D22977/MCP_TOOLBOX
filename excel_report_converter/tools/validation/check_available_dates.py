#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('excel_report_converter/excel_reports.db')
cursor = conn.cursor()

cursor.execute("SELECT DISTINCT sheet_name FROM complete_cell_data WHERE file_name LIKE '%(i)%' ORDER BY sheet_name LIMIT 10")
results = cursor.fetchall()

print('可用的監造報表日期:')
for row in results:
    print(f'  {row[0]}')

conn.close()