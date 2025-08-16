#!/usr/bin/env python3
"""
找出最佳的範本工作表
從資料庫數據中找出最多格式的非快照工作表
"""

import sqlite3
from collections import defaultdict

def find_best_template_sheet():
    """找出最佳的範本工作表"""
    
    print("🔍 找出最佳的範本工作表")
    print("=" * 50)
    
    conn = sqlite3.connect("excel_report_converter/excel_reports.db")
    cursor = conn.cursor()
    
    # 查詢所有工作表的儲存格數量
    cursor.execute("""
        SELECT sheet_name, COUNT(*) as cell_count
        FROM complete_cell_data 
        WHERE file_name LIKE '%(i)%' 
        GROUP BY sheet_name 
        ORDER BY cell_count DESC
    """)
    
    sheet_stats = cursor.fetchall()
    
    print("📊 各工作表儲存格數量:")
    for sheet_name, cell_count in sheet_stats[:10]:  # 顯示前10個
        print(f"  {sheet_name}: {cell_count} 個儲存格")
    
    # 找出快照日期 (之前知道的)
    snapshot_dates = ['2024-02-01', '2024-02-15', '2024-02-29']
    
    print(f"\\n📸 已知快照日期: {snapshot_dates}")
    
    # 找出最多儲存格的非快照工作表
    best_sheet = None
    best_count = 0
    
    for sheet_name, cell_count in sheet_stats:
        is_snapshot = any(date in sheet_name for date in snapshot_dates)
        
        if not is_snapshot and cell_count > best_count:
            best_sheet = sheet_name
            best_count = cell_count
    
    print(f"\\n🎯 最佳範本工作表: {best_sheet}")
    print(f"📊 儲存格數量: {best_count}")
    
    # 檢查這個工作表的重要儲存格
    if best_sheet:
        print(f"\\n🔍 檢查 {best_sheet} 的重要儲存格:")
        
        important_cells = ['A1', 'A2', 'A3', 'A4', 'B3', 'B4', 'B5', 'B6', 'D6', 'G3', 'H5']
        
        for cell in important_cells:
            cursor.execute("""
                SELECT cell_value
                FROM complete_cell_data 
                WHERE file_name LIKE '%(i)%' 
                AND sheet_name = ?
                AND cell_address = ?
            """, (best_sheet, cell))
            
            result = cursor.fetchone()
            value = result[0] if result else "None"
            print(f"  {cell}: {value}")
    
    conn.close()
    return best_sheet

if __name__ == '__main__':
    find_best_template_sheet()