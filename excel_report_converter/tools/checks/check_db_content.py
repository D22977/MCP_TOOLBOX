#!/usr/bin/env python3
"""
檢查資料庫內容
"""

import sqlite3
import os

def check_database_content():
    """檢查資料庫內容"""
    
    db_path = "excel_reports.db"
    
    if not os.path.exists(db_path):
        print(f"❌ 資料庫檔案不存在: {db_path}")
        return
    
    print(f"🔍 檢查資料庫: {db_path}")
    print("=" * 50)
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # 檢查所有表格
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        print(f"📋 資料庫表格: {len(tables)} 個")
        for table in tables:
            print(f"  - {table}")
        
        print()
        
        # 檢查關鍵表格的資料量
        key_tables = ['file_metadata', 'complete_cell_data', 'sheet_structure', 'report_data']
        
        for table in key_tables:
            if table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                print(f"📊 {table}: {count} 筆記錄")
                
                if count > 0:
                    # 顯示幾筆樣本資料
                    cursor.execute(f"SELECT * FROM {table} LIMIT 3")
                    columns = [description[0] for description in cursor.description]
                    rows = cursor.fetchall()
                    
                    print(f"  欄位: {', '.join(columns[:5])}...")  # 只顯示前5個欄位
                    for i, row in enumerate(rows, 1):
                        print(f"  樣本{i}: {str(row[:3])}...")  # 只顯示前3個值
            else:
                print(f"❌ {table}: 表格不存在")
        
        print()
        
        # 檢查file_metadata的詳細資訊
        if 'file_metadata' in tables:
            cursor.execute("""
                SELECT report_type, COUNT(*) as count, 
                       AVG(total_sheets) as avg_sheets,
                       AVG(total_cells) as avg_cells
                FROM file_metadata 
                WHERE report_type IS NOT NULL 
                GROUP BY report_type
            """)
            
            type_stats = cursor.fetchall()
            if type_stats:
                print("📈 報表類型統計:")
                for report_type, count, avg_sheets, avg_cells in type_stats:
                    print(f"  {report_type}: {count} 個檔案, 平均 {avg_sheets:.1f} 工作表, {avg_cells:.0f} 儲存格")
            else:
                print("⚠️ file_metadata 中沒有報表類型資料")

if __name__ == '__main__':
    check_database_content()