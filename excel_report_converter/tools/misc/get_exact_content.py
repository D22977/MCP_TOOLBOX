#!/usr/bin/env python3
"""
獲取A13, A17, A25的確切內容
"""

import sqlite3

def get_exact_content():
    conn = sqlite3.connect('excel_report_converter/excel_reports.db')
    cursor = conn.cursor()
    
    # 獲取確切的內容
    cells = ['A13', 'A17', 'A25']
    for cell in cells:
        cursor.execute('''
            SELECT cell_value
            FROM complete_cell_data 
            WHERE file_name LIKE '%(i)%' 
            AND sheet_name = '2024-02-02(星期五)'
            AND cell_address = ?
        ''', (cell,))
        
        result = cursor.fetchone()
        if result:
            value = result[0]
            print(f"'{cell}': '{value}',")
    
    conn.close()

if __name__ == '__main__':
    get_exact_content()