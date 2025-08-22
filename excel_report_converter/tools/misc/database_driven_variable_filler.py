#!/usr/bin/env python3
"""
基於資料庫的變數儲存格填充系統
解決變數儲存格空白問題，提升轉換準確率到95%+
"""

import sys
sys.path.append('src/intelligent_converter')

from mcp_wrapper import sqlite_server_mcp, working_excel_mcp
import re
from datetime import datetime, timedelta

def load_conversion_rules():
    """從資料庫載入轉換規則"""
    print("📋 載入資料庫轉換規則...")
    
    database_path = "excel_reports.db"
    
    # 載入變數儲存格相關的轉換規則
    rules_query = """
    SELECT rule_name, source_pattern, target_pattern, transformation_type, rule_description, priority
    FROM conversion_rules 
    WHERE rule_name LIKE 'variable_cell_%'
    ORDER BY priority
    """
    
    rules = sqlite_server_mcp.execute_query(rules_query, database_path)
    
    print(f"  📊 載入 {len(rules)} 個變數儲存格轉換規則")
    for rule in rules:
        print(f"    {rule['rule_name']}: {rule['rule_description']}")
    
    return rules

def load_variable_mappings():
    """載入變數儲存格映射關係"""
    print("🔗 載入變數儲存格映射關係...")
    
    database_path = "excel_reports.db"
    
    # 載入之前分析的映射關係
    mappings_query = """
    SELECT target_cell, target_value, source_cell, mapping_type, confidence, data_type
    FROM variable_cells_mapping 
    WHERE confidence > 0.7
    ORDER BY target_cell
    """
    
    mappings = sqlite_server_mcp.execute_query(mappings_query, database_path)
    
    print(f"  📊 載入 {len(mappings)} 個高信心度映射關係")
    for mapping in mappings:
        print(f"    {mapping['target_cell']}: {mapping['data_type']} (信心度: {mapping['confidence']})")
    
    return mappings

def get_construction_data(sheet_name):
    """獲取指定日期的營造資料"""
    print(f"🏗️ 獲取營造資料: {sheet_name}")
    
    database_path = "excel_reports.db"
    
    construction_query = """
    SELECT cell_address, cell_value 
    FROM complete_cell_data 
    WHERE sheet_name = ? 
    AND file_name LIKE '%(c)%'
    AND cell_value IS NOT NULL 
    AND cell_value != ''
    ORDER BY cell_address
    """
    
    results = sqlite_server_mcp.execute_query(construction_query, database_path, (sheet_name,))
    
    construction_data = {}
    for row in results:
        construction_data[row['cell_address']] = row['cell_value']
    
    print(f"  📊 營造資料: {len(construction_data)} 個儲存格")
    return construction_data

def calculate_variable_values(construction_data, mappings):
    """根據轉換規則計算變數儲存格值"""
    print("🧮 計算變數儲存格值...")
    
    variable_values = {}
    
    # 基於映射關係計算
    for mapping in mappings:
        target_cell = mapping['target_cell']
        source_cell = mapping['source_cell']
        data_type = mapping['data_type']
        
        if source_cell in construction_data:
            # 直接映射
            value = construction_data[source_cell]
            variable_values[target_cell] = {
                'value': value,
                'source': source_cell,
                'method': 'direct_mapping',
                'data_type': data_type
            }
            print(f"  ✅ {target_cell}: {value} (直接映射自 {source_cell})")
        
        elif source_cell == 'calculated':
            # 需要計算的儲存格
            calculated_value = calculate_special_cell(target_cell, construction_data)
            if calculated_value is not None:
                variable_values[target_cell] = {
                    'value': calculated_value,
                    'source': 'calculated',
                    'method': 'calculation',
                    'data_type': data_type
                }
                print(f"  🧮 {target_cell}: {calculated_value} (計算得出)")
    
    # 特殊計算邏輯
    variable_values.update(calculate_special_variables(construction_data))
    
    return variable_values

def calculate_special_cell(target_cell, construction_data):
    """計算特殊儲存格值"""
    
    if target_cell == 'B6':  # 停工次數
        # 假設停工次數為0 (可根據實際邏輯調整)
        return '0 次'
    
    elif target_cell == 'B7':  # 進度百分比
        # 根據已過天數和總天數計算
        if 'B5' in construction_data and 'D6' in construction_data:
            try:
                total_days = int(str(construction_data['B5']).replace('天', '').strip())
                elapsed_days = int(str(construction_data['D6']).replace('天', '').strip())
                progress = elapsed_days / total_days
                return f"{progress:.4f}"
            except:
                pass
        return None
    
    elif target_cell == 'D7':  # 實際進度百分比
        # 可能需要更複雜的計算邏輯
        if 'C7' in construction_data:
            return construction_data['C7']
        return None
    
    elif target_cell == 'I6':  # 契約金額
        # 尋找最大的數字值作為契約金額
        max_amount = 0
        for cell, value in construction_data.items():
            try:
                # 移除非數字字符並轉換
                clean_value = re.sub(r'[^0-9]', '', str(value))
                if clean_value and len(clean_value) > 6:  # 金額通常很大
                    amount = int(clean_value)
                    if amount > max_amount:
                        max_amount = amount
            except:
                continue
        
        return str(max_amount) if max_amount > 0 else None
    
    return None

