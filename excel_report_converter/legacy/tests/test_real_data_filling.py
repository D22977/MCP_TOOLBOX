#!/usr/bin/env python3
"""
實戰測試：填入現有監造報表資料並進行100%比對
"""

import sys
import os
import sqlite3
import openpyxl
from datetime import datetime
from pathlib import Path
import shutil

sys.path.append('src')

def extract_real_supervision_data():
    """從現有監造報表中提取真實資料"""
    
    print("📊 提取現有監造報表資料")
    print("=" * 50)
    
    # 使用現有的監造報表檔案
    source_file = "file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if not Path(source_file).exists():
        print(f"❌ 找不到來源檔案: {source_file}")
        return None
    
    wb = openpyxl.load_workbook(source_file)
    
    # 選擇一個具體的工作表進行測試
    test_sheet_name = "2024-02-15(星期四)"  # 選擇中間的日期
    
    if test_sheet_name not in wb.sheetnames:
        test_sheet_name = wb.sheetnames[14]  # 取第15個工作表
    
    sheet = wb[test_sheet_name]
    
    print(f"📄 提取工作表: {test_sheet_name}")
    
    # 提取關鍵資料
    extracted_data = {
        'report_date': test_sheet_name.split('(')[0],  # 2024-02-15
        'project_name': safe_get_cell_value(sheet, 'B4'),
        'weather': safe_get_cell_value(sheet, 'B3'),
        'contract_period': safe_get_cell_value(sheet, 'B5'),
        'start_date': safe_get_cell_value(sheet, 'D5'),
        'planned_completion_date': safe_get_cell_value(sheet, 'H5'),
        'contract_changes': safe_get_cell_value(sheet, 'B6'),
        'planned_progress': safe_get_cell_value(sheet, 'I7'),
        'actual_progress': safe_get_cell_value(sheet, 'B7'),
        'extension_days': safe_get_cell_value(sheet, 'D6'),
        'construction_items': safe_get_cell_value(sheet, 'A10'),
        'contract_amount': safe_get_cell_value(sheet, 'H6'),
        'contract_quantity': safe_get_cell_value(sheet, 'F10'),
        'daily_completed': safe_get_cell_value(sheet, 'H10'),
        'cumulative_completed': safe_get_cell_value(sheet, 'I10'),
    }
    
    # 顯示提取的資料
    print("✅ 提取的資料:")
    for key, value in extracted_data.items():
        print(f"  {key}: '{value}'")
    
    return extracted_data, test_sheet_name

def safe_get_cell_value(sheet, cell_address):
    """安全獲取儲存格值"""
    try:
        value = sheet[cell_address].value
        return str(value) if value is not None else ""
    except:
        return ""

def fill_template_with_real_data(extracted_data):
    """使用真實資料填充範本"""
    
    print(f"\n🏗️ 使用真實資料填充範本")
    print("=" * 50)
    
    # 載入空白範本
    template_file = "templates/supervision_daily_template.xlsx"
    
    if not Path(template_file).exists():
        print(f"❌ 範本檔案不存在: {template_file}")
        return None
    
    # 複製範本作為工作檔案
    filled_template = "output/filled_supervision_template.xlsx"
    os.makedirs("output", exist_ok=True)
    shutil.copy2(template_file, filled_template)
    
    # 載入範本進行填充
    wb = openpyxl.load_workbook(filled_template)
    sheet = wb.worksheets[0]  # 使用第一個工作表
    
    print(f"📄 填充工作表: {sheet.title}")
    
    # 定義填充對應關係
    filling_mappings = {
        'G3': extracted_data.get('report_date', ''),  # 填報日期
        'B3': extracted_data.get('weather', ''),  # 天氣
        'B5': extracted_data.get('contract_period', ''),  # 契約工期
        'B7': extracted_data.get('actual_progress', ''),  # 實際進度
        'D7': extracted_data.get('actual_progress', ''),  # 實際進度(重複)
        'I7': extracted_data.get('planned_progress', ''),  # 預定進度
        'D6': extracted_data.get('extension_days', ''),  # 展延天數
        'H5': extracted_data.get('planned_completion_date', ''),  # 預定完工日期
        'B6': extracted_data.get('contract_changes', ''),  # 契約變更次數
        'A10': extracted_data.get('construction_items', ''),  # 施工項目
        'F10': extracted_data.get('contract_quantity', ''),  # 契約數量
        'H10': extracted_data.get('daily_completed', ''),  # 本日完成數量
        'I10': extracted_data.get('cumulative_completed', ''),  # 累計完成數量
    }
    
    # 執行填充
    filled_count = 0
    for cell_address, value in filling_mappings.items():
        if value and str(value).strip():
            try:
                sheet[cell_address] = value
                filled_count += 1
                print(f"  ✅ {cell_address}: '{value}'")
            except Exception as e:
                print(f"  ❌ {cell_address}: 填充失敗 - {e}")
        else:
            print(f"  ⚠️ {cell_address}: 無資料")
    
    # 儲存填充後的範本
    wb.save(filled_template)
    
    print(f"\n✅ 範本填充完成:")
    print(f"  📊 成功填充: {filled_count} 個欄位")
    print(f"  💾 儲存至: {filled_template}")
    
    return filled_template

