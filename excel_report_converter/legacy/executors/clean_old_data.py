#!/usr/bin/env python3
"""
清理舊資料，保留新的完整格式資料
"""

import sqlite3
import os

def clean_old_data():
    """清理舊資料"""
    
    print("🧹 清理舊資料，保留完整格式資料")
    print("=" * 50)
    
    db_path = "excel_reports.db"
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # 檢查清理前的狀況
        print("📊 清理前狀況:")
        
        cursor.execute("SELECT COUNT(*) FROM report_data")
        old_report_count = cursor.fetchone()[0]
        print(f"  report_data: {old_report_count} 筆")
        
        cursor.execute("SELECT COUNT(*) FROM complete_cell_data")
        complete_cell_count = cursor.fetchone()[0]
        print(f"  complete_cell_data: {complete_cell_count} 筆")
        
        cursor.execute("SELECT COUNT(*) FROM file_metadata")
        file_metadata_count = cursor.fetchone()[0]
        print(f"  file_metadata: {file_metadata_count} 筆")
        
        # 找出有完整格式資料的檔案
        cursor.execute("""
            SELECT DISTINCT file_name FROM complete_cell_data
        """)
        files_with_complete_data = [row[0] for row in cursor.fetchall()]
        print(f"\n📋 有完整格式資料的檔案: {len(files_with_complete_data)} 個")
        for filename in files_with_complete_data:
            print(f"  - {filename}")
        
        # 清理沒有完整格式資料的舊記錄
        print(f"\n🧹 開始清理...")
        
        # 清理report_data中沒有對應complete_cell_data的記錄
        if files_with_complete_data:
            placeholders = ','.join(['?' for _ in files_with_complete_data])
            
            cursor.execute(f"""
                DELETE FROM report_data 
                WHERE source_file_name NOT IN ({placeholders})
            """, files_with_complete_data)
            
            deleted_report = cursor.rowcount
            print(f"  刪除舊 report_data: {deleted_report} 筆")
            
            # 清理file_metadata中沒有對應complete_cell_data的記錄
            cursor.execute(f"""
                DELETE FROM file_metadata 
                WHERE file_name NOT IN ({placeholders})
            """, files_with_complete_data)
            
            deleted_metadata = cursor.rowcount
            print(f"  刪除舊 file_metadata: {deleted_metadata} 筆")
        
        # 更新file_metadata中的報表類型
        print(f"\n🔄 更新報表類型...")
        
        for filename in files_with_complete_data:
            if '營造' in filename or '(c)' in filename:
                report_type = '營造日報'
            elif '監造' in filename or '(s)' in filename or '(i)' in filename:
                report_type = '監造日報'
            else:
                report_type = 'unknown'
            
            cursor.execute("""
                UPDATE file_metadata 
                SET report_type = ? 
                WHERE file_name = ?
            """, (report_type, filename))
            
            print(f"  更新 {os.path.basename(filename)}: {report_type}")
        
        conn.commit()
        
        # 檢查清理後的狀況
        print(f"\n📊 清理後狀況:")
        
        cursor.execute("SELECT COUNT(*) FROM report_data")
        new_report_count = cursor.fetchone()[0]
        print(f"  report_data: {new_report_count} 筆")
        
        cursor.execute("SELECT COUNT(*) FROM complete_cell_data")
        complete_cell_count = cursor.fetchone()[0]
        print(f"  complete_cell_data: {complete_cell_count} 筆")
        
        cursor.execute("SELECT COUNT(*) FROM file_metadata")
        file_metadata_count = cursor.fetchone()[0]
        print(f"  file_metadata: {file_metadata_count} 筆")
        
        # 顯示報表類型統計
        cursor.execute("""
            SELECT report_type, COUNT(*) as count, 
                   AVG(total_sheets) as avg_sheets,
                   AVG(total_cells) as avg_cells
            FROM file_metadata 
            WHERE report_type IS NOT NULL 
            GROUP BY report_type
            ORDER BY count DESC
        """)
        
        type_stats = cursor.fetchall()
        if type_stats:
            print(f"\n📈 報表類型統計:")
            for report_type, count, avg_sheets, avg_cells in type_stats:
                print(f"  {report_type}: {count} 個檔案, 平均 {avg_sheets:.1f} 工作表, {avg_cells:.0f} 儲存格")

if __name__ == '__main__':
    clean_old_data()