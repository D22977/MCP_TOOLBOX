#!/usr/bin/env python3
"""
分析I7、B6、J5等位置的變化規律
"""

import openpyxl
from pathlib import Path

def analyze_cell_variations(cell_positions):
    """分析指定位置的變化規律"""
    
    print("🔍 分析指定位置的變化規律")
    print("=" * 50)
    
    original_file = "file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if not Path(original_file).exists():
        print(f"❌ 找不到原始檔案: {original_file}")
        return
    
    wb = openpyxl.load_workbook(original_file)
    
    # 分析每個位置
    for cell_pos in cell_positions:
        print(f"\n📊 {cell_pos} 在各工作表中的內容:")
        
        cell_values = {}
        sample_sheets = []
        
        # 檢查前15個工作表
        for i, sheet_name in enumerate(wb.sheetnames[:15]):
            sheet = wb[sheet_name]
            
            try:
                cell_value = sheet[cell_pos].value
                cell_str = str(cell_value).strip() if cell_value else "空白"
                
                if cell_str in cell_values:
                    cell_values[cell_str] += 1
                else:
                    cell_values[cell_str] = 1
                
                # 記錄前5個工作表的詳細內容
                if i < 5:
                    sample_sheets.append(f"  {sheet_name}: '{cell_value}'")
                    
            except Exception as e:
                print(f"  ⚠️ 讀取 {sheet_name} 的 {cell_pos} 失敗: {e}")
        
        # 顯示樣本
        for sample in sample_sheets:
            print(sample)
        
        # 顯示統計
        print(f"\n📈 {cell_pos} 值的分布統計:")
        for value, count in sorted(cell_values.items(), key=lambda x: x[1], reverse=True):
            print(f"  '{value}': {count} 次")
        
        # 判斷是否為變數
        unique_values = len([v for v in cell_values.keys() if v != "空白"])
        if unique_values > 1:
            print(f"  ✅ {cell_pos} 是變數內容: 發現 {unique_values} 種不同值")
        elif unique_values == 1:
            print(f"  ⚠️ {cell_pos} 可能是固定內容: 只有1種值")
        else:
            print(f"  ❓ {cell_pos} 全部為空白")

def analyze_business_logic():
    """分析這些位置的業務邏輯"""
    
    print(f"\n🎯 業務邏輯分析:")
    print("=" * 30)
    
    business_meanings = {
        'I7': {
            'meaning': '預定進度百分比',
            'logic': '根據工程進度計劃計算',
            'source': '工程進度表',
            'calculation': '(預定完成工作量 / 總工作量) * 100'
        },
        'B6': {
            'meaning': '契約變更次數',
            'logic': '累計契約變更的次數',
            'source': '契約變更記錄',
            'calculation': 'COUNT(契約變更記錄)'
        },
        'J5': {
            'meaning': '需要確認具體含義',
            'logic': '根據位置推測可能是日期或數值',
            'source': '待確認',
            'calculation': '待確認'
        }
    }
    
    for cell_pos, info in business_meanings.items():
        print(f"\n📋 {cell_pos} - {info['meaning']}:")
        print(f"  業務邏輯: {info['logic']}")
        print(f"  資料來源: {info['source']}")
        print(f"  計算方式: {info['calculation']}")

def check_current_rules():
    """檢查當前規則中這些位置的設定"""
    
    print(f"\n🔍 檢查當前detailed_analysis_rules.py中的設定:")
    print("=" * 50)
    
    try:
        with open('detailed_analysis_rules.py', 'r', encoding='utf-8') as f:
            content = f.read()
            
        positions_to_check = ['I7', 'B6', 'J5']
        
        for pos in positions_to_check:
            if f"'{pos}'" in content:
                print(f"✅ {pos} 已在規則中定義")
                # 找出具體定義
                lines = content.split('\n')
                for line in lines:
                    if f"'{pos}'" in line:
                        print(f"  定義: {line.strip()}")
            else:
                print(f"❌ {pos} 未在規則中定義")
                
    except Exception as e:
        print(f"❌ 讀取規則檔案失敗: {e}")

if __name__ == '__main__':
    # 分析指定位置
    positions = ['I7', 'B6', 'J5']
    analyze_cell_variations(positions)
    
    # 分析業務邏輯
    analyze_business_logic()
    
    # 檢查當前規則
    check_current_rules()
    
    print(f"\n🎯 建議修正:")
    print("=" * 20)
    print("如果分析顯示這些位置是變數內容，應該:")
    print("1. 從absolutely_fixed_content中移除")
    print("2. 加入definitely_variable_content中")
    print("3. 定義正確的填入邏輯")