#!/usr/bin/env python3
"""
分析監造報表A10的正確內容
找出我的轉換邏輯錯誤
"""

import sqlite3

def analyze_supervision_a10():
    """分析監造A10內容"""
    
    print("🔍 分析監造報表A10的正確內容")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect("excel_report_converter/excel_reports.db")
        cursor = conn.cursor()
        
        # 查詢監造報表的A10內容
        cursor.execute("""
            SELECT sheet_name, cell_value, file_name
            FROM complete_cell_data 
            WHERE cell_address = 'A10' 
            AND file_name LIKE '%(i)%'
            AND cell_value IS NOT NULL
            AND cell_value != ''
            ORDER BY sheet_name
            LIMIT 20
        """)
        
        rows = cursor.fetchall()
        
        if not rows:
            print("❌ 找不到監造報表的A10資料")
            return
        
        print(f"📋 找到 {len(rows)} 個監造A10資料:")
        
        for sheet_name, cell_value, file_name in rows:
            print(f"\n📅 {sheet_name}:")
            print(f"  📄 檔案: {file_name}")
            print(f"  📝 A10內容: {cell_value}")
        
        # 分析快照日期的A10
        print(f"\n🔍 分析快照日期的A10:")
        snapshot_dates = ['2024-02-01', '2024-02-15', '2024-02-29']
        
        for snapshot_date in snapshot_dates:
            cursor.execute("""
                SELECT cell_value
                FROM complete_cell_data 
                WHERE cell_address = 'A10' 
                AND file_name LIKE '%(i)%'
                AND sheet_name LIKE ?
                AND cell_value IS NOT NULL
            """, (f"{snapshot_date}%",))
            
            result = cursor.fetchone()
            if result:
                print(f"  📸 {snapshot_date}: {result[0]}")
            else:
                print(f"  ❌ {snapshot_date}: 無資料")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 分析失敗: {e}")

if __name__ == '__main__':
    analyze_supervision_a10()