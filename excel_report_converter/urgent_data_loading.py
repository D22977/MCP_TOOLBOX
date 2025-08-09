#!/usr/bin/env python3
"""
緊急資料載入：處理10月監造報表和營造報表
回答用戶的關鍵問題
"""

import sys
import os
import pandas as pd
from pathlib import Path

# 添加路徑
sys.path.append('src')
from supervision_report_processor_v2 import SupervisionReportProcessorV2

def urgent_data_loading():
    """緊急載入關鍵資料"""
    
    print("🚨 緊急資料載入 - 回答用戶關鍵問題")
    print("=" * 60)
    
    processor = SupervisionReportProcessorV2()
    
    # 1. 載入10月監造報表
    print("📊 Step 1: 載入10月監造報表")
    oct_supervision_file = "file_convert/監造日周月報表/監造日報表/2023-10-01~2023-10-27~10-31(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if os.path.exists(oct_supervision_file):
        print(f"  ✅ 找到10月監造報表: {Path(oct_supervision_file).name}")
        
        try:
            result = processor.process_supervision_file(oct_supervision_file)
            if result['success']:
                print(f"  ✅ 成功處理10月監造報表")
                print(f"  📊 處理記錄數: {result.get('total_saved', 0)}")
            else:
                print(f"  ❌ 處理失敗: {result.get('error', 'Unknown error')}")
        except Exception as e:
            print(f"  ❌ 處理異常: {e}")
    else:
        print(f"  ❌ 10月監造報表不存在: {oct_supervision_file}")
    
    # 2. 載入關鍵營造報表
    print(f"\n📊 Step 2: 載入關鍵營造報表")
    key_construction_files = [
        "file_convert/營造日周月報表/日報表/112.10/2023-10-01~2023-10-31(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
        "file_convert/營造日周月報表/日報表/112.11/2023-11-01~2023-11-30(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
        "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    ]
    
    construction_loaded = 0
    for file_path in key_construction_files:
        if os.path.exists(file_path):
            print(f"  📄 處理: {Path(file_path).name}")
            try:
                # 使用SupervisionReportProcessorV2處理營造報表
                result = processor.process_supervision_file(file_path)
                
                if result.get('success', False):
                    construction_loaded += 1
                    print(f"    ✅ 處理成功，記錄數: {result.get('total_saved', 0)}")
                else:
                    print(f"    ❌ 處理失敗: {result.get('error', 'Unknown')}")
                    
            except Exception as e:
                print(f"    ❌ 處理異常: {e}")
        else:
            print(f"  ❌ 檔案不存在: {Path(file_path).name}")
    
    print(f"\n📊 營造報表載入完成: {construction_loaded}/{len(key_construction_files)}")
    
    # 3. 驗證載入結果
    print(f"\n📊 Step 3: 驗證載入結果")
    
    import sqlite3
    conn = sqlite3.connect('excel_reports.db')
    
    # 檢查10月監造報表
    oct_query = '''
    SELECT report_date, filename, supervision_type, total_cells
    FROM supervision_reports 
    WHERE report_date BETWEEN '2023-10-28' AND '2023-10-31'
    ORDER BY report_date
    '''
    
    oct_df = pd.read_sql_query(oct_query, conn)
    print(f"  📊 10月監造報表記錄: {len(oct_df)} 筆")
    
    if len(oct_df) > 0:
        print("  📋 10月資料詳情:")
        for _, row in oct_df.iterrows():
            print(f"    {row['report_date']}: {row['total_cells']} 格")
    
    # 檢查快照記錄
    snapshot_query = '''
    SELECT file_name, sheet_name, created_at
    FROM snapshot_log 
    WHERE file_name LIKE '%2023-10%'
    ORDER BY created_at
    '''
    
    snapshot_df = pd.read_sql_query(snapshot_query, conn)
    print(f"  📸 10月快照記錄: {len(snapshot_df)} 個")
    
    if len(snapshot_df) > 0:
        print("  📸 快照詳情:")
        for _, row in snapshot_df.iterrows():
            print(f"    {row['created_at']}: {row['sheet_name']}")
    
    conn.close()
    
    # 4. 生成大數據判定
    print(f"\n🎯 Step 4: 大數據判定")
    
    if len(oct_df) >= 4:  # 有10/28-31的資料
        if len(snapshot_df) == 0:
            judgment = "10/28-31均為正常範本（無快照記錄）"
        elif len(snapshot_df) == 1 and '31' in str(snapshot_df.iloc[0]['sheet_name']):
            judgment = "10/31為異常，10/28-30為正常範本（符合預期）"
        else:
            judgment = f"多日異常（{len(snapshot_df)}個快照），需進一步分析"
    else:
        judgment = f"資料不完整（只有{len(oct_df)}筆記錄），無法判定"
    
    print(f"  🎯 大數據判定結果: {judgment}")
    
    return {
        'oct_supervision_loaded': len(oct_df) > 0,
        'oct_records_count': len(oct_df),
        'oct_snapshots_count': len(snapshot_df),
        'construction_loaded': construction_loaded,
        'big_data_judgment': judgment
    }

if __name__ == '__main__':
    result = urgent_data_loading()
    
    print(f"\n🎉 緊急載入完成!")
    print(f"📊 10月監造報表: {'✅ 已載入' if result['oct_supervision_loaded'] else '❌ 載入失敗'}")
    print(f"📊 營造報表: {result['construction_loaded']} 個檔案已處理")
    print(f"🎯 判定結果: {result['big_data_judgment']}")