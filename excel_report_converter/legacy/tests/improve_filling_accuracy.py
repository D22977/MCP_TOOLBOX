#!/usr/bin/env python3
"""
改進填充準確率 - 修正格式和邏輯問題
"""

import sys
import os
import sqlite3
import openpyxl
from datetime import datetime
from pathlib import Path
import shutil
import re

def convert_date_format(date_str):
    """轉換日期格式為民國年格式"""
    
    if not date_str:
        return ""
    
    try:
        # 如果是 2024-02-15 格式
        if re.match(r'\d{4}-\d{2}-\d{2}', date_str):
            year, month, day = date_str.split('-')
            minguo_year = int(year) - 1911
            
            # 轉換為星期幾
            from datetime import datetime
            date_obj = datetime.strptime(date_str, '%Y-%m-%d')
            weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
            weekday = weekdays[date_obj.weekday()]
            
            return f"填報日期： {minguo_year}年{int(month):02d}月{int(day):02d}日({weekday})"
        
        return date_str
        
    except Exception as e:
        print(f"⚠️ 日期格式轉換失敗: {e}")
        return date_str

def extract_accurate_data():
    """提取更準確的資料"""
    
    print("🔍 提取更準確的監造報表資料")
    print("=" * 50)
    
    source_file = "file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if not Path(source_file).exists():
        print(f"❌ 找不到來源檔案")
        return None
    
    wb = openpyxl.load_workbook(source_file)
    test_sheet_name = "2024-02-15(星期四)"
    
    if test_sheet_name not in wb.sheetnames:
        test_sheet_name = wb.sheetnames[14]
    
    sheet = wb[test_sheet_name]
    
    print(f"📄 提取工作表: {test_sheet_name}")
    
    # 更準確的資料提取
    extracted_data = {
        'report_date': test_sheet_name.split('(')[0],  # 2024-02-15
        'project_name': safe_get_cell_value(sheet, 'B4'),
        'weather': safe_get_cell_value(sheet, 'B3'),
        'contract_period': safe_get_cell_value(sheet, 'B5'),
        'start_date': safe_get_cell_value(sheet, 'D5'),
        'planned_completion_date': safe_get_cell_value(sheet, 'H5'),
        'contract_changes': safe_get_cell_value(sheet, 'B6'),
        'planned_progress': safe_get_cell_value(sheet, 'I7'),
        'actual_progress_b7': safe_get_cell_value(sheet, 'B7'),  # B7的實際進度
        'actual_progress_d7': safe_get_cell_value(sheet, 'D7'),  # D7的實際進度
        'extension_days': safe_get_cell_value(sheet, 'D6'),
        'construction_items': safe_get_cell_value(sheet, 'A10'),
        'contract_amount': safe_get_cell_value(sheet, 'H6'),
        'contract_quantity': safe_get_cell_value(sheet, 'F10'),
        'daily_completed': safe_get_cell_value(sheet, 'H10'),
        'cumulative_completed': safe_get_cell_value(sheet, 'I10'),
        # 提取G3的完整格式
        'formatted_report_date': safe_get_cell_value(sheet, 'G3'),
    }
    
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

