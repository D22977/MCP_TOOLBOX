#!/usr/bin/env python3
"""
製作單一工作表的日報表範本
"""

import openpyxl
from pathlib import Path

def make_single_template():
    """製作單一工作表範本"""
    
    print("🔧 製作單一工作表日報表範本")
    print("=" * 50)
    
    # 從現有的29工作表範本中提取第一個工作表
    source_file = "excel_report_converter/output/監造日報表_範本.xlsx"
    output_file = "excel_report_converter/output/單一日報表範本.xlsx"
    
    if not Path(source_file).exists():
        print(f"❌ 來源範本不存在: {source_file}")
        return False
    
    try:
        # 載入來源範本
        wb_source = openpyxl.load_workbook(source_file)
        first_sheet = wb_source.worksheets[0]  # 取第一個工作表
        
        print(f"📋 來源工作表: {first_sheet.title}")
        
        # 創建新的工作簿，只包含一個工作表
        wb_new = openpyxl.Workbook()
        ws_new = wb_new.active
        ws_new.title = "日報表範本"
        
        # 複製所有儲存格內容和格式
        for row in first_sheet.iter_rows():
            for cell in row:
                new_cell = ws_new[cell.coordinate]
                
                # 複製值
                new_cell.value = cell.value
                
                # 複製格式
                if cell.font:
                    new_cell.font = openpyxl.styles.Font(
                        name=cell.font.name,
                        size=cell.font.size,
                        bold=cell.font.bold,
                        italic=cell.font.italic,
                        color=cell.font.color
                    )
                
                if cell.fill:
                    new_cell.fill = cell.fill
                
                if cell.border:
                    new_cell.border = cell.border
                
                if cell.alignment:
                    new_cell.alignment = cell.alignment
        
        # 複製合併儲存格
        for merged_range in first_sheet.merged_cells.ranges:
            ws_new.merge_cells(str(merged_range))
        
        # 複製行高和列寬
        for row_num in range(1, first_sheet.max_row + 1):
            if first_sheet.row_dimensions[row_num].height:
                ws_new.row_dimensions[row_num].height = first_sheet.row_dimensions[row_num].height
        
        for col_num in range(1, first_sheet.max_column + 1):
            col_letter = openpyxl.utils.get_column_letter(col_num)
            if first_sheet.column_dimensions[col_letter].width:
                ws_new.column_dimensions[col_letter].width = first_sheet.column_dimensions[col_letter].width
        
        # 儲存單一範本
        wb_new.save(output_file)
        wb_source.close()
        wb_new.close()
        
        print(f"✅ 單一範本製作成功: {Path(output_file).name}")
        
        # 檢查範本內容
        check_single_template(output_file)
        
        return True
        
    except Exception as e:
        print(f"❌ 製作失敗: {e}")
        return False

def check_single_template(template_file):
    """檢查單一範本內容"""
    
    print(f"\\n🔍 檢查單一範本內容")
    
    wb = openpyxl.load_workbook(template_file)
    ws = wb.active
    
    print(f"  工作表名稱: {ws.title}")
    
    # 檢查重要儲存格（包含新的變數儲存格）
    important_cells = ['A1', 'A2', 'A3', 'A4', 'B3', 'B4', 'B5', 'B6', 'D6', 'G3', 'H5']
    print(f"  重要儲存格內容:")
    
    for cell in important_cells:
        try:
            value = ws[cell].value
            print(f"    {cell}: {value}")
        except:
            print(f"    {cell}: (無法讀取)")
    
    wb.close()

if __name__ == '__main__':
    make_single_template()