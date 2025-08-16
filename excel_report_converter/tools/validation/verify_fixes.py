#!/usr/bin/env python3
"""
驗證修正結果
"""
import openpyxl
from pathlib import Path

def verify_fixes():
    """驗證修正結果"""
    print("🔍 驗證修正結果")
    print("=" * 50)
    
    generated_dir = Path("output/corrected_six_reports")
    
    # 1. 驗證I6儲存格的"元"字修正
    print("1. 驗證I6儲存格的'元'字修正")
    print("-" * 30)
    
    supervision_daily_files = list(generated_dir.glob("整月_監造日報表（整月）_*.xlsx"))
    if supervision_daily_files:
        # 使用最新的檔案
        latest_file = max(supervision_daily_files, key=lambda x: x.stat().st_mtime)
        wb = openpyxl.load_workbook(latest_file, data_only=True)
        first_sheet = wb[wb.sheetnames[0]]
        i6_value = first_sheet['I6'].value
        print(f"  監造日報表 I6: '{i6_value}'")
        if i6_value == '259250000元':
            print("  ✅ I6修正成功")
        else:
            print("  ❌ I6修正失敗")
        wb.close()
    
    # 2. 驗證工作表順序
    print("\n2. 驗證工作表順序")
    print("-" * 30)
    
    weekly_files = list(generated_dir.glob("營造週報表_*.xlsx"))
    if weekly_files:
        # 使用最新的檔案
        latest_file = max(weekly_files, key=lambda x: x.stat().st_mtime)
        wb = openpyxl.load_workbook(latest_file, data_only=True)
        sheet_order = wb.sheetnames
        print(f"  營造週報表順序: {sheet_order}")
        expected_order = ['封面', '週報表', '工地材料', '人員機具']
        if sheet_order == expected_order:
            print("  ✅ 工作表順序正確")
        else:
            print("  ❌ 工作表順序錯誤")
        wb.close()
    
    # 3. 驗證列印設定
    print("\n3. 驗證列印設定")
    print("-" * 30)
    
    if weekly_files:
        # 使用最新的檔案
        latest_file = max(weekly_files, key=lambda x: x.stat().st_mtime)
        wb = openpyxl.load_workbook(latest_file)
        first_sheet = wb[wb.sheetnames[0]]
        scale = first_sheet.page_setup.scale
        orientation = first_sheet.page_setup.orientation
        print(f"  縮放比例: {scale}%")
        print(f"  頁面方向: {orientation}")
        if scale == 78:
            print("  ✅ 列印設定正確")
        else:
            print("  ❌ 列印設定錯誤")
        wb.close()

def main():
    """主函數"""
    verify_fixes()

if __name__ == "__main__":
    main()