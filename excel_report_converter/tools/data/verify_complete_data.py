#!/usr/bin/env python3
"""
驗證完整格式資料的品質和內容
"""

import sqlite3
import json
import os

def verify_complete_data():
    """驗證完整格式資料"""
    
    print("🔍 驗證完整格式資料品質")
    print("=" * 50)
    
    db_path = "excel_reports.db"
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # 1. 檢查complete_cell_data表的資料品質
        print("📊 1. complete_cell_data 資料品質檢查")
        
        cursor.execute("SELECT COUNT(*) FROM complete_cell_data")
        total_cells = cursor.fetchone()[0]
        print(f"  總儲存格數: {total_cells}")
        
        # 檢查有值的儲存格
        cursor.execute("SELECT COUNT(*) FROM complete_cell_data WHERE cell_value IS NOT NULL")
        cells_with_value = cursor.fetchone()[0]
        print(f"  有值儲存格: {cells_with_value} ({cells_with_value/total_cells*100:.1f}%)")
        
        # 檢查合併儲存格
        cursor.execute("SELECT COUNT(*) FROM complete_cell_data WHERE is_merged = 1")
        merged_cells = cursor.fetchone()[0]
        print(f"  合併儲存格: {merged_cells} ({merged_cells/total_cells*100:.1f}%)")
        
        # 檢查有框線的儲存格
        cursor.execute("""
            SELECT COUNT(*) FROM complete_cell_data 
            WHERE border_info NOT LIKE '%"style": null%' 
            AND border_info NOT LIKE '%"error"%'
        """)
        cells_with_border = cursor.fetchone()[0]
        print(f"  有框線儲存格: {cells_with_border} ({cells_with_border/total_cells*100:.1f}%)")
        
        # 檢查字體資訊
        cursor.execute("""
            SELECT COUNT(*) FROM complete_cell_data 
            WHERE font_info NOT LIKE '%"error"%'
        """)
        cells_with_font = cursor.fetchone()[0]
        print(f"  有字體資訊: {cells_with_font} ({cells_with_font/total_cells*100:.1f}%)")
        
        print()
        
        # 2. 檢查格式資訊的詳細內容
        print("🎨 2. 格式資訊詳細分析")
        
        # 字體大小分佈
        cursor.execute("""
            SELECT font_info, COUNT(*) as count
            FROM complete_cell_data 
            WHERE font_info NOT LIKE '%"error"%'
            GROUP BY font_info
            ORDER BY count DESC
            LIMIT 5
        """)
        
        font_stats = cursor.fetchall()
        print("  字體資訊分佈 (前5種):")
        for font_info, count in font_stats:
            try:
                font_data = json.loads(font_info)
                font_name = font_data.get('name', 'N/A')
                font_size = font_data.get('size', 'N/A')
                is_bold = font_data.get('bold', False)
                print(f"    {font_name} {font_size}pt {'粗體' if is_bold else '一般'}: {count} 個")
            except:
                print(f"    解析錯誤: {count} 個")
        
        print()
        
        # 3. 檢查合併儲存格的詳細資訊
        print("🔗 3. 合併儲存格分析")
        
        cursor.execute("""
            SELECT merge_range, COUNT(*) as count
            FROM complete_cell_data 
            WHERE is_merged = 1 AND merge_range IS NOT NULL
            GROUP BY merge_range
            ORDER BY count DESC
            LIMIT 10
        """)
        
        merge_stats = cursor.fetchall()
        print("  合併範圍分佈 (前10種):")
        for merge_range, count in merge_stats:
            print(f"    {merge_range}: {count} 個儲存格")
        
        print()
        
        # 4. 檢查工作表結構
        print("📄 4. 工作表結構分析")
        
        cursor.execute("""
            SELECT sheet_name, total_rows, total_columns, sheet_properties
            FROM sheet_structure
            ORDER BY sheet_index
            LIMIT 5
        """)
        
        sheet_stats = cursor.fetchall()
        print("  工作表結構 (前5個):")
        for sheet_name, rows, cols, properties in sheet_stats:
            try:
                props = json.loads(properties)
                merged_count = len(props.get('merged_ranges', []))
                cell_count = props.get('cell_count', 0)
                print(f"    {sheet_name}: {rows}x{cols}, {cell_count} 儲存格, {merged_count} 合併範圍")
            except:
                print(f"    {sheet_name}: {rows}x{cols}")
        
        print()
        
        # 5. 與舊資料比較
        print("🔄 5. 與舊資料比較")
        
        # 檢查report_data表的資料
        cursor.execute("SELECT COUNT(*) FROM report_data")
        old_data_count = cursor.fetchone()[0]
        print(f"  舊資料 (report_data): {old_data_count} 筆記錄")
        
        # 檢查舊資料的cell_data欄位
        cursor.execute("""
            SELECT source_file_name, LENGTH(cell_data) as data_size
            FROM report_data 
            WHERE cell_data IS NOT NULL
            ORDER BY data_size DESC
            LIMIT 3
        """)
        
        old_cell_data = cursor.fetchall()
        print("  舊資料大小分析:")
        for filename, size in old_cell_data:
            print(f"    {os.path.basename(filename)}: {size} bytes")
        
        # 比較新舊資料的豐富度
        cursor.execute("""
            SELECT COUNT(*) FROM complete_cell_data 
            WHERE file_name = '2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx'
        """)
        new_data_cells = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) FROM report_data 
            WHERE source_file_name = '2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx'
        """)
        old_data_records = cursor.fetchone()[0]
        
        print(f"\n📈 資料豐富度比較 (同一檔案):")
        print(f"  新格式資料: {new_data_cells} 個儲存格 (包含完整格式)")
        print(f"  舊格式資料: {old_data_records} 筆記錄 (僅基本資料)")
        print(f"  資料豐富度提升: {new_data_cells/old_data_records:.1f}x")

def check_specific_format_examples():
    """檢查具體的格式範例"""
    
    print("\n" + "=" * 50)
    print("🎯 具體格式範例檢查")
    
    with sqlite3.connect("excel_reports.db") as conn:
        cursor = conn.cursor()
        
        # 找一些有趣的格式範例
        cursor.execute("""
            SELECT cell_address, cell_value, font_info, border_info, is_merged, merge_range
            FROM complete_cell_data 
            WHERE file_name = '2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx'
            AND (
                is_merged = 1 
                OR font_info LIKE '%"bold": true%'
                OR border_info NOT LIKE '%"style": null%'
            )
            LIMIT 10
        """)
        
        examples = cursor.fetchall()
        print("📋 格式範例:")
        
        for addr, value, font, border, merged, merge_range in examples:
            print(f"\n  📍 {addr}: {value}")
            
            # 解析字體資訊
            try:
                font_data = json.loads(font)
                font_name = font_data.get('name', 'N/A')
                font_size = font_data.get('size', 'N/A')
                is_bold = font_data.get('bold', False)
                print(f"    字體: {font_name} {font_size}pt {'(粗體)' if is_bold else ''}")
            except:
                print(f"    字體: 解析失敗")
            
            # 合併資訊
            if merged:
                print(f"    合併: 是 ({merge_range})")
            
            # 框線資訊
            try:
                border_data = json.loads(border)
                has_border = any(
                    border_data.get(side, {}).get('style') 
                    for side in ['left', 'right', 'top', 'bottom']
                )
                if has_border:
                    print(f"    框線: 有")
            except:
                pass

if __name__ == '__main__':
    verify_complete_data()
    check_specific_format_examples()