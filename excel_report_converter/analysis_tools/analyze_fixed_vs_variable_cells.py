#!/usr/bin/env python3
"""
按照用戶建議：
1. 從資料庫複製一份監造報表
2. 清除要填變數的儲存格
3. 不斷比對不變的儲存格是哪些，偶爾變動的是哪些
"""

import sqlite3
import openpyxl
from collections import defaultdict
import os
from pathlib import Path

def analyze_supervision_cell_patterns():
    """分析監造報表中固定vs變動的儲存格模式"""
    
    print("🔍 分析監造報表的固定vs變動儲存格模式")
    print("=" * 60)
    
    # 連接資料庫
    conn = sqlite3.connect('excel_report_converter/excel_reports.db')
    cursor = conn.cursor()
    
    # 獲取所有監造報表的儲存格資料
    cursor.execute('''
        SELECT sheet_name, cell_address, cell_value, file_name
        FROM complete_cell_data 
        WHERE file_name LIKE '%(i)%' 
        AND cell_value IS NOT NULL 
        AND cell_value != ''
        ORDER BY sheet_name, cell_address
    ''')
    
    all_data = cursor.fetchall()
    conn.close()
    
    print(f"📊 找到 {len(all_data)} 個有值的儲存格資料")
    
    # 按儲存格位置分組分析
    cell_patterns = defaultdict(list)
    
    for sheet_name, cell_address, cell_value, file_name in all_data:
        cell_patterns[cell_address].append({
            'sheet': sheet_name,
            'value': cell_value,
            'file': file_name
        })
    
    print(f"📋 分析 {len(cell_patterns)} 個不同的儲存格位置")
    
    # 分析每個儲存格的變化模式
    fixed_cells = {}      # 固定不變的儲存格
    variable_cells = {}   # 經常變動的儲存格
    date_cells = {}       # 包含日期的儲存格
    
    for cell_address, values in cell_patterns.items():
        unique_values = list(set([v['value'] for v in values]))
        
        if len(unique_values) == 1:
            # 完全固定的儲存格
            fixed_cells[cell_address] = unique_values[0]
        elif len(unique_values) <= 3:
            # 少量變化的儲存格（可能是日期、進度等）
            variable_cells[cell_address] = unique_values
        else:
            # 經常變動的儲存格
            variable_cells[cell_address] = unique_values[:5]  # 只顯示前5個
        
        # 檢查是否包含日期模式
        for value in unique_values[:3]:
            if any(date_pattern in str(value) for date_pattern in ['2024-', '星期', '年', '月', '日']):
                date_cells[cell_address] = unique_values[:3]
                break
    
    print(f"\n📊 分析結果:")
    print(f"  🔒 固定儲存格: {len(fixed_cells)} 個")
    print(f"  🔄 變動儲存格: {len(variable_cells)} 個") 
    print(f"  📅 日期儲存格: {len(date_cells)} 個")
    
    # 顯示固定儲存格（這些不需要變動）
    print(f"\n🔒 固定儲存格 (前20個):")
    for i, (cell_addr, value) in enumerate(list(fixed_cells.items())[:20]):
        print(f"  {cell_addr}: '{value}'")
    
    # 顯示變動儲存格（這些需要填入變數）
    print(f"\n🔄 變動儲存格 (前15個):")
    for i, (cell_addr, values) in enumerate(list(variable_cells.items())[:15]):
        values_str = ' | '.join([str(v)[:30] for v in values])
        print(f"  {cell_addr}: {values_str}")
    
    # 顯示日期相關儲存格
    print(f"\n📅 日期相關儲存格:")
    for cell_addr, values in list(date_cells.items())[:10]:
        values_str = ' | '.join([str(v)[:30] for v in values])
        print(f"  {cell_addr}: {values_str}")
    
    return fixed_cells, variable_cells, date_cells

