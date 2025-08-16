#!/usr/bin/env python3
"""
檢查資料庫中的監造資料
"""

import sqlite3

def check_supervision_data():
    """檢查監造資料"""
    
    print("🔍 檢查資料庫中的監造資料...")
    
    try:
        conn = sqlite3.connect("excel_report_converter/excel_reports.db")
        cursor = conn.cursor()
        
        # 檢查所有監造檔案
        cursor.execute("""
            SELECT DISTINCT file_name, COUNT(*) as cell_count
            FROM complete_cell_data 
            WHERE file_name LIKE '%(i)%'
            GROUP BY file_name
            ORDER BY file_name
        """)
        
        supervision_files = cursor.fetchall()
        
        print(f"📊 監造檔案數量: {len(supervision_files)}")
        
        for file_name, cell_count in supervision_files:
            print(f"📄 {file_name}: {cell_count} 筆儲存格")
        
        # 檢查工作表
        cursor.execute("""
            SELECT DISTINCT sheet_name, COUNT(*) as cell_count
            FROM complete_cell_data 
            WHERE file_name LIKE '%(i)%'
            GROUP BY sheet_name
            ORDER BY sheet_name
            LIMIT 10
        """)
        
        supervision_sheets = cursor.fetchall()
        
        print(f"\n📋 監造工作表 (前10個):")
        for sheet_name, cell_count in supervision_sheets:
            print(f"📄 {sheet_name}: {cell_count} 筆儲存格")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 檢查失敗: {e}")

if __name__ == "__main__":
    check_supervision_data()