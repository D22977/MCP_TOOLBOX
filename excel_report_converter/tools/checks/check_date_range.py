#!/usr/bin/env python3
"""
檢查 2023.11.09~2023.11.12 期間的資料
"""

import sqlite3
import pandas as pd

def check_date_range():
    """檢查指定日期範圍的資料"""
    
    # 連接資料庫
    conn = sqlite3.connect('excel_reports.db')
    
    # 查詢 2023.11.09~2023.11.12 的資料
    query = '''
    SELECT report_date, filename, supervision_type, total_cells, sheet_count, construction_progress
    FROM supervision_reports 
    WHERE report_date BETWEEN '2023-11-09' AND '2023-11-12'
    ORDER BY report_date
    '''
    
    df = pd.read_sql_query(query, conn)
    print('📊 2023.11.09~2023.11.12 期間的監造報表:')
    print('=' * 60)
    
    if len(df) > 0:
        print(df.to_string(index=False))
        print(f'\n📈 統計資訊:')
        print(f'  總記錄數: {len(df)}')
        print(f'  平均總格數: {df["total_cells"].mean():.1f}')
        print(f'  平均工作表數: {df["sheet_count"].mean():.1f}')
        if df["construction_progress"].notna().any():
            print(f'  平均施工進度: {df["construction_progress"].mean():.1f}%')
        
        # 檢查是否有快照記錄
        print(f'\n📸 檢查相關快照記錄:')
        snapshot_query = '''
        SELECT created_at, file_name, report_type, total_rows, total_cols
        FROM snapshot_log 
        WHERE file_name LIKE '%2023-11-09%' OR file_name LIKE '%2023-11-10%' 
           OR file_name LIKE '%2023-11-11%' OR file_name LIKE '%2023-11-12%'
        '''
        
        snapshot_df = pd.read_sql_query(snapshot_query, conn)
        if len(snapshot_df) > 0:
            print(snapshot_df.to_string(index=False))
        else:
            print('✅ 沒有快照記錄 - 表示這些日期的報表是正常的')
            
    else:
        print('❌ 沒有找到 2023.11.09~2023.11.12 期間的記錄')
    
    conn.close()
    return len(df) > 0

if __name__ == '__main__':
    check_date_range()