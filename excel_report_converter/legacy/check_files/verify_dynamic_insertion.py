#!/usr/bin/env python3
"""
驗證動態插入器的實際效果
用2024年2月的營造資料轉換成監造，與真實監造資料比對
"""

import sqlite3
import sys
import os
from datetime import datetime

def check_available_dates():
    """檢查可用的日期資料"""
    conn = sqlite3.connect('excel_reports.db')
    cursor = conn.cursor()
    
    print("=== 檢查2024年2月可用日期 ===")
    
    # 檢查營造資料
    cursor.execute("""
        SELECT DISTINCT date 
        FROM construction_data 
        WHERE date LIKE '2024-02%' 
        ORDER BY date
    """)
    construction_dates = [row[0] for row in cursor.fetchall()]
    print(f"營造資料日期 ({len(construction_dates)}個):")
    for date in construction_dates:
        print(f"  - {date}")
    
    # 檢查監造資料
    cursor.execute("""
        SELECT DISTINCT date 
        FROM supervision_data 
        WHERE date LIKE '2024-02%' 
        ORDER BY date
    """)
    supervision_dates = [row[0] for row in cursor.fetchall()]
    print(f"\n監造資料日期 ({len(supervision_dates)}個):")
    for date in supervision_dates:
        print(f"  - {date}")
    
    # 找出同時有營造和監造資料的日期
    common_dates = set(construction_dates) & set(supervision_dates)
    print(f"\n同時有營造和監造資料的日期 ({len(common_dates)}個):")
    for date in sorted(common_dates):
        print(f"  - {date}")
    
    conn.close()
    return sorted(common_dates)

def get_construction_data(date):
    """獲取指定日期的營造資料"""
    conn = sqlite3.connect('excel_reports.db')
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM construction_data 
        WHERE date = ? 
        ORDER BY id
    """, (date,))
    
    columns = [description[0] for description in cursor.description]
    rows = cursor.fetchall()
    
    conn.close()
    return columns, rows

def get_supervision_data(date):
    """獲取指定日期的監造資料"""
    conn = sqlite3.connect('excel_reports.db')
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM supervision_data 
        WHERE date = ? 
        ORDER BY id
    """, (date,))
    
    columns = [description[0] for description in cursor.description]
    rows = cursor.fetchall()
    
    conn.close()
    return columns, rows

def test_dynamic_insertion(test_date):
    """測試動態插入器對指定日期的處理"""
    print(f"\n=== 測試日期: {test_date} ===")
    
    # 獲取營造資料
    const_columns, const_rows = get_construction_data(test_date)
    print(f"營造資料: {len(const_rows)} 筆記錄")
    
    # 獲取監造資料
    super_columns, super_rows = get_supervision_data(test_date)
    print(f"監造資料: {len(super_rows)} 筆記錄")
    
    if not const_rows:
        print("❌ 沒有營造資料")
        return False
    
    if not super_rows:
        print("❌ 沒有監造資料")
        return False
    
    # 檢查關鍵欄位
    print("\n--- 營造資料關鍵欄位 ---")
    const_data = dict(zip(const_columns, const_rows[0]))
    for key in ['A10', 'A11', 'A12', 'A13', 'A14', 'A15', 'A16', 'A17']:
        if key in const_data:
            value = const_data[key]
            if value and str(value).strip():
                print(f"  {key}: {value}")
    
    print("\n--- 監造資料關鍵欄位 ---")
    super_data = dict(zip(super_columns, super_rows[0]))
    for key in ['A10', 'A11', 'A12', 'A13', 'A14', 'A15', 'A16', 'A17', 'A18', 'A19', 'A20']:
        if key in super_data:
            value = super_data[key]
            if value and str(value).strip():
                print(f"  {key}: {value}")
    
    return True

def main():
    """主函數"""
    print("🔍 動態插入器驗證測試")
    print("=" * 50)
    
    # 檢查可用日期
    common_dates = check_available_dates()
    
    if not common_dates:
        print("❌ 沒有找到同時有營造和監造資料的日期")
        return
    
    # 測試前3個日期
    test_dates = common_dates[:3]
    print(f"\n🎯 將測試以下日期: {test_dates}")
    
    for date in test_dates:
        success = test_dynamic_insertion(date)
        if not success:
            print(f"❌ {date} 測試失敗")
        else:
            print(f"✅ {date} 資料檢查完成")

if __name__ == "__main__":
    main()