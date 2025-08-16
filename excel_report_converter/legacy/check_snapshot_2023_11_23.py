#!/usr/bin/env python3
"""
查詢 2023-11-23 的快照記錄
"""

import sqlite3
import json
from datetime import datetime

def check_snapshots_for_date(target_date="2023-11-23"):
    """查詢指定日期的快照記錄"""
    db_path = "excel_reports.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print(f"🔍 查詢 {target_date} 的快照記錄...")
        print("=" * 60)
        
        # 1. 查詢 snapshot_log 表中的快照記錄
        print("\n📸 快照記錄 (snapshot_log):")
        cursor.execute("""
            SELECT id, file_name, sheet_name, report_type, created_at, 
                   total_rows, total_cols, file_hash
            FROM snapshot_log 
            WHERE created_at LIKE ? OR file_name LIKE ?
            ORDER BY created_at
        """, (f"{target_date}%", f"%{target_date}%"))
        
        snapshots = cursor.fetchall()
        
        if snapshots:
            for snapshot in snapshots:
                print(f"  ID: {snapshot[0]}")
                print(f"  檔案: {snapshot[1]}")
                print(f"  工作表: {snapshot[2]}")
                print(f"  報表類型: {snapshot[3]}")
                print(f"  建立時間: {snapshot[4]}")
                print(f"  大小: {snapshot[5]}行 x {snapshot[6]}列")
                print(f"  檔案雜湊: {snapshot[7][:16]}...")
                print("  " + "-" * 40)
        else:
            print("  ❌ 沒有找到快照記錄")
        
        # 2. 查詢監造報表 (supervision_reports)
        print(f"\n📋 監造報表 ({target_date}):")
        cursor.execute("""
            SELECT id, filename, supervision_type, report_date, 
                   supervisor_name, construction_progress, created_at
            FROM supervision_reports 
            WHERE report_date = ? OR filename LIKE ?
            ORDER BY created_at
        """, (target_date, f"%{target_date}%"))
        
        supervision_reports = cursor.fetchall()
        
        if supervision_reports:
            for report in supervision_reports:
                print(f"  ID: {report[0]}")
                print(f"  檔案: {report[1]}")
                print(f"  類型: {report[2]}")
                print(f"  報表日期: {report[3]}")
                print(f"  監造人: {report[4] or '未知'}")
                print(f"  進度: {report[5] or '未知'}%")
                print(f"  建立時間: {report[6]}")
                print("  " + "-" * 40)
        else:
            print("  ❌ 沒有找到監造報表")
        
        # 3. 查詢營造報表 (report_data)
        print(f"\n🏗️ 營造報表 ({target_date}):")
        cursor.execute("""
            SELECT id, source_file_name, report_type, fill_date, 
                   responsible_person, progress_value, imported_at
            FROM report_data 
            WHERE fill_date = ? OR source_file_name LIKE ?
            ORDER BY imported_at
        """, (target_date, f"%{target_date}%"))
        
        construction_reports = cursor.fetchall()
        
        if construction_reports:
            for report in construction_reports:
                print(f"  ID: {report[0]}")
                print(f"  檔案: {report[1]}")
                print(f"  類型: {report[2]}")
                print(f"  填報日期: {report[3]}")
                print(f"  負責人: {report[4] or '未知'}")
                print(f"  進度: {report[5] or '未知'}")
                print(f"  匯入時間: {report[6]}")
                print("  " + "-" * 40)
        else:
            print("  ❌ 沒有找到營造報表")
        
        # 4. 統計摘要
        print(f"\n📊 統計摘要:")
        print(f"  快照記錄: {len(snapshots)} 個")
        print(f"  監造報表: {len(supervision_reports)} 個")
        print(f"  營造報表: {len(construction_reports)} 個")
        
        # 5. 檢查是否有相關的差異分析記錄
        print(f"\n🔍 差異分析記錄:")
        cursor.execute("""
            SELECT id, diff_type, diff_severity, similarity_score, analysis_date
            FROM supervision_construction_diff 
            WHERE target_date = ?
            ORDER BY analysis_date
        """, (target_date,))
        
        diff_records = cursor.fetchall()
        
        if diff_records:
            for diff in diff_records:
                print(f"  ID: {diff[0]}")
                print(f"  差異類型: {diff[1]}")
                print(f"  嚴重程度: {diff[2]}")
                print(f"  相似度: {diff[3]}")
                print(f"  分析時間: {diff[4]}")
                print("  " + "-" * 40)
        else:
            print("  ❌ 沒有找到差異分析記錄")
        
        conn.close()
        
        return {
            'snapshots': len(snapshots),
            'supervision_reports': len(supervision_reports),
            'construction_reports': len(construction_reports),
            'diff_records': len(diff_records)
        }
        
    except Exception as e:
        print(f"❌ 查詢失敗: {str(e)}")
        return None

if __name__ == '__main__':
    result = check_snapshots_for_date("2023-11-23")
    
    if result:
        print(f"\n✅ 查詢完成")
        if result['snapshots'] > 0 or result['supervision_reports'] > 0 or result['construction_reports'] > 0:
            print("🎯 找到相關記錄！")
        else:
            print("⚠️ 沒有找到 2023-11-23 的相關記錄")
    else:
        print("❌ 查詢過程中發生錯誤")