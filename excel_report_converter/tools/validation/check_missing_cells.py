#!/usr/bin/env python3
"""
檢查缺失的儲存格資料
"""

import sqlite3
import openpyxl

def check_missing_cells():
    """檢查A13, A17, A25等儲存格的資料"""
    
    print("🔍 檢查缺失的儲存格資料")
    print("=" * 50)
    
    conn = sqlite3.connect("excel_report_converter/excel_reports.db")
    cursor = conn.cursor()
    
    # 檢查2024-02-20的A13, A17, A25
    cells_to_check = ['A13', 'A17', 'A25']
    sheet_name = '2024-02-20(星期二)'
    
    print(f"📋 檢查 {sheet_name} 的重要儲存格:")
    
    for cell in cells_to_check:
        cursor.execute("""
            SELECT cell_value
            FROM complete_cell_data 
            WHERE file_name LIKE '%(i)%' 
            AND sheet_name = ?
            AND cell_address = ?
        """, (sheet_name, cell))
        
        result = cursor.fetchone()
        value = result[0] if result else 'None'
        print(f"  {cell}: {value}")
    
    # 比較昨天的filled_supervision_report_20240204
    print(f"\\n📋 比較昨天的 filled_supervision_report_20240204:")
    
    try:
        wb = openpyxl.load_workbook("excel_report_converter/output/filled_supervision_report_20240204.xlsx")
        ws = wb.active
        
        for cell in cells_to_check:
            value = ws[cell].value
            print(f"  {cell}: {value}")
        
        wb.close()
        
    except Exception as e:
        print(f"  ❌ 無法讀取昨天的檔案: {e}")
    
    # 檢查我剛做的監造日報表_範本
    print(f"\\n📋 檢查我剛做的 監造日報表_範本:")
    
    try:
        wb = openpyxl.load_workbook("excel_report_converter/output/監造日報表_範本.xlsx")
        ws = wb.worksheets[0]  # 第一個工作表
        
        for cell in cells_to_check:
            value = ws[cell].value
            print(f"  {cell}: {value}")
        
        wb.close()
        
    except Exception as e:
        print(f"  ❌ 無法讀取我做的範本: {e}")
    
    conn.close()

def check_excel_template_cleaner_logic():
    """檢查excel_template_cleaner的清理邏輯"""
    
    print(f"\\n🔍 檢查 excel_template_cleaner 的清理邏輯")
    print("=" * 50)
    
    # 檢查固定內容關鍵字
    from src.template_converter.excel_template_cleaner import ExcelTemplateCleaner
    
    cleaner = ExcelTemplateCleaner()
    keywords = cleaner.fixed_content_keywords
    
    print("📋 固定內容關鍵字:")
    for keyword in keywords:
        print(f"  - {keyword}")
    
    # 檢查A13, A17, A25的內容是否包含這些關鍵字
    test_contents = [
        "二、監督依照設計圖說及核定施工圖說施工（含約定之檢驗停留點及施工抽查等情形）：",
        "三、查核材料規格及品質(含約定之檢驗停留點、材料設備管制及檢（試）驗等抽驗情形)：",
        "五、其他："
    ]
    
    print(f"\\n📋 測試內容是否會被保留:")
    for i, content in enumerate(test_contents):
        should_keep = any(keyword in content for keyword in keywords)
        cell_name = ['A13', 'A17', 'A25'][i]
        status = "✅ 應該保留" if should_keep else "❌ 會被清空"
        print(f"  {cell_name}: {status}")
        print(f"    內容: {content[:50]}...")

if __name__ == '__main__':
    check_missing_cells()
    check_excel_template_cleaner_logic()