#!/usr/bin/env python3
"""
測試處理完整的日報檔案，看看為什麼只處理了一個工作表
"""

import sys
sys.path.append('src')

from supervision_report_processor_v2 import SupervisionReportProcessorV2

def test_process_daily_report():
    """測試處理日報檔案"""
    
    processor = SupervisionReportProcessorV2()
    
    file_path = "file_convert/監造日周月報表/監造日報表/2023-11-01~2023-11-30(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    print(f"🔍 測試處理日報檔案...")
    print(f"檔案: {file_path}")
    print("=" * 80)
    
    # 模擬處理過程
    result = processor.process_supervision_file(file_path)
    
    print(f"\n📊 處理結果:")
    print(f"成功: {result.get('success', False)}")
    
    if result.get('success'):
        print(f"檔案類型: {result.get('supervision_type', '未知')}")
        print(f"儲存記錄數: {result.get('total_saved', 0)}")
        
        saved_records = result.get('saved_records', [])
        print(f"\n📋 儲存的記錄:")
        for i, record in enumerate(saved_records, 1):
            print(f"  {i:2d}. ID {record.get('id')} - {record.get('date')} ({record.get('sheet')})")
            
        # 檢查是否包含2023-11-23
        target_found = False
        for record in saved_records:
            if record.get('date') == '2023-11-23':
                target_found = True
                print(f"\n🎯 找到目標日期記錄: ID {record.get('id')}")
        
        if not target_found:
            print(f"\n❌ 沒有找到 2023-11-23 的記錄")
            print(f"💡 可能原因:")
            print(f"  1. 重複記錄檢查跳過了")
            print(f"  2. 日期提取失敗")
            print(f"  3. 儲存過程失敗")
    else:
        print(f"❌ 處理失敗: {result.get('error', '未知錯誤')}")

if __name__ == '__main__':
    test_process_daily_report()