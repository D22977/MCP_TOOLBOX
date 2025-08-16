#!/usr/bin/env python3
"""
檢查資料庫中的詳細格式資訊
"""

import sqlite3
import json

def check_format_details():
    """檢查資料庫中的格式詳細資訊"""
    
    conn = sqlite3.connect('excel_reports.db')
    cursor = conn.cursor()
    
    # 檢查監造日報的格式資訊
    cursor.execute('''
        SELECT file_name, sheet_name, cell_address, cell_value, 
               font_info, fill_info, border_info, alignment_info, is_merged
        FROM complete_cell_data 
        WHERE file_name LIKE '%監造%' 
        AND sheet_name LIKE '%2023-10-01%'
        AND cell_address IN ('A1', 'A2', 'A3', 'B1', 'B2', 'B3')
        ORDER BY cell_address
        LIMIT 10
    ''')
    
    results = cursor.fetchall()
    
    print("🎨 監造日報格式詳細檢查:")
    print("=" * 80)
    
    for i, row in enumerate(results, 1):
        file_name, sheet_name, cell_address, cell_value, font_info, fill_info, border_info, alignment_info, is_merged = row
        
        print(f"\n{i}. 儲存格 {cell_address}")
        print(f"   檔案: {file_name[:60]}...")
        print(f"   工作表: {sheet_name}")
        print(f"   內容: {repr(cell_value)}")
        print(f"   合併儲存格: {is_merged}")
        
        # 解析字體資訊
        if font_info:
            try:
                font_data = json.loads(font_info)
                print(f"   🔤 字體: {font_data.get('name', 'N/A')}")
                print(f"   📏 大小: {font_data.get('size', 'N/A')}")
                print(f"   🔥 粗體: {font_data.get('bold', 'N/A')}")
                print(f"   🎨 顏色: {font_data.get('color', 'N/A')}")
            except:
                print(f"   字體資訊解析失敗: {font_info[:50]}...")
        
        # 解析填充資訊
        if fill_info:
            try:
                fill_data = json.loads(fill_info)
                print(f"   🎨 填充模式: {fill_data.get('pattern', 'N/A')}")
                print(f"   🌈 前景色: {fill_data.get('fg_color', 'N/A')}")
            except:
                print(f"   填充資訊解析失敗: {fill_info[:50]}...")
        
        # 解析邊框資訊
        if border_info:
            try:
                border_data = json.loads(border_info)
                print(f"   📦 邊框: 左{border_data.get('left', 'N/A')} 右{border_data.get('right', 'N/A')} 上{border_data.get('top', 'N/A')} 下{border_data.get('bottom', 'N/A')}")
            except:
                print(f"   邊框資訊解析失敗: {border_info[:50]}...")
        
        # 解析對齊資訊
        if alignment_info:
            try:
                align_data = json.loads(alignment_info)
                print(f"   📐 對齊: 水平{align_data.get('horizontal', 'N/A')} 垂直{align_data.get('vertical', 'N/A')}")
                print(f"   📝 自動換行: {align_data.get('wrap_text', 'N/A')}")
            except:
                print(f"   對齊資訊解析失敗: {alignment_info[:50]}...")
    
    # 統計格式資訊完整性
    cursor.execute('''
        SELECT 
            COUNT(*) as total_cells,
            COUNT(CASE WHEN font_info IS NOT NULL AND font_info != '{}' THEN 1 END) as has_font,
            COUNT(CASE WHEN fill_info IS NOT NULL AND fill_info != '{}' THEN 1 END) as has_fill,
            COUNT(CASE WHEN border_info IS NOT NULL AND border_info != '{}' THEN 1 END) as has_border,
            COUNT(CASE WHEN alignment_info IS NOT NULL AND alignment_info != '{}' THEN 1 END) as has_alignment,
            COUNT(CASE WHEN is_merged = 1 THEN 1 END) as merged_cells
        FROM complete_cell_data 
        WHERE file_name LIKE '%監造%'
    ''')
    
    stats = cursor.fetchone()
    total, has_font, has_fill, has_border, has_alignment, merged = stats
    
    print(f"\n📊 監造報表格式統計:")
    print(f"   總儲存格數: {total:,}")
    print(f"   有字體資訊: {has_font:,} ({has_font/total*100:.1f}%)")
    print(f"   有填充資訊: {has_fill:,} ({has_fill/total*100:.1f}%)")
    print(f"   有邊框資訊: {has_border:,} ({has_border/total*100:.1f}%)")
    print(f"   有對齊資訊: {has_alignment:,} ({has_alignment/total*100:.1f}%)")
    print(f"   合併儲存格: {merged:,} ({merged/total*100:.1f}%)")
    
    conn.close()

if __name__ == '__main__':
    check_format_details()