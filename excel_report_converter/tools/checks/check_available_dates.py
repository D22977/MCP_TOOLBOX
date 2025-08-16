#!/usr/bin/env python3
"""
檢查資料庫中有哪些日期的記錄
"""

import sqlite3
from datetime import datetime

def check_available_dates():
    """檢查資料庫中可用的日期"""
    db_path = "excel_reports.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔍 檢查資料庫中的可用日期...")
        print("=" * 50)
        
        # 1. 檢查快照記錄的日期
        print("\n📸 快照記錄日期:")
        cursor.execute("""
            SELECT DISTINCT DATE(created_at) as date, COUNT(*) as count
            FROM snapshot_log 
            GROUP BY DATE(created_at)
            ORDER BY date DESC
            LIMIT 10
        """)
        
        snapshot_dates = cursor.fetchall()
        if snapshot_dates:
            for date, count in snapshot_dates:
                print(f"  {date}: {count} 個快照")
        else:
            print("  ❌ 沒有快照記錄")
        
        # 2. 檢查監造報表日期
        print("\n📋 監造報表日期:")
        cursor.execute("""
            SELECT DISTINCT report_date, COUNT(*) as count
            FROM supervision_reports 
            GROUP BY report_date
            ORDER BY report_date DESC
            LIMIT 10
        """)
        
        supervision_dates = cursor.fetchall()
        if supervision_dates:
            for date, count in supervision_dates:
                print(f"  {date}: {count} 個監造報表")
        else:
            print("  ❌ 沒有監造報表")
        
        # 3. 檢查營造報表日期
        print("\n🏗️ 營造報表日期:")
        cursor.execute("""
            SELECT DISTINCT fill_date, COUNT(*) as count
            FROM report_data 
            WHERE fill_date IS NOT NULL
            GROUP BY fill_date
            ORDER BY fill_date DESC
            LIMIT 10
        """)
        
        construction_dates = cursor.fetchall()
        if construction_dates:
            for date, count in construction_dates:
                print(f"  {date}: {count} 個營造報表")
        else:
            print("  ❌ 沒有營造報表")
        
        # 4. 檢查是否有 2023 年的記錄
        print("\n🗓️ 2023年記錄統計:")
        
        # 快照記錄
        cursor.execute("""
            SELECT COUNT(*) FROM snapshot_log 
            WHERE created_at LIKE '2023%'
        """)
        snapshot_2023 = cursor.fetchone()[0]
        
        # 監造報表
        cursor.execute("""
            SELECT COUNT(*) FROM supervision_reports 
            WHERE report_date LIKE '2023%'
        """)
        supervision_2023 = cursor.fetchone()[0]
        
        # 營造報表
        cursor.execute("""
            SELECT COUNT(*) FROM report_data 
            WHERE fill_date LIKE '2023%'
        """)
        construction_2023 = cursor.fetchone()[0]
        
        print(f"  快照記錄: {snapshot_2023} 個")
        print(f"  監造報表: {supervision_2023} 個")
        print(f"  營造報表: {construction_2023} 個")
        
        # 5. 檢查最近的記錄
        print("\n⏰ 最近的記錄:")
        
        # 最近的快照
        cursor.execute("""
            SELECT file_name, created_at FROM snapshot_log 
            ORDER BY created_at DESC LIMIT 3
        """)
        recent_snapshots = cursor.fetchall()
        
        if recent_snapshots:
            print("  最近快照:")
            for file_name, created_at in recent_snapshots:
                print(f"    {created_at}: {file_name}")
        
        # 最近的監造報表
        cursor.execute("""
            SELECT filename, report_date, created_at FROM supervision_reports 
            ORDER BY created_at DESC LIMIT 3
        """)
        recent_supervision = cursor.fetchall()
        
        if recent_supervision:
            print("  最近監造報表:")
            for filename, report_date, created_at in recent_supervision:
                print(f"    {created_at}: {filename} ({report_date})")
        
        # 最近的營造報表
        cursor.execute("""
            SELECT source_file_name, fill_date, imported_at FROM report_data 
            ORDER BY imported_at DESC LIMIT 3
        """)
        recent_construction = cursor.fetchall()
        
        if recent_construction:
            print("  最近營造報表:")
            for filename, fill_date, imported_at in recent_construction:
                print(f"    {imported_at}: {filename} ({fill_date})")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 檢查失敗: {str(e)}")

if __name__ == '__main__':
    check_available_dates()