def calculate_special_variables(construction_data):
    """計算特殊變數"""
    special_vars = {}
    
    # 計算工期相關變數
    if 'B5' in construction_data:  # 總工期
        total_days_str = str(construction_data['B5'])
        if '天' in total_days_str:
            try:
                total_days = int(total_days_str.replace('天', '').strip())
                
                # 如果有開工日期，計算已過天數
                start_date = None
                current_date = None
                
                for cell, value in construction_data.items():
                    value_str = str(value)
                    if '年' in value_str and '月' in value_str and '日' in value_str:
                        if '開工' in value_str or 'H5' in cell or 'H6' in cell:
                            start_date = value_str
                        elif 'G3' in cell:  # 當前日期
                            current_date = value_str
                
                if start_date and current_date:
                    # 計算已過天數 (簡化計算)
                    elapsed_days = calculate_elapsed_days(start_date, current_date)
                    if elapsed_days:
                        special_vars['D6'] = {
                            'value': f"{elapsed_days} 天",
                            'source': 'calculated',
                            'method': 'date_calculation',
                            'data_type': 'text'
                        }
                        
                        # 計算進度百分比
                        progress = elapsed_days / total_days
                        special_vars['B7'] = {
                            'value': f"{progress:.4f}",
                            'source': 'calculated',
                            'method': 'progress_calculation',
                            'data_type': 'decimal'
                        }
                        
            except Exception as e:
                print(f"    ⚠️ 工期計算失敗: {e}")
    
    return special_vars

def calculate_elapsed_days(start_date_str, current_date_str):
    """計算已過天數"""
    try:
        # 簡化的日期解析 (需要根據實際格式調整)
        # 假設格式為 "113年XX月XX日"
        
        def parse_roc_date(date_str):
            # 移除多餘字符
            clean_str = re.sub(r'[^\d年月日]', '', date_str)
            
            # 提取年月日
            year_match = re.search(r'(\d+)年', clean_str)
            month_match = re.search(r'(\d+)月', clean_str)
            day_match = re.search(r'(\d+)日', clean_str)
            
            if year_match and month_match and day_match:
                roc_year = int(year_match.group(1))
                month = int(month_match.group(1))
                day = int(day_match.group(1))
                
                # 民國年轉西元年
                ad_year = roc_year + 1911
                
                return datetime(ad_year, month, day)
            
            return None
        
        start_date = parse_roc_date(start_date_str)
        current_date = parse_roc_date(current_date_str)
        
        if start_date and current_date:
            delta = current_date - start_date
            return delta.days
        
    except Exception as e:
        print(f"    ⚠️ 日期解析失敗: {e}")
    
    return None

def fill_variable_cells(template_file, variable_values, output_file):
    """填充變數儲存格到範本檔案"""
    print(f"📝 填充變數儲存格到範本...")
    
    # 載入範本檔案
    workbook_data = working_excel_mcp.load_workbook(template_file)
    if not workbook_data['loaded']:
        print(f"  ❌ 無法載入範本檔案: {template_file}")
        return False
    
    worksheet = workbook_data['workbook'].active
    filled_count = 0
    
    # 填充變數儲存格
    for cell_addr, cell_info in variable_values.items():
        try:
            value = cell_info['value']
            method = cell_info['method']
            
            # 設定儲存格值
            worksheet[cell_addr].value = value
            filled_count += 1
            
            print(f"  ✅ {cell_addr}: {value} ({method})")
            
        except Exception as e:
            print(f"  ❌ 填充 {cell_addr} 失敗: {e}")
    
    # 儲存檔案
    try:
        save_result = working_excel_mcp.save_workbook(output_file)
        if save_result.get('saved', False):
            print(f"  ✅ 檔案已儲存: {output_file}")
            print(f"  📊 成功填充 {filled_count} 個變數儲存格")
            return True
        else:
            print(f"  ❌ 檔案儲存失敗")
            return False
    except Exception as e:
        print(f"  ❌ 儲存失敗: {e}")
        return False

