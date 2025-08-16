#!/usr/bin/env python3
"""
檢查資料庫重複資料
分析complete_cell_data表格中的重複記錄
"""

import sqlite3
from datetime import datetime

def check_duplicate_data():
    """檢查資料庫中的重複資料"""
    db_path = "excel_report_converter/excel_reports.db"
    
    print("🔍 檢查資料庫重複資料...")
    print(f"⏰ 檢查時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. 檢查完全重複的記錄 (所有欄位相同)
        print("\n📊 1. 檢查完全重複記錄...")
        cursor.execute("""
            SELECT file_name, sheet_name, cell_address, cell_value, COUNT(*) as count
            FROM complete_cell_data 
            GROUP BY file_name, sheet_name, cell_address, cell_value, 
                     font_info, fill_info, border_info, alignment_info, 
                     is_merged, merge_range, is_top_left_of_merge
            HAVING COUNT(*) > 1
            ORDER BY count DESC
            LIMIT 10
        """)
        
        full_duplicates = cursor.fetchall()
        if full_duplicates:
            print(f"❌ 發現 {len(full_duplicates)} 組完全重複記錄:")
            for dup in full_duplicates:
                print(f"  - {dup[0][:30]}.../{dup[1]}/{dup[2]}: {dup[4]} 次重複")
        else:
            print("✅ 沒有發現完全重複記錄")
        
        # 2. 檢查相同位置重複 (檔案+工作表+儲存格位址相同)
        print("\n📊 2. 檢查相同位置重複...")
        cursor.execute("""
            SELECT file_name, sheet_name, cell_address, COUNT(*) as count
            FROM complete_cell_data 
            GROUP BY file_name, sheet_name, cell_address
            HAVING COUNT(*) > 1
            ORDER BY count DESC
            LIMIT 10
        """)
        
        position_duplicates = cursor.fetchall()
        if position_duplicates:
            print(f"❌ 發現 {len(position_duplicates)} 組相同位置重複:")
            for dup in position_duplicates:
                print(f"  - {dup[0][:30]}.../{dup[1]}/{dup[2]}: {dup[3]} 次重複")
                
                # 顯示重複內容的詳細資訊
                cursor.execute("""
                    SELECT cell_value, COUNT(*) as count
                    FROM complete_cell_data 
                    WHERE file_name = ? AND sheet_name = ? AND cell_address = ?
                    GROUP BY cell_value
                """, (dup[0], dup[1], dup[2]))
                
                values = cursor.fetchall()
                for val in values:
                    print(f"    值: '{val[0]}' ({val[1]} 次)")
        else:
            print("✅ 沒有發現相同位置重複")
        
        # 3. 檢查檔案重複 (相同檔案名但可能路徑不同)
        print("\n📊 3. 檢查檔案名重複...")
        cursor.execute("""
            SELECT file_name, COUNT(DISTINCT sheet_name) as sheet_count, 
                   COUNT(*) as total_records
            FROM complete_cell_data 
            GROUP BY file_name
            HAVING COUNT(*) > (
                SELECT AVG(record_count) * 2 
                FROM (
                    SELECT COUNT(*) as record_count 
                    FROM complete_cell_data 
                    GROUP BY file_name
                )
            )
            ORDER BY total_records DESC
            LIMIT 10
        """)
        
        file_duplicates = cursor.fetchall()
        if file_duplicates:
            print(f"⚠️ 發現 {len(file_duplicates)} 個可能重複的檔案:")
            for dup in file_duplicates:
                print(f"  - {dup[0][:50]}...: {dup[2]} 筆記錄, {dup[1]} 個工作表")
        else:
            print("✅ 沒有發現異常大量記錄的檔案")
        
        # 4. 統計總體重複情況
        print("\n📈 4. 總體統計...")
        
        cursor.execute("SELECT COUNT(*) FROM complete_cell_data")
        total_records = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) FROM (
                SELECT file_name, sheet_name, cell_address
                FROM complete_cell_data 
                GROUP BY file_name, sheet_name, cell_address
            )
        """)
        unique_positions = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT file_name) FROM complete_cell_data")
        unique_files = cursor.fetchone()[0]
        
        duplicate_ratio = ((total_records - unique_positions) / total_records * 100) if total_records > 0 else 0
        
        print(f"  - 總記錄數: {total_records:,}")
        print(f"  - 唯一位置: {unique_positions:,}")
        print(f"  - 唯一檔案: {unique_files:,}")
        print(f"  - 重複比例: {duplicate_ratio:.2f}%")
        
        if duplicate_ratio > 5:
            print("⚠️ 重複比例較高，建議進一步調查")
        elif duplicate_ratio > 0:
            print("✅ 重複比例在正常範圍內")
        else:
            print("✅ 沒有發現重複資料")
        
        conn.close()
        
        return duplicate_ratio < 5  # 返回是否在可接受範圍內
        
    except Exception as e:
        print(f"❌ 檢查重複資料時發生錯誤: {str(e)}")
        return False

if __name__ == "__main__":
    check_duplicate_data()