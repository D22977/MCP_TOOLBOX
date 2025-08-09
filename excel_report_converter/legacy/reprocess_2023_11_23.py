#!/usr/bin/env python3
"""
重新處理 2023-11-23 記錄，創建快照
"""

import sys
import sqlite3
sys.path.append('src')

from supervision_report_processor_v2 import SupervisionReportProcessorV2

def reprocess_2023_11_23():
    """重新處理 2023-11-23 記錄"""
    
    print(f"🔄 重新處理 2023-11-23 記錄...")
    print("=" * 60)
    
    # 1. 先刪除現有的營造報表記錄 (ID 53)
    db_path = "excel_reports.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 刪除 ID 53 的記錄
        cursor.execute("DELETE FROM report_data WHERE id = 53")
        deleted_count = cursor.rowcount
        
        conn.commit()
        conn.close()
        
        print(f"🗑️ 已刪除 {deleted_count} 個營造報表記錄 (ID 53)")
        
    except Exception as e:
        print(f"❌ 刪除記錄失敗: {str(e)}")
        return
    
    # 2. 重新處理檔案
    processor = SupervisionReportProcessorV2()
    
    file_path = "file_convert/監造日周月報表/監造日報表/2023-11-01~2023-11-30(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    print(f"\n📄 重新處理檔案: {file_path}")
    
    # 只處理 2023-11-23 這一個工作表
    import pandas as pd
    
    try:
        # 讀取檔案資訊
        from pathlib import Path
        import hashlib
        
        file_path_obj = Path(file_path)
        file_info = {
            'filename': file_path_obj.name,
            'filepath': str(file_path_obj),
            'file_size': file_path_obj.stat().st_size,
            'file_hash': hashlib.md5(open(file_path, 'rb').read()).hexdigest()
        }
        
        # 判斷報表類型
        supervision_type = processor._determine_supervision_type(file_info['filepath'])
        print(f"📊 檔案類型: {supervision_type}")
        
        # 讀取 2023-11-23 工作表
        sheet_name = "2023-11-23(星期四)"
        report_date = "2023-11-23"
        
        # 讀取工作表內容
        sheet_data = processor._read_sheet_content(file_path, sheet_name)
        
        print(f"📋 工作表: {sheet_name}")
        print(f"📅 報表日期: {report_date}")
        print(f"📊 工作表大小: {sheet_data.get('dimensions', {}).get('rows', 0)} 行 x {sheet_data.get('dimensions', {}).get('columns', 0)} 列")
        
        # 儲存監造報表記錄
        record_id = processor._save_supervision_record(
            file_info, supervision_type, report_date, sheet_name, sheet_data
        )
        
        if record_id:
            print(f"✅ 成功儲存監造報表記錄: ID {record_id}")
            
            # 檢查是否創建了快照
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, file_name, sheet_name, report_type, created_at
                FROM snapshot_log 
                WHERE file_name LIKE '%2023-11%' AND sheet_name LIKE '%2023-11-23%'
                ORDER BY created_at DESC
                LIMIT 1
            """)
            
            snapshot = cursor.fetchone()
            
            if snapshot:
                print(f"📸 成功創建快照記錄: ID {snapshot[0]}")
                print(f"   檔案: {snapshot[1]}")
                print(f"   工作表: {snapshot[2]}")
                print(f"   報表類型: {snapshot[3]}")
                print(f"   建立時間: {snapshot[4]}")
            else:
                print(f"❌ 沒有創建快照記錄")
            
            conn.close()
            
        else:
            print(f"❌ 儲存監造報表記錄失敗")
        
    except Exception as e:
        print(f"❌ 重新處理失敗: {str(e)}")

if __name__ == '__main__':
    reprocess_2023_11_23()