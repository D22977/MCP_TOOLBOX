#!/usr/bin/env python3
"""
檢查日報中是否包含 2023-11-23 的工作表
"""

import sqlite3
import json

def check_daily_report_sheets():
    """檢查日報中的工作表是否包含 2023-11-23"""
    db_path = "excel_reports.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔍 檢查日報中的 2023-11-23 工作表...")
        print("=" * 50)
        
        # 查詢所有 2023年11月的日報記錄
        cursor.execute("""
            SELECT id, filename, supervision_type, report_date, raw_data, analysis_result
            FROM supervision_reports 
            WHERE supervision_type LIKE '%日報%' 
            AND (report_date LIKE '2023-11%' OR filename LIKE '%2023-11%')
            ORDER BY report_date
        """)
        
        daily_reports = cursor.fetchall()
        
        print(f"📋 找到 {len(daily_reports)} 個 2023年11月日報:")
        
        found_target_date = False
        
        for report in daily_reports:
            report_id, filename, supervision_type, report_date, raw_data, analysis_result = report
            
            print(f"\n  📄 檢查報表 ID {report_id}:")
            print(f"    檔案: {filename}")
            print(f"    類型: {supervision_type}")
            print(f"    報表日期: {report_date}")
            
            # 解析 raw_data 或 analysis_result 來查找工作表
            sheets_found = []
            
            if raw_data:
                try:
                    raw_data_obj = json.loads(raw_data)
                    if isinstance(raw_data_obj, dict):
                        # 檢查是否有工作表資訊
                        if 'sheets_analysis' in raw_data_obj:
                            for sheet in raw_data_obj['sheets_analysis']:
                                sheet_name = sheet.get('sheet_name', '')
                                sheets_found.append(sheet_name)
                        elif 'sheet_name' in raw_data_obj:
                            sheets_found.append(raw_data_obj['sheet_name'])
                except:
                    pass
            
            if analysis_result:
                try:
                    analysis_obj = json.loads(analysis_result)
                    if isinstance(analysis_obj, dict):
                        if 'sheets_analysis' in analysis_obj:
                            for sheet in analysis_obj['sheets_analysis']:
                                sheet_name = sheet.get('sheet_name', '')
                                if sheet_name not in sheets_found:
                                    sheets_found.append(sheet_name)
                except:
                    pass
            
            if sheets_found:
                print(f"    工作表: {len(sheets_found)} 個")
                for sheet_name in sheets_found:
                    print(f"      - {sheet_name}")
                    # 檢查是否包含 2023-11-23
                    if '2023-11-23' in sheet_name or '2023/11/23' in sheet_name:
                        print(f"        🎯 找到目標日期！")
                        found_target_date = True
            else:
                print(f"    工作表: 無法解析")
        
        # 也檢查快照記錄中是否有相關資訊
        print(f"\n📸 檢查快照記錄中的工作表資訊:")
        cursor.execute("""
            SELECT id, file_name, sheet_name, report_type, created_at, sheet_structure
            FROM snapshot_log 
            WHERE file_name LIKE '%2023-11%' OR sheet_name LIKE '%2023-11-23%'
            ORDER BY created_at
        """)
        
        snapshots = cursor.fetchall()
        
        if snapshots:
            print(f"  找到 {len(snapshots)} 個相關快照:")
            for snapshot in snapshots:
                snapshot_id, file_name, sheet_name, report_type, created_at, sheet_structure = snapshot
                print(f"    ID: {snapshot_id}")
                print(f"    檔案: {file_name}")
                print(f"    工作表: {sheet_name}")
                print(f"    報表類型: {report_type}")
                print(f"    建立時間: {created_at}")
                
                if '2023-11-23' in sheet_name:
                    print(f"      🎯 找到目標日期快照！")
                    found_target_date = True
                
                print("    " + "-" * 30)
        else:
            print("  ❌ 沒有找到相關快照記錄")
        
        # 總結
        print(f"\n📊 搜尋結果:")
        if found_target_date:
            print("  ✅ 找到 2023-11-23 的記錄！")
        else:
            print("  ❌ 沒有找到 2023-11-23 的具體記錄")
            print("  💡 可能的原因:")
            print("    1. 該日期的工作表沒有被正確解析")
            print("    2. 該日期沒有報表資料")
            print("    3. 資料存儲在其他欄位中")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 檢查失敗: {str(e)}")

if __name__ == '__main__':
    check_daily_report_sheets()