#!/usr/bin/env python3
"""
測試完整Excel解析器
驗證一百分進一百分出的資料讀取
"""

import sys
import os
sys.path.append('src')

from input_layer.enhanced_excel_parser import EnhancedExcelParser
from database.database_manager import DatabaseManager

def test_complete_excel_parsing():
    """測試完整Excel解析功能"""
    
    print("🧪 測試完整Excel解析器")
    print("=" * 60)
    
    # 初始化解析器和資料庫管理器
    parser = EnhancedExcelParser()
    db_manager = DatabaseManager("test_complete_parsing.db")
    
    # 測試檔案
    test_files = [
        "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
        "file_convert/監造日周月報表/日報表/113.02/2024-02-01~2024-02-29(s)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    ]
    
    for i, test_file in enumerate(test_files, 1):
        if not os.path.exists(test_file):
            print(f"⚠️ 測試檔案不存在: {test_file}")
            continue
        
        print(f"\n📄 [{i}] 測試檔案: {os.path.basename(test_file)}")
        print("-" * 50)
        
        # 完整解析
        result = parser.parse_excel_complete_data(test_file)
        
        if result.get('success'):
            print(f"✅ 解析成功")
            print(f"  📊 總儲存格數: {result.get('total_cells', 0):,}")
            print(f"  📋 工作表數: {len(result.get('sheets', []))}")
            print(f"  📝 報表類型: {result.get('report_type', '未知')}")
            print(f"  📅 報表日期: {result.get('report_date', '未知')}")
            
            # 顯示工作表詳情
            for sheet in result.get('sheets', []):
                sheet_name = sheet.get('sheet_name', '未知')
                cell_count = len(sheet.get('cells', []))
                print(f"    📋 {sheet_name}: {cell_count:,} 個儲存格")
            
            # 儲存到資料庫
            print("  💾 儲存到資料庫...")
            save_success = db_manager.save_complete_excel_data(test_file, result)
            
            if save_success:
                print("  ✅ 資料庫儲存成功")
                
                # 驗證讀取
                print("  🔍 驗證資料庫讀取...")
                filename = os.path.basename(test_file)
                retrieved_data = db_manager.get_complete_excel_data(filename)
                
                if retrieved_data:
                    retrieved_cells = retrieved_data.get('total_cells', 0)
                    original_cells = result.get('total_cells', 0)
                    
                    print(f"    原始儲存格數: {original_cells:,}")
                    print(f"    讀取儲存格數: {retrieved_cells:,}")
                    
                    if retrieved_cells == original_cells:
                        print("    ✅ 資料完整性驗證通過")
                    else:
                        print(f"    ❌ 資料不完整 (差異: {original_cells - retrieved_cells:,})")
                else:
                    print("    ❌ 資料庫讀取失敗")
            else:
                print("  ❌ 資料庫儲存失敗")
        else:
            print(f"❌ 解析失敗: {result.get('error', '未知錯誤')}")
    
    # 顯示資料庫統計
    print(f"\n📊 資料庫統計:")
    validation_stats = db_manager.get_validation_statistics()
    print(f"  總檔案數: {validation_stats.get('total_files', 0)}")
    print(f"  總儲存格數: {validation_stats.get('total_cells', 0):,}")
    
    print(f"\n🎉 完整Excel解析器測試完成")

def test_specific_file_detailed():
    """詳細測試特定檔案"""
    
    print("\n" + "=" * 60)
    print("🔍 詳細測試特定檔案")
    print("=" * 60)
    
    parser = EnhancedExcelParser()
    
    # 選擇一個測試檔案
    test_file = "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if not os.path.exists(test_file):
        print(f"⚠️ 測試檔案不存在: {test_file}")
        return
    
    print(f"📄 詳細分析: {os.path.basename(test_file)}")
    
    # 完整解析
    result = parser.parse_excel_complete_data(test_file)
    
    if result.get('success'):
        # 顯示檔案資訊
        file_info = result.get('file_info', {})
        print(f"\n📁 檔案資訊:")
        print(f"  檔案大小: {file_info.get('file_size', 0):,} bytes")
        print(f"  檔案類型: {file_info.get('file_type', '未知')}")
        print(f"  修改時間: {file_info.get('modified_date', '未知')}")
        
        # 顯示工作簿屬性
        wb_props = result.get('workbook_properties', {})
        print(f"\n📚 工作簿屬性:")
        print(f"  工作表數量: {wb_props.get('sheet_count', 0)}")
        print(f"  建立者: {wb_props.get('creator', '未知')}")
        print(f"  標題: {wb_props.get('title', '未知')}")
        
        # 顯示前幾個工作表的詳細資訊
        sheets = result.get('sheets', [])
        print(f"\n📋 工作表詳情 (前3個):")
        
        for i, sheet in enumerate(sheets[:3]):
            print(f"  [{i+1}] {sheet.get('sheet_name', '未知')}")
            print(f"      尺寸: {sheet.get('total_rows', 0)} x {sheet.get('total_columns', 0)}")
            print(f"      儲存格: {len(sheet.get('cells', []))} 個")
            print(f"      使用範圍: {sheet.get('used_range', '未知')}")
            
            # 顯示前幾個非空儲存格
            cells = sheet.get('cells', [])
            non_empty_cells = [cell for cell in cells if cell.get('value') is not None][:5]
            
            if non_empty_cells:
                print(f"      樣本資料:")
                for cell in non_empty_cells:
                    addr = cell.get('address', '未知')
                    value = str(cell.get('value', ''))[:30]
                    print(f"        {addr}: {value}")
    else:
        print(f"❌ 詳細分析失敗: {result.get('error', '未知錯誤')}")

if __name__ == '__main__':
    test_complete_excel_parsing()
    test_specific_file_detailed()