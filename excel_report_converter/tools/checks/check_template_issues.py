#!/usr/bin/env python3
"""
檢查範本問題
"""

import openpyxl

def check_template_issues():
    print('🔍 檢查範本問題')

    original_file = 'file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx'
    template_file = 'templates/supervision_daily_template.xlsx'

    wb_orig = openpyxl.load_workbook(original_file)
    wb_temp = openpyxl.load_workbook(template_file)

    sheet_name = wb_orig.sheetnames[0]
    ws_orig = wb_orig[sheet_name]
    ws_temp = wb_temp[sheet_name]

    print(f'📄 工作表: {sheet_name}')

    # 檢查關鍵問題
    print('\n🚨 檢查關鍵問題:')

    # 1. A1標題
    print(f'A1 標題:')
    print(f'  原始: {ws_orig["A1"].value}')
    print(f'  範本: {ws_temp["A1"].value}')

    # 2. 第5行行高
    print(f'\n第5行行高:')
    print(f'  原始: {ws_orig.row_dimensions[5].height}')
    print(f'  範本: {ws_temp.row_dimensions[5].height}')

    # 3. I6欄位
    print(f'\nI6 欄位:')
    print(f'  原始: {ws_orig["I6"].value}')
    print(f'  範本: {ws_temp["I6"].value}')

    # 4. 檢查更多重要欄位
    important_cells = ['A1', 'A2', 'A3', 'A4', 'A5', 'I6', 'B5', 'C5']
    print(f'\n📋 重要欄位比較:')
    for cell in important_cells:
        orig = ws_orig[cell].value
        temp = ws_temp[cell].value
        status = '✅' if orig == temp else '❌'
        print(f'  {cell}: {status} 原始="{orig}" 範本="{temp}"')

if __name__ == '__main__':
    check_template_issues()