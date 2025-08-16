#!/usr/bin/env python3
"""
測試變數填入
使用最佳單一範本填入變數資料
"""

import openpyxl
import sqlite3
from datetime import date
from pathlib import Path

def test_variable_filling():
    """測試變數填入"""
    
    print("🔧 測試變數填入")
    print("=" * 50)
    
    # 範本檔案
    template_file = "excel_report_converter/output/最佳單一範本.xlsx"
    
    # 測試日期
    test_date = date(2024, 2, 5)  # 使用2024-02-05作為測試
    
    print(f"📋 範本: {Path(template_file).name}")
    print(f"📅 測試日期: {test_date}")
    
    if not Path(template_file).exists():
        print(f"❌ 範本不存在: {template_file}")
        return False
    
    try:
        # 載入範本
        wb = openpyxl.load_workbook(template_file)
        ws = wb.active
        
        # 從資料庫提取該日期的資料
        data = extract_date_data(test_date)
        
        if not data:
            print(f"❌ 找不到 {test_date} 的資料")
            return False
        
        # 填入變數
        fill_variables(ws, data, test_date)
        
        # 儲存測試結果
        output_file = f"excel_report_converter/output/測試填入變數_{test_date.strftime('%Y%m%d')}.xlsx"
        wb.save(output_file)
        wb.close()
        
        print(f"✅ 變數填入完成")
        print(f"💾 測試檔案: {Path(output_file).name}")
        
        # 檢查填入結果
        check_filled_result(output_file)
        
        return True
        
    except Exception as e:
        print(f"❌ 填入失敗: {e}")
        return False

def extract_date_data(target_date: date):
    """從資料庫提取指定日期的資料"""
    
    print(f"📊 從資料庫提取 {target_date} 的資料")
    
    try:
        conn = sqlite3.connect("excel_report_converter/excel_reports.db")
        cursor = conn.cursor()
        
        # 構建工作表名稱
        weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
        weekday = weekdays[target_date.weekday()]
        sheet_name = f"{target_date.strftime('%Y-%m-%d')}({weekday})"
        
        print(f"  查詢工作表: {sheet_name}")
        
        # 查詢變數儲存格的資料
        variable_cells = ['B3', 'B5', 'B6', 'D6']
        data = {}
        
        for cell in variable_cells:
            cursor.execute("""
                SELECT cell_value
                FROM complete_cell_data 
                WHERE file_name LIKE '%(i)%' 
                AND sheet_name = ?
                AND cell_address = ?
            """, (sheet_name, cell))
            
            result = cursor.fetchone()
            value = result[0] if result else None
            data[cell] = value
            print(f"    {cell}: {value}")
        
        conn.close()
        return data
        
    except Exception as e:
        print(f"❌ 資料庫查詢失敗: {e}")
        return None

def fill_variables(worksheet, data, target_date: date):
    """填入變數到工作表"""
    
    print(f"✏️ 填入變數到工作表")
    
    # 填入資料庫提取的變數
    for cell, value in data.items():
        if value is not None:
            worksheet[cell] = value
            print(f"  {cell}: {value}")
    
    # 填入計算的日期變數
    roc_year = target_date.year - 1911
    weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
    weekday = weekdays[target_date.weekday()]
    
    # G3: 填報日期
    g3_value = f"填報日期： {roc_year}年{target_date.month:02d}月{target_date.day:02d}日({weekday})"
    worksheet['G3'] = g3_value
    print(f"  G3: {g3_value}")
    
    # H5: 簡短日期 (這裡應該是固定的開工日期，暫時用當前日期)
    h5_value = f"{roc_year}年{target_date.month}月{target_date.day}日"
    worksheet['H5'] = h5_value
    print(f"  H5: {h5_value}")

def check_filled_result(output_file):
    """檢查填入結果"""
    
    print(f"\\n🔍 檢查填入結果")
    
    wb = openpyxl.load_workbook(output_file)
    ws = wb.active
    
    # 檢查所有重要儲存格
    important_cells = ['A1', 'A13', 'A17', 'A25', 'B3', 'B5', 'B6', 'D6', 'G3', 'H5']
    
    for cell in important_cells:
        value = ws[cell].value
        display_value = str(value)[:50] + "..." if value and len(str(value)) > 50 else value
        status = "✅" if value else "❌"
        print(f"  {cell}: {status} {display_value}")
    
    wb.close()

if __name__ == '__main__':
    test_variable_filling()