#!/usr/bin/env python3
"""
快照動態插入邏輯 - 簡化版本
按照你的建議：計算A10~Ax，往下位移，填入資料
"""

import sys
import os
sys.path.append('src/intelligent_converter')

from mcp_wrapper import working_excel_mcp

def snapshot_dynamic_insertion(worksheet, a10_plus_data: dict) -> int:
    """
    快照動態插入邏輯
    1. 計算A10~Ax有多少行
    2. 往下位移x行
    3. 填入所有A10~Ax資料
    """
    print(f"📸 快照動態插入開始...")
    
    if not a10_plus_data:
        print(f"  沒有A10+資料需要處理")
        return 0
    
    # 步驟1: 計算A10~Ax的範圍
    a10_rows = []
    for cell_addr in a10_plus_data.keys():
        if cell_addr.startswith('A') and cell_addr[1:].isdigit():
            row_num = int(cell_addr[1:])
            if row_num >= 10:
                a10_rows.append(row_num)
    
    if not a10_rows:
        print(f"  沒有A10+行資料")
        return 0
    
    min_row = min(a10_rows)  # 應該是10
    max_row = max(a10_rows)  # 例如56
    total_rows = max_row - min_row + 1  # 例如56-10+1=47行
    
    print(f"  A10~A{max_row}: 共{total_rows}行資料")
    
    # 步驟2: 計算需要往下位移多少
    # 原本A11:J13在第11-13行
    # 現在需要移到第(max_row+1)行開始
    shift_rows = max_row - 10  # 例如56-10=46行位移
    new_a11_row = 11 + shift_rows  # 例如11+46=57
    new_a13_row = 13 + shift_rows  # 例如13+46=59
    
    print(f"  需要位移: {shift_rows}行")
    print(f"  A11:J13 → A{new_a11_row}:J{new_a13_row}")
    
    # 步驟3: 調整合併儲存格範圍
    try:
        # 移除原有的A11:J13合併
        worksheet.unmerge_cells('A11:J13')
        print(f"  ✅ 移除原A11:J13合併")
        
        # 在新位置創建合併儲存格
        new_merge_range = f"A{new_a11_row}:J{new_a13_row}"
        worksheet.merge_cells(new_merge_range)
        print(f"  ✅ 創建新合併: {new_merge_range}")
        
    except Exception as e:
        print(f"  ⚠️ 合併儲存格調整失敗: {e}")
    
    # 步驟4: 先移除所有可能衝突的合併儲存格，再填入資料
    print(f"  移除可能衝突的合併儲存格...")
    try:
        # 移除所有A10~Ax範圍內的合併儲存格
        ranges_to_unmerge = []
        for merged_range in worksheet.merged_cells.ranges:
            range_str = str(merged_range)
            # 檢查是否與A10~Ax範圍重疊
            if 'A1' in range_str and any(f'A{i}' in range_str for i in range(10, max_row+1)):
                ranges_to_unmerge.append(range_str)
        
        for range_str in ranges_to_unmerge:
            worksheet.unmerge_cells(range_str)
            print(f"    移除合併: {range_str}")
            
    except Exception as e:
        print(f"    ⚠️ 移除合併儲存格失敗: {e}")
    
    # 步驟5: 填入所有A10~Ax資料
    filled_count = 0
    for cell_addr, content in sorted(a10_plus_data.items()):
        if cell_addr.startswith('A') and cell_addr[1:].isdigit():
            row_num = int(cell_addr[1:])
            if row_num >= 10:
                try:
                    worksheet[cell_addr] = content
                    filled_count += 1
                except Exception as e:
                    print(f"    ⚠️ {cell_addr} 填入失敗: {e}")
    
    print(f"  ✅ 填入A10~A{max_row}資料: {filled_count}個儲存格")
    
    # 步驟6: 調整A14固定標題列位置
    try:
        new_a14_row = max_row + 1
        # 如果原本A14有內容，移動到新位置
        if worksheet['A14'].value:
            worksheet[f'A{new_a14_row}'] = worksheet['A14'].value
            worksheet['A14'] = None  # 清空原位置
            print(f"  ✅ A14標題列移動到A{new_a14_row}")
    except Exception as e:
        print(f"  ⚠️ A14調整失敗: {e}")
    
    print(f"📸 快照動態插入完成: {filled_count}個項目")
    return filled_count

def test_snapshot_insertion():
    """測試快照插入邏輯"""
    print("🧪 測試快照插入邏輯")
    
    # 模擬A10~A56的資料
    test_data = {}
    for i in range(10, 57):  # A10到A56
        test_data[f'A{i}'] = f'測試內容{i}'
    
    print(f"測試資料: A10~A56 共{len(test_data)}項")
    
    # 載入快照範本
    template_path = "output/generated/監造快照單一範本.xlsx"
    workbook_data = working_excel_mcp.load_workbook(template_path)
    
    if workbook_data['loaded']:
        worksheet = workbook_data['workbook'].active
        
        # 執行快照插入
        result = snapshot_dynamic_insertion(worksheet, test_data)
        
        # 儲存測試結果
        output_path = "output/generated/快照插入測試結果.xlsx"
        success = working_excel_mcp.save_workbook(workbook_data, output_path)
        
        if success:
            print(f"✅ 測試完成，結果儲存到: {output_path}")
        else:
            print(f"❌ 測試結果儲存失敗")
    else:
        print(f"❌ 範本載入失敗")

if __name__ == "__main__":
    test_snapshot_insertion()