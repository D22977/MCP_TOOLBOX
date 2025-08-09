#!/usr/bin/env python3
"""
調試日報檔案的工作表內容
"""

import pandas as pd
import os
from pathlib import Path

def debug_daily_report():
    """調試2023年11月日報檔案"""
    
    # 根據資料庫記錄，這個檔案應該包含整個11月的日報
    file_path = "file_convert/監造日周月報表/監造日報表/2023-11-01~2023-11-30(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    print(f"🔍 調試日報檔案: {file_path}")
    print("=" * 80)
    
    if not os.path.exists(file_path):
        print(f"❌ 檔案不存在: {file_path}")
        
        # 搜尋類似的檔案
        base_dir = Path("file_convert")
        if base_dir.exists():
            print(f"\n🔍 搜尋類似檔案...")
            for excel_file in base_dir.glob("**/*2023-11*.xlsx"):
                print(f"  找到: {excel_file}")
        return
    
    try:
        # 讀取Excel檔案
        workbook = pd.ExcelFile(file_path)
        sheet_names = workbook.sheet_names
        
        print(f"📊 檔案資訊:")
        print(f"  檔案大小: {os.path.getsize(file_path) / 1024:.1f} KB")
        print(f"  工作表數量: {len(sheet_names)}")
        
        print(f"\n📋 所有工作表:")
        for i, sheet_name in enumerate(sheet_names, 1):
            print(f"  {i:2d}. {sheet_name}")
            
            # 檢查是否包含2023-11-23
            if '2023-11-23' in sheet_name:
                print(f"      🎯 找到目標日期！")
        
        print(f"\n🔍 檢查2023年11月的工作表:")
        november_sheets = []
        for sheet_name in sheet_names:
            if '2023-11' in sheet_name:
                november_sheets.append(sheet_name)
                print(f"  ✅ {sheet_name}")
        
        print(f"\n📊 11月工作表統計: {len(november_sheets)} 個")
        
        # 檢查是否有2023-11-23
        target_found = False
        for sheet_name in sheet_names:
            if '2023-11-23' in sheet_name:
                target_found = True
                print(f"\n🎯 找到目標工作表: {sheet_name}")
                
                # 讀取該工作表的內容
                try:
                    df = pd.read_excel(file_path, sheet_name=sheet_name)
                    print(f"  工作表大小: {len(df)} 行 x {len(df.columns)} 列")
                    print(f"  是否有資料: {'是' if not df.empty else '否'}")
                    
                    if not df.empty:
                        print(f"  前5行預覽:")
                        print(df.head().to_string())
                        
                except Exception as e:
                    print(f"  ❌ 讀取工作表失敗: {str(e)}")
        
        if not target_found:
            print(f"\n❌ 沒有找到 2023-11-23 的工作表")
            print(f"💡 可能的原因:")
            print(f"  1. 該日期是週末或假日，沒有工作表")
            print(f"  2. 工作表名稱格式不同")
            print(f"  3. 該日期的工作表被跳過或刪除")
            
            # 檢查相近日期
            print(f"\n🔍 檢查相近日期的工作表:")
            for sheet_name in sheet_names:
                if '2023-11-2' in sheet_name:  # 2023-11-20~29
                    print(f"  📅 {sheet_name}")
        
    except Exception as e:
        print(f"❌ 讀取檔案失敗: {str(e)}")

if __name__ == '__main__':
    debug_daily_report()