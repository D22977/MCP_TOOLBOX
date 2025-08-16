#!/usr/bin/env python3
"""
檢查 A1 儲存格內容
"""

import sqlite3

def check_a1_content():
    """檢查資料庫中 A1 儲存格的內容"""
    
    conn = sqlite3.connect('excel_reports.db')
    cursor = conn.cursor()
    
    # 檢查 A1 儲存格內容
    cursor.execute('''
        SELECT file_name, sheet_name, cell_address, cell_value 
        FROM complete_cell_data 
        WHERE cell_address = "A1" 
        LIMIT 10
    ''')
    
    results = cursor.fetchall()
    
    print("🔍 A1 儲存格內容檢查:")
    print("=" * 60)
    
    if results:
        for i, (file_name, sheet_name, cell_address, cell_value) in enumerate(results, 1):
            print(f"{i}. 檔案: {file_name[:50]}...")
            print(f"   工作表: {sheet_name}")
            print(f"   位置: {cell_address}")
            print(f"   內容: {repr(cell_value)}")
            print(f"   內容類型: {type(cell_value)}")
            if cell_value:
                print(f"   內容長度: {len(str(cell_value))}")
            print()
    else:
        print("❌ 沒有找到 A1 儲存格的資料")
    
    # 檢查是否有其他儲存格包含 "公共工程監造報表"
    cursor.execute('''
        SELECT file_name, sheet_name, cell_address, cell_value 
        FROM complete_cell_data 
        WHERE cell_value LIKE "%公共工程監造報表%" 
        LIMIT 5
    ''')
    
    title_results = cursor.fetchall()
    
    print("\n🔍 包含 '公共工程監造報表' 的儲存格:")
    print("=" * 60)
    
    if title_results:
        for i, (file_name, sheet_name, cell_address, cell_value) in enumerate(title_results, 1):
            print(f"{i}. 檔案: {file_name[:50]}...")
            print(f"   工作表: {sheet_name}")
            print(f"   位置: {cell_address}")
            print(f"   內容: {repr(cell_value)}")
            print()
    else:
        print("❌ 沒有找到包含 '公共工程監造報表' 的儲存格")
    
    # 檢查資料庫統計
    cursor.execute('SELECT COUNT(*) FROM complete_cell_data')
    total_cells = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(DISTINCT file_name) FROM complete_cell_data')
    total_files = cursor.fetchone()[0]
    
    print(f"\n📊 資料庫統計:")
    print(f"   總儲存格數: {total_cells:,}")
    print(f"   總檔案數: {total_files}")
    
    conn.close()

if __name__ == '__main__':
    check_a1_content()