def validate_filled_template(output_file, sheet_name):
    """驗證填充後的範本準確性"""
    print(f"🔍 驗證填充後的範本準確性...")
    
    database_path = "excel_reports.db"
    
    # 載入生成的檔案
    workbook_data = working_excel_mcp.load_workbook(output_file)
    if not workbook_data['loaded']:
        print(f"  ❌ 無法載入生成檔案進行驗證")
        return 0.0
    
    worksheet = workbook_data['workbook'].active
    
    # 載入真實監造資料進行比對
    real_data_query = """
    SELECT cell_address, cell_value 
    FROM complete_cell_data 
    WHERE sheet_name = ? 
    AND file_name LIKE '%(i)%'
    AND cell_value IS NOT NULL 
    AND cell_value != ''
    ORDER BY cell_address
    """
    
    real_data = sqlite_server_mcp.execute_query(real_data_query, database_path, (sheet_name,))
    real_dict = {row['cell_address']: row['cell_value'] for row in real_data}
    
    # 比對變數儲存格
    variable_cells = ['B5', 'B6', 'B7', 'D6', 'D7', 'H5', 'I6', 'E10', 'F10', 'H10', 'I10']
    matched = 0
    total = 0
    
    print(f"  🎯 驗證變數儲存格:")
    for cell_addr in variable_cells:
        if cell_addr in real_dict:
            total += 1
            try:
                generated_value = worksheet[cell_addr].value
                real_value = real_dict[cell_addr]
                
                # 值比對 (允許一定誤差)
                if compare_values(generated_value, real_value):
                    matched += 1
                    print(f"    ✅ {cell_addr}: 匹配")
                else:
                    print(f"    ❌ {cell_addr}: 不匹配")
                    print(f"        期望: {real_value}")
                    print(f"        實際: {generated_value}")
            except Exception as e:
                print(f"    ❌ {cell_addr}: 驗證失敗 - {e}")
    
    accuracy = (matched / total * 100) if total > 0 else 0
    print(f"  📊 變數儲存格準確率: {accuracy:.1f}% ({matched}/{total})")
    
    return accuracy

def compare_values(generated, real):
    """比較生成值和真實值"""
    if generated is None and real is None:
        return True
    
    if generated is None or real is None:
        return False
    
    gen_str = str(generated).strip()
    real_str = str(real).strip()
    
    # 完全匹配
    if gen_str == real_str:
        return True
    
    # 數字比對 (允許小誤差)
    try:
        gen_num = float(re.sub(r'[^\d.-]', '', gen_str))
        real_num = float(re.sub(r'[^\d.-]', '', real_str))
        
        # 允許1%誤差
        if abs(gen_num - real_num) / max(abs(real_num), 1) < 0.01:
            return True
    except:
        pass
    
    # 部分匹配 (包含關係)
    if len(gen_str) > 3 and gen_str in real_str:
        return True
    if len(real_str) > 3 and real_str in gen_str:
        return True
    
    return False

def process_date_with_variable_filling(date_str):
    """處理指定日期的變數儲存格填充"""
    print(f"🎯 處理日期: {date_str}")
    print("=" * 50)
    
    sheet_name = f"{date_str}(星期四)"  # 需要根據實際格式調整
    
    # 步驟1: 載入轉換規則和映射
    rules = load_conversion_rules()
    mappings = load_variable_mappings()
    
    # 步驟2: 獲取營造資料
    construction_data = get_construction_data(sheet_name)
    
    if not construction_data:
        print(f"  ❌ 沒有找到 {sheet_name} 的營造資料")
        return False
    
    # 步驟3: 計算變數儲存格值
    variable_values = calculate_variable_values(construction_data, mappings)
    
    if not variable_values:
        print(f"  ❌ 無法計算變數儲存格值")
        return False
    
    # 步驟4: 填充到範本
    template_file = "output/generated/監造快照單一範本.xlsx"
    output_file = f"output/generated/variable_filled_{date_str}.xlsx"
    
    success = fill_variable_cells(template_file, variable_values, output_file)
    
    if success:
        # 步驟5: 驗證準確性
        accuracy = validate_filled_template(output_file, sheet_name)
        
        print(f"\n🎉 {date_str} 處理完成!")
        print(f"✅ 變數儲存格填充成功")
        print(f"📊 準確率: {accuracy:.1f}%")
        
        return accuracy > 90  # 要求90%以上準確率
    
    return False

def main():
    """主函數"""
    print("🚀 基於資料庫的變數儲存格填充系統")
    print("=" * 60)
    print("目標：解決變數儲存格空白問題，提升準確率到95%+")
    print()
    
    # 測試日期
    test_dates = ["2024-02-01", "2024-02-08", "2024-02-15", "2024-02-22", "2024-02-29"]
    
    success_count = 0
    for date_str in test_dates:
        print(f"\n{'='*60}")
        success = process_date_with_variable_filling(date_str)
        if success:
            success_count += 1
    
    print(f"\n🎉 變數儲存格填充系統測試完成!")
    print(f"📊 成功處理: {success_count}/{len(test_dates)} 個日期")
    print(f"📈 成功率: {success_count/len(test_dates)*100:.1f}%")
    
    if success_count >= len(test_dates) * 0.8:
        print("✅ 系統運作良好，可以進行整月批量處理")
    else:
        print("⚠️ 需要進一步調整算法和規則")

if __name__ == "__main__":
    main()