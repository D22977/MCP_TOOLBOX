#!/usr/bin/env python3
"""
分析H5內容的變化規律
"""

import sqlite3
import openpyxl
from pathlib import Path

def analyze_h5_variations():
    """分析H5在不同工作表中的變化"""
    
    print("🔍 分析H5內容變化規律")
    print("=" * 50)
    
    # 檢查原始檔案中H5的實際內容
    original_file = "file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if Path(original_file).exists():
        wb = openpyxl.load_workbook(original_file)
        
        print("📊 H5在各工作表中的內容:")
        h5_values = {}
        
        for sheet_name in wb.sheetnames[:10]:  # 檢查前10個工作表
            sheet = wb[sheet_name]
            h5_value = sheet['H5'].value
            
            if h5_value:
                h5_str = str(h5_value).strip()
                if h5_str in h5_values:
                    h5_values[h5_str] += 1
                else:
                    h5_values[h5_str] = 1
                
                print(f"  {sheet_name}: '{h5_value}'")
        
        print(f"\n📈 H5值的分布統計:")
        for value, count in sorted(h5_values.items(), key=lambda x: x[1], reverse=True):
            print(f"  '{value}': {count} 次")
        
        # 判斷H5是固定還是變數
        if len(h5_values) == 1:
            print(f"\n✅ H5是固定內容: 所有工作表都是 '{list(h5_values.keys())[0]}'")
            return "fixed"
        else:
            print(f"\n⚠️ H5是變數內容: 發現 {len(h5_values)} 種不同值")
            return "variable"
    
    else:
        print(f"❌ 找不到原始檔案: {original_file}")
        return "unknown"

def analyze_h5_business_logic():
    """分析H5的業務邏輯"""
    
    print(f"\n🎯 H5業務邏輯分析:")
    print("=" * 30)
    
    print("H5位置分析:")
    print("  - 位置: H5")
    print("  - 對應標題: F5 '預定完工日期'")
    print("  - 業務含義: 契約預定的工程完工日期")
    
    print(f"\n📋 H5變化的可能原因:")
    print("1. 契約變更: 工期延長或縮短")
    print("2. 展延申請: 因天候或其他因素申請展延")
    print("3. 契約修正: 重新協商完工日期")
    print("4. 階段性調整: 不同階段有不同完工目標")
    
    print(f"\n🔄 H5的填入邏輯應該是:")
    print("📊 從資料庫填入: contract_changes表中的最新完工日期")
    print("🧮 計算邏輯: 開工日期 + 契約工期天數 + 展延天數")
    
    return {
        'type': 'variable',
        'source': 'database_calculated',
        'table': 'contract_changes',
        'calculation': '開工日期 + 契約工期 + 展延天數'
    }

def check_contract_changes_table():
    """檢查契約變更表中的完工日期資料"""
    
    print(f"\n📊 檢查契約變更表:")
    print("=" * 30)
    
    try:
        conn = sqlite3.connect('excel_reports.db')
        cursor = conn.cursor()
        
        # 檢查contract_changes表結構
        cursor.execute("PRAGMA table_info(contract_changes)")
        columns = cursor.fetchall()
        
        print("表格結構:")
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
        
        # 檢查完工日期相關資料
        cursor.execute("""
            SELECT change_date, original_completion_date, new_completion_date, change_reason
            FROM contract_changes 
            WHERE original_completion_date IS NOT NULL OR new_completion_date IS NOT NULL
            ORDER BY change_date DESC
            LIMIT 10
        """)
        
        results = cursor.fetchall()
        
        if results:
            print(f"\n最近的完工日期變更記錄:")
            for row in results:
                change_date, orig_date, new_date, reason = row
                print(f"  {change_date}: {orig_date} → {new_date} ({reason})")
        else:
            print(f"\n⚠️ 沒有找到完工日期變更記錄")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 資料庫檢查失敗: {e}")

if __name__ == '__main__':
    # 1. 分析H5的實際變化
    h5_type = analyze_h5_variations()
    
    # 2. 分析業務邏輯
    business_logic = analyze_h5_business_logic()
    
    # 3. 檢查資料庫
    check_contract_changes_table()
    
    # 4. 給出結論
    print(f"\n🎯 結論:")
    print("=" * 20)
    if h5_type == "fixed":
        print("❌ 錯誤判斷: H5在當前檔案中是固定的，但業務邏輯上應該是變數")
        print("💡 建議: H5應該設為變數，從契約資料中動態填入")
    elif h5_type == "variable":
        print("✅ 正確判斷: H5確實是變數內容")
        print("💡 建議: H5應該清空，準備從契約資料中填入")
    
    print(f"\n📝 修正detailed_analysis_rules.py:")
    print("將H5從absolutely_fixed_content移除")
    print("將H5加入definitely_variable_content")