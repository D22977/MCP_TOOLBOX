#!/usr/bin/env python3
"""
調試監造報表檔案讀取問題
"""

import sys
import os
import pandas as pd
from pathlib import Path

sys.path.append('.')
sys.path.append('src')
sys.path.append('../MCP_Toolbox')

def debug_excel_file(file_path):
    """調試 Excel 檔案讀取"""
    print(f"🔍 調試檔案: {file_path}")
    
    try:
        # 檢查檔案是否存在
        if not os.path.exists(file_path):
            print(f"❌ 檔案不存在: {file_path}")
            return
        
        # 檢查檔案大小
        file_size = os.path.getsize(file_path)
        print(f"📊 檔案大小: {file_size} bytes")
        
        # 嘗試用 pandas 讀取
        print("📄 嘗試用 pandas 讀取...")
        try:
            excel_file = pd.ExcelFile(file_path)
            print(f"✅ 工作表數量: {len(excel_file.sheet_names)}")
            print(f"📋 工作表名稱: {excel_file.sheet_names}")
            
            # 嘗試讀取第一個工作表
            if excel_file.sheet_names:
                first_sheet = excel_file.sheet_names[0]
                print(f"📖 讀取第一個工作表: {first_sheet}")
                
                df = pd.read_excel(file_path, sheet_name=first_sheet, nrows=5)
                print(f"✅ 成功讀取，形狀: {df.shape}")
                print(f"📊 欄位: {list(df.columns)}")
                print("📝 前5行資料:")
                print(df.head())
                
        except Exception as e:
            print(f"❌ pandas 讀取失敗: {str(e)}")
        
        # 嘗試用 openpyxl 讀取
        print("\n📄 嘗試用 openpyxl 讀取...")
        try:
            from openpyxl import load_workbook
            wb = load_workbook(file_path, read_only=True)
            print(f"✅ 工作表數量: {len(wb.sheetnames)}")
            print(f"📋 工作表名稱: {wb.sheetnames}")
            
            # 讀取第一個工作表的一些儲存格
            if wb.sheetnames:
                ws = wb[wb.sheetnames[0]]
                print(f"📖 第一個工作表: {wb.sheetnames[0]}")
                print(f"📊 最大行: {ws.max_row}, 最大列: {ws.max_column}")
                
                # 讀取前幾個儲存格
                for row in range(1, min(6, ws.max_row + 1)):
                    for col in range(1, min(6, ws.max_column + 1)):
                        cell_value = ws.cell(row=row, column=col).value
                        if cell_value:
                            print(f"  [{row},{col}]: {cell_value}")
                            
        except Exception as e:
            print(f"❌ openpyxl 讀取失敗: {str(e)}")
            
    except Exception as e:
        print(f"❌ 整體讀取失敗: {str(e)}")

def main():
    print("🔧 監造報表檔案調試")
    print("=" * 50)
    
    # 測試幾個監造報表檔案
    test_files = [
        "file_convert/監造日周月報表/監造日報表/2024-01-01~2024-01-31(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
        "file_convert/監造日周月報表/監造月報表/2024-01-01~2024-01-31(i)_海軍馬祖基地指揮部住辦大樓新建工程_月報表.xlsx",
        "file_convert/監造日周月報表/監造週報表/2024-01-01~2024-01-07(i)_海軍馬祖基地指揮部住辦大樓新建工程_週報表.xlsx"
    ]
    
    for file_path in test_files:
        debug_excel_file(file_path)
        print("\n" + "="*50 + "\n")

if __name__ == '__main__':
    main()