#!/usr/bin/env python3
"""
檢查資料讀取完整性
驗證日報表內的資料是否完全讀取到資料庫
"""

import sys
import os
import sqlite3
import pandas as pd
from pathlib import Path

sys.path.append('src')

def check_data_completeness():
    """檢查資料讀取完整性"""
    
    print("🔍 檢查資料讀取完整性")
    print("=" * 50)
    
    # 連接資料庫
    db_path = "excel_reports.db"
    if not os.path.exists(db_path):
        print(f"❌ 資料庫不存在: {db_path}")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 檢查資料庫表格
    print("📊 資料庫表格統計:")
    tables = ['report_data', 'supervision_reports', 'snapshot_log']
    
    for table in tables:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"  {table}: {count} 筆記錄")
        except sqlite3.OperationalError:
            print(f"  {table}: 表格不存在")
    
    # 檢查具體的日報表資料
    print("\n📋 日報表資料詳情:")
    
    # 檢查 report_data 表
    try:
        cursor.execute("""
            SELECT source_file_name, report_type, fill_date, 
                   LENGTH(raw_data) as raw_data_size,
                   LENGTH(cell_data) as cell_data_size
            FROM report_data 
            LIMIT 5
        """)
        
        results = cursor.fetchall()
        if results:
            print("  📄 report_data 表樣本:")
            for row in results:
                filename, report_type, fill_date, raw_size, cell_size = row
                print(f"    檔案: {filename}")
                print(f"    類型: {report_type}")
                print(f"    日期: {fill_date}")
                print(f"    原始資料大小: {raw_size} bytes")
                print(f"    儲存格資料大小: {cell_size} bytes")
                print("    ---")
        else:
            print("  ⚠️ report_data 表無資料")
            
    except sqlite3.OperationalError as e:
        print(f"  ❌ 查詢 report_data 失敗: {e}")
    
    # 檢查 supervision_reports 表
    try:
        cursor.execute("""
            SELECT filename, supervision_type, report_date,
                   total_cells, LENGTH(raw_data) as raw_data_size
            FROM supervision_reports 
            LIMIT 5
        """)
        
        results = cursor.fetchall()
        if results:
            print("  📄 supervision_reports 表樣本:")
            for row in results:
                filename, supervision_type, report_date, total_cells, raw_size = row
                print(f"    檔案: {filename}")
                print(f"    類型: {supervision_type}")
                print(f"    日期: {report_date}")
                print(f"    總儲存格數: {total_cells}")
                print(f"    原始資料大小: {raw_size} bytes")
                print("    ---")
        else:
            print("  ⚠️ supervision_reports 表無資料")
            
    except sqlite3.OperationalError as e:
        print(f"  ❌ 查詢 supervision_reports 失敗: {e}")
    
    # 檢查實際Excel檔案與資料庫的對比
    print("\n🔍 Excel檔案 vs 資料庫對比:")
    
    # 找一個實際的Excel檔案進行對比
    test_files = [
        "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
        "file_convert/監造日周月報表/日報表/113.02/2024-02-01~2024-02-29(s)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    ]
    
    for test_file in test_files:
        if os.path.exists(test_file):
            print(f"  📄 分析檔案: {Path(test_file).name}")
            
            try:
                # 讀取Excel檔案
                excel_file = pd.ExcelFile(test_file)
                sheet_names = excel_file.sheet_names
                
                print(f"    工作表數量: {len(sheet_names)}")
                print(f"    工作表名稱: {sheet_names}")
                
                total_excel_cells = 0
                for sheet_name in sheet_names:
                    df = pd.read_excel(test_file, sheet_name=sheet_name)
                    sheet_cells = len(df) * len(df.columns)
                    total_excel_cells += sheet_cells
                    print(f"    {sheet_name}: {len(df)} 行 x {len(df.columns)} 列 = {sheet_cells} 儲存格")
                
                print(f"    Excel總儲存格數: {total_excel_cells}")
                
                # 查詢資料庫中對應的記錄
                filename = Path(test_file).name
                cursor.execute("""
                    SELECT total_cells, LENGTH(raw_data) as raw_size
                    FROM supervision_reports 
                    WHERE filename = ?
                """, (filename,))
                
                db_result = cursor.fetchone()
                if db_result:
                    db_cells, db_size = db_result
                    print(f"    資料庫儲存格數: {db_cells}")
                    print(f"    資料庫資料大小: {db_size} bytes")
                    
                    if total_excel_cells == db_cells:
                        print("    ✅ 儲存格數量一致")
                    else:
                        print(f"    ❌ 儲存格數量不一致 (差異: {total_excel_cells - db_cells})")
                else:
                    print("    ⚠️ 資料庫中未找到對應記錄")
                
            except Exception as e:
                print(f"    ❌ 分析失敗: {str(e)}")
            
            print("    ---")
            break
    
    conn.close()
    
    print("\n🎯 完整性檢查完成")

if __name__ == '__main__':
    check_data_completeness()