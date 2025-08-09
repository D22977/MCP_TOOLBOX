#!/usr/bin/env python3
"""
正確的Excel分析工具
重新分析原始Excel檔案，找出正確的資料結構
"""

import openpyxl
import os
from pathlib import Path

class CorrectExcelAnalysis:
    """正確的Excel分析器"""
    
    def analyze_original_excel(self, excel_file: str):
        """分析原始Excel檔案的正確結構"""
        
        print(f"🔍 分析原始Excel檔案: {excel_file}")
        print("=" * 50)
        
        if not os.path.exists(excel_file):
            print(f"❌ 檔案不存在: {excel_file}")
            return
        
        try:
            workbook = openpyxl.load_workbook(excel_file, data_only=False)
            
            for sheet_index, sheet in enumerate(workbook.worksheets):
                print(f"\n📋 工作表 {sheet_index + 1}: {sheet.title}")
                print("-" * 30)
                
                # 分析前10行前10列的內容
                print("前10行前10列的內容:")
                for row in range(1, 11):
                    row_data = []
                    for col in range(1, 11):
                        cell = sheet.cell(row=row, column=col)
                        value = str(cell.value) if cell.value is not None else ""
                        if len(value) > 15:
                            value = value[:15] + "..."
                        row_data.append(f"{value:>15}")
                    
                    print(f"第{row:2d}行: {' '.join(row_data)}")
                
                # 特別檢查關鍵儲存格
                key_cells = ['A1', 'H5', 'B5', 'B6', 'D6', 'I6']
                print(f"\n關鍵儲存格內容:")
                for cell_addr in key_cells:
                    cell = sheet[cell_addr]
                    print(f"  {cell_addr}: '{cell.value}'")
        
        except Exception as e:
            print(f"❌ 分析失敗: {e}")

def main():
    """主程式"""
    
    analyzer = CorrectExcelAnalysis()
    
    # 分析監造月報表
    monthly_file = "excel_report_converter/file_convert/監造報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_月報表.xlsx"
    analyzer.analyze_original_excel(monthly_file)
    
    # 分析監造週報表
    weekly_file = "excel_report_converter/file_convert/監造報表/2023-11-06~2023-11-12(i)_海軍馬祖基地指揮部住辦大樓新建工程_週報表.xlsx"
    analyzer.analyze_original_excel(weekly_file)

if __name__ == '__main__':
    main()