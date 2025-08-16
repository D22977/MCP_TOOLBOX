#!/usr/bin/env python3
"""
檢查原始檔案中H5的實際內容
"""

import sqlite3

def check_h5_values():
    """檢查H5的實際內容"""
    
    print("🔍 檢查原始檔案中H5的內容")
    print("=" * 50)
    
    conn = sqlite3.connect("excel_report_converter/excel_reports.db")
    cursor = conn.cursor()
    
    # 檢查幾個不同日期的H5內容
    test_dates = [
        '2024-02-01(星期四)', 
        '2024-02-02(星期五)', 
        '2024-02-05(星期一)', 
        '2024-02-10(星期六)',
        '2024-02-20(星期二)'
    ]
    
    for sheet_name in test_dates:
        cursor.execute("""
            SELECT cell_value
            FROM complete_cell_data 
            WHERE file_name LIKE '%(i)%' 
            AND sheet_name = ?
            AND cell_address = 'H5'
        """, (sheet_name,))
        
        result = cursor.fetchone()
        value = result[0] if result else 'None'
        print(f"  {sheet_name}: {value}")
    
    conn.close()

if __name__ == '__main__':
    check_h5_values()