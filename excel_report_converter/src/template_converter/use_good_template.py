#!/usr/bin/env python3
"""
直接使用昨天的好範本 filled_supervision_report_20240204
"""

import openpyxl
import shutil
from pathlib import Path

def use_good_template():
    """直接使用昨天的好範本"""
    
    print("🔧 使用昨天的好範本")
    print("=" * 50)
    
    # 昨天的好範本
    source_file = "excel_report_converter/output/filled_supervision_report_20240204.xlsx"
    
    # 新的範本名稱
    template_file = "excel_report_converter/output/最佳單一範本.xlsx"
    
    if not Path(source_file).exists():
        print(f"❌ 找不到昨天的範本: {source_file}")
        return False
    
    try:
        # 直接複製檔案
        shutil.copy2(source_file, template_file)
        
        print(f"✅ 已複製昨天的好範本")
        print(f"📄 來源: {Path(source_file).name}")
        print(f"📋 範本: {Path(template_file).name}")
        
        # 檢查範本內容
        check_template_content(template_file)
        
        return True
        
    except Exception as e:
        print(f"❌ 複製失敗: {e}")
        return False

def check_template_content(template_file):
    """檢查範本內容"""
    
    print(f"\\n🔍 檢查範本內容")
    
    wb = openpyxl.load_workbook(template_file)
    ws = wb.active
    
    print(f"  工作表名稱: {ws.title}")
    
    # 檢查重要儲存格（包含之前缺失的）
    important_cells = ['A1', 'A2', 'A3', 'A4', 'A13', 'A17', 'A25', 'B3', 'B4', 'B5', 'B6', 'D6', 'G3', 'H5']
    print(f"  重要儲存格內容:")
    
    for cell in important_cells:
        try:
            value = ws[cell].value
            display_value = str(value)[:50] + "..." if value and len(str(value)) > 50 else value
            print(f"    {cell}: {display_value}")
        except:
            print(f"    {cell}: (無法讀取)")
    
    wb.close()

def clear_variables_for_template(template_file):
    """清空變數儲存格，保留固定內容"""
    
    print(f"\\n🧹 清空變數儲存格")
    
    wb = openpyxl.load_workbook(template_file)
    ws = wb.active
    
    # 需要清空的變數儲存格
    variable_cells = ['B3', 'B5', 'B6', 'D6', 'G3', 'H5']
    
    print(f"  清空變數儲存格:")
    for cell in variable_cells:
        old_value = ws[cell].value
        ws[cell].value = None  # 清空值，保留格式
        print(f"    {cell}: '{old_value}' → None")
    
    # 儲存清理後的範本
    wb.save(template_file)
    wb.close()
    
    print(f"  ✅ 變數已清空，範本準備就緒")

if __name__ == '__main__':
    if use_good_template():
        # 清空變數，準備填入
        clear_variables_for_template("excel_report_converter/output/最佳單一範本.xlsx")
        print(f"\\n🎯 範本準備完成，可以開始填入變數！")