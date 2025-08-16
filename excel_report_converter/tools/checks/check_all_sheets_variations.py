#!/usr/bin/env python3
"""
檢查所有工作表中I7、B6、J5的變化
"""

import openpyxl
from pathlib import Path

def check_all_variations():
    """檢查所有工作表的變化"""
    
    original_file = "file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if not Path(original_file).exists():
        print(f"❌ 找不到原始檔案")
        return
    
    wb = openpyxl.load_workbook(original_file)
    
    positions = ['I7', 'B6', 'J5']
    
    print("🔍 檢查所有29個工作表的變化:")
    print("=" * 50)
    
    for pos in positions:
        print(f"\n📊 {pos} 完整分析:")
        values = {}
        
        for sheet_name in wb.sheetnames:
            sheet = wb[sheet_name]
            try:
                value = sheet[pos].value
                value_str = str(value) if value is not None else "空白"
                
                if value_str in values:
                    values[value_str] += 1
                else:
                    values[value_str] = 1
                    
            except:
                pass
        
        print(f"  總共 {len(values)} 種不同值:")
        for val, count in sorted(values.items(), key=lambda x: x[1], reverse=True):
            print(f"    '{val}': {count} 次")
        
        # 業務邏輯判斷
        if pos == 'I7':
            print(f"  💡 I7業務邏輯: 預定進度% - 應該根據工程計劃計算")
            print(f"  🔄 建議: 設為變數，計算填入")
        elif pos == 'B6':
            print(f"  💡 B6業務邏輯: 契約變更次數 - 會隨契約變更累積")
            print(f"  🔄 建議: 設為變數，從契約變更記錄計算")
        elif pos == 'J5':
            print(f"  💡 J5業務邏輯: 需要確認具體含義")
            print(f"  🔄 建議: 如果是日期或數值，應設為變數")

if __name__ == '__main__':
    check_all_variations()
    
    print(f"\n🎯 修正建議:")
    print("=" * 20)
    print("基於業務邏輯，這些位置應該設為變數:")
    print("1. I7: 預定進度% - 計算填入")
    print("2. B6: 契約變更次數 - 從資料庫計算")
    print("3. J5: 待確認含義後決定")