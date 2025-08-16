#!/usr/bin/env python3
"""
創建測試Excel檔案
"""

import sqlite3
import openpyxl
from openpyxl.workbook import Workbook

def create_test_file():
    print('🏗️ 從資料庫重建測試檔案...')
    
    conn = sqlite3.connect('excel_reports.db')
    cursor = conn.cursor()
    
    # 獲取第一個檔案的第一個工作表資料
    cursor.execute('''
        SELECT DISTINCT sheet_name 
        FROM complete_cell_data 
        WHERE file_name = "2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
        LIMIT 1
    ''')
    
    result = cursor.fetchone()
    if not result:
        print('❌ 找不到資料')
        return
    
    sheet_name = result[0]
    print(f'📄 重建工作表: {sheet_name}')
    
    # 獲取該工作表的儲存格資料
    cursor.execute('''
        SELECT row_index, column_index, cell_value
        FROM complete_cell_data 
        WHERE file_name = "2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
        AND sheet_name = ?
        AND cell_value IS NOT NULL
        LIMIT 100
    ''', (sheet_name,))
    
    cells = cursor.fetchall()
    
    # 創建新的Excel檔案
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name
    
    # 填入資料
    for row_idx, col_idx, value in cells:
        ws.cell(row=row_idx, column=col_idx, value=value)
    
    # 儲存測試檔案
    test_file = 'test_sample.xlsx'
    wb.save(test_file)
    
    print(f'✅ 測試檔案已創建: {test_file}')
    print(f'📊 包含 {len(cells)} 個儲存格')
    
    conn.close()
    return test_file

if __name__ == '__main__':
    create_test_file()