def create_template_from_analysis(fixed_cells, variable_cells, date_cells):
    """基於分析結果創建正確的範本"""
    
    print(f"\n🎨 基於分析結果創建正確範本...")
    
    # 使用用戶提供的正確範本作為基礎
    template_path = "excel_report_converter/output/fixed_supervision_template.xlsx"
    
    if not os.path.exists(template_path):
        print(f"❌ 找不到用戶提供的正確範本: {template_path}")
        return None
    
    # 複製用戶的正確範本
    wb = openpyxl.load_workbook(template_path)
    ws = wb.active
    
    print(f"✅ 載入用戶提供的正確範本: {ws.title}")
    
    # 標記需要變動的儲存格
    variable_markers = {}
    
    # 檢查範本中的每個儲存格
    for row in ws.iter_rows():
        for cell in row:
            if cell.value:
                cell_addr = cell.coordinate
                
                # 如果這個位置在變動儲存格中，標記為變數
                if cell_addr in variable_cells:
                    # 根據內容類型決定變數名稱
                    if cell_addr in date_cells:
                        variable_markers[cell_addr] = f"{{{{date_{cell_addr.lower()}}}}}"
                    elif any(keyword in str(cell.value).lower() for keyword in ['進度', '%']):
                        variable_markers[cell_addr] = f"{{{{progress_{cell_addr.lower()}}}}}"
                    elif any(keyword in str(cell.value).lower() for keyword in ['天氣', '氣候']):
                        variable_markers[cell_addr] = f"{{{{weather_{cell_addr.lower()}}}}}"
                    else:
                        variable_markers[cell_addr] = f"{{{{var_{cell_addr.lower()}}}}}"
    
    # 創建帶變數標記的範本
    output_path = "excel_report_converter/output/analyzed_supervision_template.xlsx"
    
    # 在註釋中記錄變數位置
    if ws.max_row < 40:
        comment_row = ws.max_row + 2
        ws[f'A{comment_row}'] = "變數位置說明:"
        
        row_num = comment_row + 1
        for cell_addr, var_name in list(variable_markers.items())[:10]:
            ws[f'A{row_num}'] = f"{cell_addr}: {var_name}"
            row_num += 1
    
    wb.save(output_path)
    wb.close()
    
    print(f"✅ 分析範本已儲存: {output_path}")
    print(f"📊 標記了 {len(variable_markers)} 個變數位置")
    
    return output_path, variable_markers

def compare_with_original_data():
    """與原始資料比對驗證"""
    
    print(f"\n🔍 與原始監造資料比對驗證...")
    
    # 從資料庫獲取一份完整的監造報表作為對照
    conn = sqlite3.connect('excel_report_converter/excel_reports.db')
    cursor = conn.cursor()
    
    # 獲取2024-02-04的監造資料（與用戶範本相同日期）
    cursor.execute('''
        SELECT cell_address, cell_value
        FROM complete_cell_data 
        WHERE file_name LIKE '%(i)%' 
        AND sheet_name = '2024-02-04(星期日)'
        AND cell_value IS NOT NULL 
        AND cell_value != ''
        ORDER BY cell_address
    ''')
    
    original_data = dict(cursor.fetchall())
    conn.close()
    
    print(f"📊 獲取原始資料: {len(original_data)} 個儲存格")
    
    # 讀取用戶的正確範本
    template_path = "excel_report_converter/output/fixed_supervision_template.xlsx"
    wb = openpyxl.load_workbook(template_path)
    ws = wb.active
    
    template_data = {}
    for row in ws.iter_rows():
        for cell in row:
            if cell.value:
                template_data[cell.coordinate] = cell.value
    
    wb.close()
    
    print(f"📊 範本資料: {len(template_data)} 個儲存格")
    
    # 比對分析
    matches = 0
    differences = 0
    missing_in_template = 0
    extra_in_template = 0
    
    print(f"\n📋 比對結果:")
    
    # 檢查原始資料中的每個儲存格
    for cell_addr, original_value in original_data.items():
        if cell_addr in template_data:
            template_value = template_data[cell_addr]
            if str(original_value).strip() == str(template_value).strip():
                matches += 1
            else:
                differences += 1
                if differences <= 10:  # 只顯示前10個差異
                    print(f"  ❌ {cell_addr}: 原始='{original_value}' | 範本='{template_value}'")
        else:
            missing_in_template += 1
    
    # 檢查範本中多出的儲存格
    for cell_addr in template_data:
        if cell_addr not in original_data:
            extra_in_template += 1
    
    similarity = (matches / len(original_data) * 100) if original_data else 0
    
    print(f"\n📊 比對統計:")
    print(f"  ✅ 完全匹配: {matches} 個儲存格")
    print(f"  ❌ 內容不同: {differences} 個儲存格")
    print(f"  ⚠️ 範本缺少: {missing_in_template} 個儲存格")
    print(f"  ➕ 範本多出: {extra_in_template} 個儲存格")
    print(f"  📈 相似度: {similarity:.1f}%")
    
    return similarity

def main():
    """主函數"""
    
    print("🚀 按照用戶建議分析固定vs變動儲存格")
    print("=" * 60)
    
    # 1. 分析儲存格模式
    fixed_cells, variable_cells, date_cells = analyze_supervision_cell_patterns()
    
    # 2. 基於分析創建範本
    template_info = create_template_from_analysis(fixed_cells, variable_cells, date_cells)
    
    # 3. 與原始資料比對驗證
    similarity = compare_with_original_data()
    
    print(f"\n🎯 總結:")
    print(f"  📋 用戶提供的範本相似度: {similarity:.1f}%")
    print(f"  🔒 識別固定儲存格: {len(fixed_cells)} 個")
    print(f"  🔄 識別變動儲存格: {len(variable_cells)} 個")
    
    if similarity > 80:
        print(f"  ✅ 用戶提供的範本非常準確！")
    elif similarity > 60:
        print(f"  ⚠️ 用戶提供的範本基本正確，需要微調")
    else:
        print(f"  ❌ 需要進一步改進範本")

if __name__ == '__main__':
    main()