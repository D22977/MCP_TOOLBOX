#!/usr/bin/env python3
"""
檢查 2023 年的具體日期記錄
"""

import sqlite3

def check_2023_dates():
    """檢查 2023 年的具體日期"""
    db_path = "excel_reports.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔍 檢查 2023 年的具體記錄...")
        print("=" * 50)
        
        # 查詢所有 2023 年的監造報表
        print("\n📋 2023年監造報表詳細記錄:")
        cursor.execute("""
            SELECT id, filename, supervision_type, report_date, created_at
            FROM supervision_reports 
            WHERE report_date LIKE '2023%'
            ORDER BY report_date
        """)
        
        supervision_2023 = cursor.fetchall()
        
        if supervision_2023:
            print(f"  找到 {len(supervision_2023)} 個 2023年監造報表:")
            for record in supervision_2023:
                print(f"    ID: {record[0]}")
                print(f"    檔案: {record[1]}")
                print(f"    類型: {record[2]}")
                print(f"    報表日期: {record[3]}")
                print(f"    建立時間: {record[4]}")
                print("    " + "-" * 40)
        else:
            print("  ❌ 沒有找到 2023年監造報表")
        
        # 檢查是否有接近 2023-11-23 的日期
        print(f"\n🎯 檢查 2023年11月的記錄:")
        cursor.execute("""
            SELECT id, filename, supervision_type, report_date, created_at
            FROM supervision_reports 
            WHERE report_date LIKE '2023-11%'
            ORDER BY report_date
        """)
        
        november_2023 = cursor.fetchall()
        
        if november_2023:
            print(f"  找到 {len(november_2023)} 個 2023年11月監造報表:")
            for record in november_2023:
                print(f"    ID: {record[0]}")
                print(f"    檔案: {record[1]}")
                print(f"    類型: {record[2]}")
                print(f"    報表日期: {record[3]}")
                print(f"    建立時間: {record[4]}")
                print("    " + "-" * 40)
        else:
            print("  ❌ 沒有找到 2023年11月監造報表")
        
        # 檢查檔案名稱中包含 2023-11-23 的記錄
        print(f"\n🔍 檢查檔案名稱包含 2023-11-23 的記錄:")
        cursor.execute("""
            SELECT id, filename, supervision_type, report_date, created_at
            FROM supervision_reports 
            WHERE filename LIKE '%2023-11-23%'
            ORDER BY created_at
        """)
        
        filename_match = cursor.fetchall()
        
        if filename_match:
            print(f"  找到 {len(filename_match)} 個檔案名稱包含 2023-11-23 的記錄:")
            for record in filename_match:
                print(f"    ID: {record[0]}")
                print(f"    檔案: {record[1]}")
                print(f"    類型: {record[2]}")
                print(f"    報表日期: {record[3]}")
                print(f"    建立時間: {record[4]}")
                print("    " + "-" * 40)
        else:
            print("  ❌ 沒有找到檔案名稱包含 2023-11-23 的記錄")
        
        # 檢查是否有相關的快照記錄
        print(f"\n📸 檢查相關快照記錄:")
        cursor.execute("""
            SELECT id, file_name, sheet_name, report_type, created_at
            FROM snapshot_log 
            WHERE file_name LIKE '%2023-11-23%' OR file_name LIKE '%2023%11%23%'
            ORDER BY created_at
        """)
        
        snapshot_match = cursor.fetchall()
        
        if snapshot_match:
            print(f"  找到 {len(snapshot_match)} 個相關快照記錄:")
            for record in snapshot_match:
                print(f"    ID: {record[0]}")
                print(f"    檔案: {record[1]}")
                print(f"    工作表: {record[2]}")
                print(f"    報表類型: {record[3]}")
                print(f"    建立時間: {record[4]}")
                print("    " + "-" * 40)
        else:
            print("  ❌ 沒有找到相關快照記錄")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 檢查失敗: {str(e)}")

if __name__ == '__main__':
    check_2023_dates()