def compare_with_original(filled_template, original_file, test_sheet_name):
    """與原始檔案進行100%比對"""
    
    print(f"\n🔍 進行100%準確度比對")
    print("=" * 50)
    
    # 載入填充後的範本
    wb_filled = openpyxl.load_workbook(filled_template)
    sheet_filled = wb_filled.worksheets[0]
    
    # 載入原始檔案
    wb_original = openpyxl.load_workbook(original_file)
    sheet_original = wb_original[test_sheet_name]
    
    print(f"📄 比對: 填充範本 vs {test_sheet_name}")
    
    # 定義需要比對的關鍵位置
    comparison_positions = [
        'A1',   # 標題
        'G3',   # 填報日期
        'B3',   # 天氣
        'B4',   # 工程名稱(固定)
        'B5',   # 契約工期
        'B6',   # 契約變更次數
        'B7',   # 實際進度
        'D5',   # 開工日期(固定)
        'D6',   # 展延天數
        'D7',   # 實際進度
        'H5',   # 預定完工日期
        'H6',   # 契約金額(固定)
        'I7',   # 預定進度
        'A10',  # 施工項目
        'F10',  # 契約數量
        'H10',  # 本日完成數量
        'I10',  # 累計完成數量
    ]
    
    matches = 0
    total_compared = 0
    differences = []
    
    for pos in comparison_positions:
        try:
            filled_value = sheet_filled[pos].value
            original_value = sheet_original[pos].value
            
            # 標準化比對值
            filled_str = str(filled_value).strip() if filled_value else ""
            original_str = str(original_value).strip() if original_value else ""
            
            total_compared += 1
            
            if filled_str == original_str:
                matches += 1
                print(f"  ✅ {pos}: 一致 - '{original_str}'")
            else:
                differences.append({
                    'position': pos,
                    'filled': filled_str,
                    'original': original_str
                })
                print(f"  ❌ {pos}: 不一致")
                print(f"      填充值: '{filled_str}'")
                print(f"      原始值: '{original_str}'")
                
        except Exception as e:
            print(f"  ⚠️ {pos}: 比對失敗 - {e}")
    
    # 計算準確率
    accuracy = (matches / total_compared * 100) if total_compared > 0 else 0
    
    print(f"\n📊 比對結果:")
    print(f"  📋 總比對項目: {total_compared}")
    print(f"  ✅ 一致項目: {matches}")
    print(f"  ❌ 差異項目: {len(differences)}")
    print(f"  📈 準確率: {accuracy:.1f}%")
    
    # 分析差異原因
    if differences:
        print(f"\n🔍 差異分析:")
        for diff in differences:
            analyze_difference(diff)
    
    return accuracy, differences

def analyze_difference(diff):
    """分析差異原因"""
    
    pos = diff['position']
    filled = diff['filled']
    original = diff['original']
    
    print(f"  📍 {pos}:")
    
    if not filled and original:
        print(f"    原因: 範本中該位置為空白，但原始檔案有值")
        print(f"    建議: 檢查填充邏輯是否正確")
    elif filled and not original:
        print(f"    原因: 範本中有值，但原始檔案為空白")
        print(f"    建議: 檢查原始資料提取邏輯")
    elif filled != original:
        print(f"    原因: 值不相同")
        print(f"    建議: 檢查資料轉換或格式化邏輯")

def check_snapshot_data():
    """檢查快照資料的處理"""
    
    print(f"\n📸 檢查快照資料處理")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect('excel_reports.db')
        cursor = conn.cursor()
        
        # 檢查是否有快照相關的表格
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%snapshot%'")
        snapshot_tables = cursor.fetchall()
        
        if snapshot_tables:
            print("✅ 發現快照相關表格:")
            for table in snapshot_tables:
                print(f"  - {table[0]}")
                
                # 檢查表格內容
                cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
                count = cursor.fetchone()[0]
                print(f"    記錄數: {count}")
        else:
            print("⚠️ 沒有發現快照相關表格")
        
        # 檢查supervision_reports表中的異常記錄
        cursor.execute("""
            SELECT file_name, sheet_name, supervision_type, created_at
            FROM supervision_reports 
            WHERE supervision_type LIKE '%異常%' OR supervision_type LIKE '%snapshot%'
            ORDER BY created_at DESC
            LIMIT 10
        """)
        
        anomaly_records = cursor.fetchall()
        
        if anomaly_records:
            print(f"\n📊 異常記錄 (最近10筆):")
            for record in anomaly_records:
                file_name, sheet_name, sup_type, created_at = record
                print(f"  - {file_name} / {sheet_name}: {sup_type} ({created_at})")
        else:
            print(f"\n✅ 沒有發現異常記錄")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 快照資料檢查失敗: {e}")

def main():
    """主函數"""
    
    print("🚀 監造報表實戰填充測試")
    print("=" * 60)
    
    # 1. 提取真實資料
    result = extract_real_supervision_data()
    if not result:
        return
    
    extracted_data, test_sheet_name = result
    
    # 2. 填充範本
    filled_template = fill_template_with_real_data(extracted_data)
    if not filled_template:
        return
    
    # 3. 進行100%比對
    original_file = "file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    accuracy, differences = compare_with_original(filled_template, original_file, test_sheet_name)
    
    # 4. 檢查快照資料
    check_snapshot_data()
    
    # 5. 總結
    print(f"\n🎯 測試總結:")
    print("=" * 30)
    print(f"✅ 資料提取: 完成")
    print(f"✅ 範本填充: 完成")
    print(f"📊 準確率: {accuracy:.1f}%")
    
    if accuracy >= 90:
        print(f"🎉 測試成功! 準確率達到 {accuracy:.1f}%")
    elif accuracy >= 70:
        print(f"⚠️ 測試部分成功，準確率 {accuracy:.1f}%，需要改進")
    else:
        print(f"❌ 測試需要改進，準確率僅 {accuracy:.1f}%")
    
    print(f"\n📁 輸出檔案:")
    print(f"  - 填充範本: {filled_template}")
    print(f"  - 比對結果: 已顯示在控制台")

if __name__ == '__main__':
    main()