def fill_template_accurately(extracted_data):
    """更準確地填充範本"""
    
    print(f"\n🎯 更準確地填充範本")
    print("=" * 50)
    
    template_file = "templates/supervision_daily_template.xlsx"
    filled_template = "output/improved_filled_template.xlsx"
    
    os.makedirs("output", exist_ok=True)
    shutil.copy2(template_file, filled_template)
    
    wb = openpyxl.load_workbook(filled_template)
    sheet = wb.worksheets[0]
    
    print(f"📄 填充工作表: {sheet.title}")
    
    # 改進的填充對應關係
    filling_mappings = {
        # 使用原始格式的填報日期
        'G3': extracted_data.get('formatted_report_date', '') or convert_date_format(extracted_data.get('report_date', '')),
        'B3': extracted_data.get('weather', ''),
        'B5': extracted_data.get('contract_period', ''),
        'B7': extracted_data.get('actual_progress_b7', ''),  # 使用B7的實際值
        'D7': extracted_data.get('actual_progress_d7', ''),  # 使用D7的實際值
        'I7': extracted_data.get('planned_progress', ''),
        'D6': extracted_data.get('extension_days', ''),
        'H5': extracted_data.get('planned_completion_date', ''),
        'B6': extracted_data.get('contract_changes', ''),
        'A10': extracted_data.get('construction_items', ''),
        'F10': extracted_data.get('contract_quantity', ''),
        'H10': extracted_data.get('daily_completed', ''),
        'I10': extracted_data.get('cumulative_completed', ''),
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
    
    wb.save(filled_template)
    
    print(f"\n✅ 改進填充完成:")
    print(f"  📊 成功填充: {filled_count} 個欄位")
    print(f"  💾 儲存至: {filled_template}")
    
    return filled_template

def compare_improved_accuracy(filled_template, original_file, test_sheet_name):
    """改進後的準確度比對"""
    
    print(f"\n🎯 改進後的準確度比對")
    print("=" * 50)
    
    wb_filled = openpyxl.load_workbook(filled_template)
    sheet_filled = wb_filled.worksheets[0]
    
    wb_original = openpyxl.load_workbook(original_file)
    sheet_original = wb_original[test_sheet_name]
    
    print(f"📄 比對: 改進填充範本 vs {test_sheet_name}")
    
    comparison_positions = [
        'A1', 'G3', 'B3', 'B4', 'B5', 'B6', 'B7', 
        'D5', 'D6', 'D7', 'H5', 'H6', 'I7', 
        'A10', 'F10', 'H10', 'I10'
    ]
    
    matches = 0
    total_compared = 0
    differences = []
    
    for pos in comparison_positions:
        try:
            filled_value = sheet_filled[pos].value
            original_value = sheet_original[pos].value
            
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
    
    accuracy = (matches / total_compared * 100) if total_compared > 0 else 0
    
    print(f"\n📊 改進後比對結果:")
    print(f"  📋 總比對項目: {total_compared}")
    print(f"  ✅ 一致項目: {matches}")
    print(f"  ❌ 差異項目: {len(differences)}")
    print(f"  📈 準確率: {accuracy:.1f}%")
    
    return accuracy, differences

def check_snapshot_data_properly():
    """正確檢查快照資料"""
    
    print(f"\n📸 正確檢查快照資料")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect('excel_reports.db')
        cursor = conn.cursor()
        
        # 檢查snapshot_log表
        cursor.execute("SELECT COUNT(*) FROM snapshot_log")
        snapshot_count = cursor.fetchone()[0]
        print(f"📊 快照記錄總數: {snapshot_count}")
        
        if snapshot_count > 0:
            # 檢查最近的快照記錄
            cursor.execute("""
                SELECT snapshot_id, file_name, sheet_name, anomaly_type, created_at
                FROM snapshot_log 
                ORDER BY created_at DESC 
                LIMIT 10
            """)
            
            recent_snapshots = cursor.fetchall()
            
            print(f"\n📋 最近的快照記錄:")
            for record in recent_snapshots:
                snapshot_id, file_name, sheet_name, anomaly_type, created_at = record
                print(f"  - ID {snapshot_id}: {file_name} / {sheet_name}")
                print(f"    異常類型: {anomaly_type} ({created_at})")
        
        # 檢查supervision_reports表
        cursor.execute("PRAGMA table_info(supervision_reports)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'supervision_type' in columns:
            cursor.execute("""
                SELECT COUNT(*) FROM supervision_reports 
                WHERE supervision_type LIKE '%異常%'
            """)
            anomaly_count = cursor.fetchone()[0]
            print(f"\n📊 異常監造記錄數: {anomaly_count}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 快照資料檢查失敗: {e}")

def main():
    """主函數 - 改進版測試"""
    
    print("🚀 監造報表填充準確率改進測試")
    print("=" * 60)
    
    # 1. 提取更準確的資料
    result = extract_accurate_data()
    if not result:
        return
    
    extracted_data, test_sheet_name = result
    
    # 2. 更準確地填充範本
    filled_template = fill_template_accurately(extracted_data)
    if not filled_template:
        return
    
    # 3. 改進後的準確度比對
    original_file = "file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    accuracy, differences = compare_improved_accuracy(filled_template, original_file, test_sheet_name)
    
    # 4. 正確檢查快照資料
    check_snapshot_data_properly()
    
    # 5. 總結
    print(f"\n🎯 改進測試總結:")
    print("=" * 30)
    print(f"✅ 資料提取: 完成 (更準確)")
    print(f"✅ 範本填充: 完成 (格式修正)")
    print(f"📊 準確率: {accuracy:.1f}%")
    
    if accuracy >= 95:
        print(f"🎉 測試優秀! 準確率達到 {accuracy:.1f}%")
    elif accuracy >= 90:
        print(f"✅ 測試成功! 準確率達到 {accuracy:.1f}%")
    elif accuracy >= 80:
        print(f"⚠️ 測試良好，準確率 {accuracy:.1f}%")
    else:
        print(f"❌ 測試需要進一步改進")
    
    print(f"\n📁 輸出檔案:")
    print(f"  - 改進填充範本: {filled_template}")

if __name__ == '__main__':
    main()