#!/usr/bin/env python3
"""
尋找正確的儲存格位置
找出"預定完工日期"等關鍵內容的實際位置
"""

import openpyxl
import os

class FindCorrectCells:
    """尋找正確儲存格位置"""
    
    def find_key_content(self, excel_file: str):
        """尋找關鍵內容的實際位置"""
        
        print(f"🔍 尋找關鍵內容位置: {excel_file}")
        print("=" * 50)
        
        if not os.path.exists(excel_file):
            print(f"❌ 檔案不存在: {excel_file}")
            return
        
        try:
            workbook = openpyxl.load_workbook(excel_file, data_only=False)
            
            # 要尋找的關鍵字
            keywords = [
                "公共工程監造報表",
                "預定完工日期", 
                "完工日期",
                "變更",
                "契約",
                "工程監造",
                "填表日期"
            ]
            
            for sheet_index, sheet in enumerate(workbook.worksheets):
                print(f"\n📋 工作表: {sheet.title}")
                print("-" * 30)
                
                found_cells = []
                
                # 搜尋所有儲存格
                for row in sheet.iter_rows():
                    for cell in row:
                        if cell.value and isinstance(cell.value, str):
                            cell_text = str(cell.value).strip()
                            
                            # 檢查是否包含關鍵字
                            for keyword in keywords:
                                if keyword in cell_text:
                                    found_cells.append({
                                        'address': cell.coordinate,
                                        'content': cell_text,
                                        'keyword': keyword
                                    })
                
                if found_cells:
                    print("找到的關鍵內容:")
                    for item in found_cells:
                        print(f"  {item['address']}: '{item['content']}' (關鍵字: {item['keyword']})")
                else:
                    print("未找到關鍵內容")
                
                # 特別檢查第8行（完工日期可能在這裡）
                print(f"\n第8行詳細內容:")
                for col in range(1, 15):
                    cell = sheet.cell(row=8, column=col)
                    if cell.value:
                        col_letter = openpyxl.utils.get_column_letter(col)
                        print(f"  {col_letter}8: '{cell.value}'")
        
        except Exception as e:
            print(f"❌ 分析失敗: {e}")

def main():
    """主程式"""
    
    finder = FindCorrectCells()
    
    # 分析監造月報表
    monthly_file = "excel_report_converter/file_convert/監造報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_月報表.xlsx"
    finder.find_key_content(monthly_file)

if __name__ == '__main__':
    main()