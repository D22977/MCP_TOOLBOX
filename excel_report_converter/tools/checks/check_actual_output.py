#!/usr/bin/env python3
"""
檢查實際輸出檔案的問題
"""

import openpyxl
from pathlib import Path

def check_output_file():
    """檢查實際輸出檔案"""
    
    print("🔍 檢查實際輸出檔案")
    print("=" * 50)
    
    output_file = "output/complete_filled_template.xlsx"
    
    if not Path(output_file).exists():
        print(f"❌ 輸出檔案不存在: {output_file}")
        return
    
    wb = openpyxl.load_workbook(output_file)
    sheet = wb.worksheets[0]
    
    print(f"📄 檢查工作表: {sheet.title}")
    
    # 檢查關鍵位置
    key_positions = ['A1', 'A2', 'A3', 'A4', 'G3', 'B4', 'B3', 'B7']
    
    print("📋 關鍵位置檢查:")
    for pos in key_positions:
        value = sheet[pos].value
        print(f"  {pos}: '{value}'")
    
    # 特別檢查A1
    a1_value = sheet['A1'].value
    print(f"\n🎯 A1標題檢查:")
    print(f"  A1內容: '{a1_value}'")
    
    if not a1_value or str(a1_value).strip() == '' or str(a1_value) == 'None':
        print("  ❌ A1標題確實為空！")
        return False
    else:
        print(f"  ✅ A1有內容: {a1_value}")
        return True

if __name__ == '__main__':
    check_output_file()