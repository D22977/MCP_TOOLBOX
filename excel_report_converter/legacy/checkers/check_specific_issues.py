#!/usr/bin/env python3
"""
檢查具體問題
"""

import openpyxl

def check_specific_issues():
    print('🔍 檢查具體問題')

    original_file = 'file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx'
    template_file = 'templates/supervision_daily_template.xlsx'

    wb_orig = openpyxl.load_workbook(original_file)
    wb_temp = openpyxl.load_workbook(template_file)

    sheet_name = wb_orig.sheetnames[0]
    ws_orig = wb_orig[sheet_name]
    ws_temp = wb_temp[sheet_name]

    print(f'📄 工作表: {sheet_name}')

    # 1. 檢查為什麼沒有監造報表格式
    print('\n🚨 問題1: 為什麼沒有監造報表格式?')
    print('答案: 因為資料庫中沒有監造報表的complete_cell_data，我只能用複製檔案的方式')

    # 2. 檢查A1標題問題
    print('\n🚨 問題2: A1標題是否正確?')
    print(f'  原始A1: "{ws_orig["A1"].value}" (類型: {type(ws_orig["A1"].value)})')
    print(f'  範本A1: "{ws_temp["A1"].value}" (類型: {type(ws_temp["A1"].value)})')
    
    # 檢查是否有0.5247這個錯誤值
    print('\n🔍 搜尋0.5247錯誤值:')
    found_error = False
    for row in ws_temp.iter_rows():
        for cell in row:
            if cell.value and '0.5247' in str(cell.value):
                print(f'  發現錯誤值在 {cell.coordinate}: {cell.value}')
                found_error = True
    
    if not found_error:
        print('  未發現0.5247錯誤值')

    # 3. 檢查C7
    print('\n🚨 問題3: C7欄位')
    print(f'  原始C7: "{ws_orig["C7"].value}" (類型: {type(ws_orig["C7"].value)})')
    print(f'  範本C7: "{ws_temp["C7"].value}" (類型: {type(ws_temp["C7"].value)})')

    # 檢查更多可能有問題的儲存格
    print('\n📋 檢查前10行的重要儲存格:')
    for row in range(1, 11):
        for col in ['A', 'B', 'C', 'D', 'E']:
            cell_addr = f'{col}{row}'
            orig_val = ws_orig[cell_addr].value
            temp_val = ws_temp[cell_addr].value
            
            if orig_val != temp_val:
                print(f'  {cell_addr}: 原始="{orig_val}" 範本="{temp_val}" ❌')

if __name__ == '__main__':
    check_specific_issues()