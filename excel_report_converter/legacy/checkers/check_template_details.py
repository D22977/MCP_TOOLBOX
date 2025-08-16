#!/usr/bin/env python3
"""
檢查範本詳細內容 - 分析A1標題、H5內容和變數需求
"""

import openpyxl
import sqlite3
from pathlib import Path

def check_template_details():
    """檢查範本的詳細內容"""
    
    print("🔍 檢查範本詳細內容")
    print("=" * 50)
    
    # 檢查生成的範本
    template_file = "templates/supervision_daily_template.xlsx"
    
    if not Path(template_file).exists():
        print(f"❌ 範本檔案不存在: {template_file}")
        return
    
    wb = openpyxl.load_workbook(template_file)
    
    # 檢查第一個工作表
    first_sheet = wb.worksheets[0]
    sheet_name = first_sheet.title
    
    print(f"📄 檢查工作表: {sheet_name}")
    print()
    
    # 1. 檢查A1標題
    print("1️⃣ A1標題檢查:")
    a1_value = first_sheet['A1'].value
    print(f"   A1內容: '{a1_value}'")
    if not a1_value or str(a1_value).strip() == '':
        print("   ⚠️ A1標題為空！")
    else:
        print(f"   ✅ A1有內容: {a1_value}")
    print()
    
    # 2. 檢查H5內容
    print("2️⃣ H5內容檢查:")
    h5_value = first_sheet['H5'].value
    print(f"   H5內容: '{h5_value}'")
    if not h5_value or str(h5_value).strip() == '':
        print("   ⚠️ H5內容為空！")
    else:
        print(f"   ✅ H5有內容: {h5_value}")
    print()
    
    # 3. 檢查關鍵位置的內容
    print("3️⃣ 關鍵位置內容檢查:")
    key_positions = [
        'A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8',
        'B3', 'B4', 'B5', 'B6', 'B7',
        'C5', 'C6', 'C7',
        'D5', 'D6', 'D7',
        'F5', 'F6',
        'G3',
        'H5', 'H6', 'H7'
    ]
    
    for pos in key_positions:
        value = first_sheet[pos].value
        status = "✅ 有內容" if value and str(value).strip() else "❌ 空白"
        print(f"   {pos}: {status} - '{value}'")
    
    print()
    
    # 4. 分析變數需求
    print("4️⃣ 變數需求分析:")
    print("   📊 需要從資料庫填入的變數:")
    
    database_variables = {
        'G3': '填報日期 (每日不同)',
        'B3': '天氣狀況 (每日不同)', 
        'B7': '實際進度% (每日更新)',
        'D7': '實際進度% (同B7)',
        'C7': '實際進度% (同B7)',
        'A10': '施工項目描述 (每日不同)',
        'F10': '契約數量 (從契約資料)',
        'H10': '本日完成數量 (每日不同)',
        'I10': '累計完成數量 (累計計算)'
    }
    
    for pos, desc in database_variables.items():
        value = first_sheet[pos].value
        is_empty = not value or str(value).strip() == ''
        status = "✅ 已清空" if is_empty else f"⚠️ 仍有內容: '{value}'"
        print(f"     {pos}: {desc} - {status}")
    
    print()
    print("   🧮 需要計算填入的變數:")
    
    calculated_variables = {
        'B7': '實際進度% = (累計完成數量 / 契約數量) * 100',
        'D7': '實際進度% (同B7)',
        'C7': '實際進度% (同B7)', 
        'I10': '累計完成數量 = 前日累計 + 本日完成',
        'D6': '工期展延天數 = 實際工期 - 原定工期',
        'B5': '契約工期天數 = 完工日期 - 開工日期'
    }
    
    for pos, formula in calculated_variables.items():
        value = first_sheet[pos].value
        is_empty = not value or str(value).strip() == ''
        status = "✅ 已清空" if is_empty else f"⚠️ 仍有內容: '{value}'"
        print(f"     {pos}: {formula} - {status}")
    
    print()
    
    # 5. 檢查原始檔案對比
    print("5️⃣ 與原始檔案對比:")
    original_file = "file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if Path(original_file).exists():
        wb_orig = openpyxl.load_workbook(original_file)
        first_orig_sheet = wb_orig.worksheets[0]
        
        print(f"   📄 原始檔案第一個工作表: {first_orig_sheet.title}")
        
        # 比較關鍵位置
        for pos in ['A1', 'H5']:
            orig_value = first_orig_sheet[pos].value
            template_value = first_sheet[pos].value
            
            print(f"   {pos}:")
            print(f"     原始: '{orig_value}'")
            print(f"     範本: '{template_value}'")
            
            if orig_value and not template_value:
                print(f"     ⚠️ 範本中{pos}被錯誤清空了！")
            elif orig_value == template_value:
                print(f"     ✅ {pos}內容正確保留")
            else:
                print(f"     ℹ️ {pos}內容有差異")
    else:
        print(f"   ❌ 找不到原始檔案: {original_file}")
    
    print()
    print("🎯 總結建議:")
    print("1. 如果A1標題為空，需要在detailed_analysis_rules.py中將A1設為固定內容")
    print("2. 如果H5內容為空，需要檢查H5的業務邏輯")
    print("3. 確保所有變數位置都已正確清空，準備填入")
    print("4. 建立變數填入的優先順序：資料庫直接填入 → 計算填入")

def check_database_content():
    """檢查資料庫中的內容分布"""
    
    print("\n📊 檢查資料庫內容分布")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect('excel_reports.db')
        cursor = conn.cursor()
        
        # 檢查A1和H5在資料庫中的分布
        for cell_pos in ['A1', 'H5']:
            print(f"\n🔍 {cell_pos} 在資料庫中的分布:")
            
            query = '''
            SELECT cell_value, COUNT(*) as frequency
            FROM complete_cell_data 
            WHERE cell_address = ? AND file_name LIKE '%監造%'
            GROUP BY cell_value
            ORDER BY frequency DESC
            LIMIT 10
            '''
            
            cursor.execute(query, (cell_pos,))
            results = cursor.fetchall()
            
            if results:
                for value, freq in results:
                    print(f"   '{value}': {freq} 次")
            else:
                print(f"   ❌ 資料庫中沒有{cell_pos}的資料")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 資料庫檢查失敗: {e}")

if __name__ == '__main__':
    check_template_details()
    check_database_content()