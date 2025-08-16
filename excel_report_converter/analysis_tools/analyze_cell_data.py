#!/usr/bin/env python3
"""
分析complete_cell_data表格結構
"""

import sqlite3

def analyze_cell_data():
    """分析complete_cell_data表格"""
    db_path = "excel_report_converter/excel_reports.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔍 分析 complete_cell_data 表格...")
        
        # 檢查表格結構
        cursor.execute("PRAGMA table_info(complete_cell_data)")
        columns = cursor.fetchall()
        
        print("📋 表格結構:")
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
        
        # 檢查資料樣本
        cursor.execute("SELECT * FROM complete_cell_data LIMIT 5")
        samples = cursor.fetchall()
        
        print("\n📊 資料樣本:")
        for i, sample in enumerate(samples, 1):
            print(f"  樣本 {i}: {sample}")
        
        # 檢查檔案類型分布
        cursor.execute("SELECT file_name, COUNT(*) as count FROM complete_cell_data GROUP BY file_name ORDER BY count DESC LIMIT 10")
        files = cursor.fetchall()
        
        print("\n📁 檔案分布 (前10個):")
        for file_name, count in files:
            file_type = "監造" if "(i)" in file_name else "營造" if "(c)" in file_name else "未知"
            print(f"  - {file_name[:50]}... : {count} 筆 ({file_type})")
        
        # 統計監造vs營造資料
        cursor.execute("SELECT COUNT(*) FROM complete_cell_data WHERE file_name LIKE '%(i)%'")
        supervision_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM complete_cell_data WHERE file_name LIKE '%(c)%'")
        construction_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM complete_cell_data")
        total_count = cursor.fetchone()[0]
        
        print(f"\n📈 資料統計:")
        print(f"  - 監造資料 (i): {supervision_count:,} 筆")
        print(f"  - 營造資料 (c): {construction_count:,} 筆")
        print(f"  - 其他資料: {total_count - supervision_count - construction_count:,} 筆")
        print(f"  - 總計: {total_count:,} 筆")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 分析時發生錯誤: {str(e)}")

if __name__ == "__main__":
    analyze_cell_data()