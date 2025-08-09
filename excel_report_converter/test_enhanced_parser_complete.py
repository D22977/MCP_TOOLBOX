#!/usr/bin/env python3
"""
測試增強版Excel解析器的完整格式儲存功能
"""

import sys
import os
sys.path.append('.')

def test_enhanced_parser_complete():
    """測試完整格式儲存功能"""
    
    print("🧪 測試增強版Excel解析器 - 完整格式儲存")
    
    from src.database.database_manager import DatabaseManager
    from src.input_layer.enhanced_excel_parser import EnhancedExcelParser
    
    # 初始化
    db_manager = DatabaseManager("excel_reports.db")
    parser = EnhancedExcelParser(db_manager)
    
    # 測試檔案
    test_file = "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if os.path.exists(test_file):
        # 儲存完整格式資訊
        result = parser.save_complete_format_data(test_file)
        
        if 'error' not in result:
            print(f"\n📊 儲存結果:")
            print(f"  檔案: {result['filename']}")
            print(f"  工作表數: {result['total_sheets']}")
            print(f"  儲存儲存格數: {result['total_cells_saved']}")
            
            # 驗證資料庫內容
            import sqlite3
            with sqlite3.connect(db_manager.db_path) as conn:
                cursor = conn.cursor()
                
                # 檢查complete_cell_data表
                cursor.execute('SELECT COUNT(*) FROM complete_cell_data WHERE file_name = ?', (result['filename'],))
                cell_count = cursor.fetchone()[0]
                print(f"  資料庫儲存格數: {cell_count}")
                
                # 檢查合併儲存格
                cursor.execute('SELECT COUNT(*) FROM complete_cell_data WHERE file_name = ? AND is_merged = 1', (result['filename'],))
                merged_count = cursor.fetchone()[0]
                print(f"  合併儲存格數: {merged_count}")
                
                # 檢查有框線的儲存格
                cursor.execute('''
                    SELECT COUNT(*) FROM complete_cell_data 
                    WHERE file_name = ? AND border_info NOT LIKE '%"style": null%'
                ''', (result['filename'],))
                border_count = cursor.fetchone()[0]
                print(f"  有框線儲存格數: {border_count}")
                
                # 顯示樣本資料
                cursor.execute('''
                    SELECT cell_address, cell_value, font_info, is_merged, merge_range
                    FROM complete_cell_data 
                    WHERE file_name = ? AND cell_value IS NOT NULL 
                    LIMIT 5
                ''', (result['filename'],))
                
                samples = cursor.fetchall()
                print(f"\n📋 樣本資料:")
                for addr, value, font, merged, merge_range in samples:
                    print(f"  {addr}: {value}")
                    print(f"    合併: {merged} {f'({merge_range})' if merge_range else ''}")
                    
                    # 解析字體資訊
                    try:
                        import json
                        font_data = json.loads(font)
                        print(f"    字體: {font_data.get('name', 'N/A')} {font_data.get('size', 'N/A')}pt")
                        if font_data.get('bold'):
                            print(f"    粗體: 是")
                    except:
                        pass
                    print()
        else:
            print(f"❌ 儲存失敗: {result['error']}")
    else:
        print(f"⚠️ 測試檔案不存在: {test_file}")

if __name__ == '__main__':
    test_enhanced_parser_complete()