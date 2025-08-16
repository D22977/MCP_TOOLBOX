#!/usr/bin/env python3
"""
檢查範本結構 - 分析A10~J10區域的合併儲存格情況
"""

import sys
import os
sys.path.append('src/intelligent_converter')

from mcp_wrapper import working_excel_mcp

def check_template_structure():
    """檢查範本結構"""
    print("🔍 檢查範本結構")
    print("=" * 50)
    
    templates = [
        "output/generated/監造最佳單一範本.xlsx",
        "output/generated/監造快照單一範本.xlsx"
    ]
    
    for template_path in templates:
        print(f"\n📋 檢查範本: {template_path}")
        print("-" * 30)
        
        if not os.path.exists(template_path):
            print(f"❌ 範本不存在")
            continue
        
        # 載入範本
        workbook_data = working_excel_mcp.load_workbook(template_path)
        if not workbook_data['loaded']:
            print(f"❌ 範本載入失敗")
            continue
        
        workbook = workbook_data['workbook']
        worksheet = workbook.active
        
        print(f"✅ 範本載入成功")
        print(f"工作表名稱: {worksheet.title}")
        
        # 檢查A10~J10區域
        print(f"\n🔍 檢查A10~J10區域:")
        for row in range(10, 21):  # A10~A20
            for col in ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']:
                cell_addr = f"{col}{row}"
                cell = worksheet[cell_addr]
                
                # 檢查是否為合併儲存格
                is_merged = isinstance(cell, type(worksheet.merged_cells)) or hasattr(cell, '_value') and cell._value is None
                
                # 更準確的合併儲存格檢查
                is_merged_cell = False
                for merged_range in worksheet.merged_cells.ranges:
                    if cell.coordinate in merged_range:
                        is_merged_cell = True
                        break
                
                # 檢查儲存格值
                try:
                    cell_value = cell.value
                    if cell_value:
                        cell_value_str = str(cell_value)[:20]
                    else:
                        cell_value_str = "空白"
                except:
                    cell_value_str = "無法讀取"
                
                # 只顯示有內容或合併的儲存格
                if cell_value or is_merged_cell:
                    merge_status = "🔗合併" if is_merged_cell else "📝獨立"
                    print(f"  {cell_addr}: {merge_status} - {cell_value_str}")
        
        # 檢查合併儲存格範圍
        print(f"\n🔗 合併儲存格範圍:")
        for merged_range in worksheet.merged_cells.ranges:
            print(f"  {merged_range}")

def main():
    check_template_structure()

if __name__ == "__main__":
    main()