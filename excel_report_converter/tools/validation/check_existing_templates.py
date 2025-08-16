#!/usr/bin/env python3
"""
檢查現有範本檔案
"""

import openpyxl
from pathlib import Path

def check_templates():
    """檢查現有範本檔案"""
    
    print("🔍 檢查現有範本檔案")
    print("=" * 50)
    
    template_files = [
        "excel_report_converter/output/analyzed_supervision_template.xlsx",
        "excel_report_converter/output/fixed_supervision_template.xlsx", 
        "excel_report_converter/output/cleared_variable_template.xlsx"
    ]
    
    for template_file in template_files:
        if Path(template_file).exists():
            print(f"\n📋 檢查範本: {Path(template_file).name}")
            
            try:
                wb = openpyxl.load_workbook(template_file)
                ws = wb.active
                
                print(f"  工作表名稱: {ws.title}")
                
                # 檢查重要儲存格
                important_cells = ['A1', 'A2', 'A3', 'A4', 'B3', 'B4', 'G3', 'H5']
                print(f"  重要儲存格內容:")
                
                for cell in important_cells:
                    value = ws[cell].value
                    print(f"    {cell}: {value}")
                
                wb.close()
                
            except Exception as e:
                print(f"  ❌ 讀取失敗: {e}")
        else:
            print(f"\n❌ 範本不存在: {Path(template_file).name}")

if __name__ == '__main__':
    check_templates()