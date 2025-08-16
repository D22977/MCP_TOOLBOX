#!/usr/bin/env python3
"""
簡化版變數儲存格修復系統
直接修復現有的轉換系統，填入缺失的變數儲存格
"""

import sys
sys.path.append('src/intelligent_converter')

from mcp_wrapper import sqlite_server_mcp, working_excel_mcp

def get_variable_mappings():
    """獲取變數儲存格映射關係"""
    print("🔗 獲取變數儲存格映射關係...")
    
    database_path = "excel_reports.db"
    
    # 獲取高信心度的映射關係
    mappings_query = """
    SELECT target_cell, target_value, source_cell, mapping_type, confidence
    FROM variable_cells_mapping 
    WHERE confidence >= 0.8
    AND target_cell IN ('B5', 'B6', 'B7', 'D6', 'D7', 'H5', 'I6', 'E10', 'F10', 'H10', 'I10')
    ORDER BY target_cell
    """
    
    mappings = sqlite_server_mcp.execute_query(mappings_query, database_path)
    
    mapping_dict = {}
    for mapping in mappings:
        target_cell = mapping['target_cell']
        if target_cell not in mapping_dict:
            mapping_dict[target_cell] = []
        mapping_dict[target_cell].append(mapping)
    
    print(f"  📊 找到 {len(mapping_dict)} 個變數儲存格的映射關係")
    for cell, mappings_list in mapping_dict.items():
        print(f"    {cell}: {len(mappings_list)} 個映射")
    
    return mapping_dict

def get_construction_data_for_date(sheet_name):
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

def calculate_missing_variables(construction_data, mappings):
    """計算缺失的變數儲存格值"""
    print("🧮 計算缺失的變數儲存格值...")
    
    calculated_values = {}
    
    # 基於映射關係計算
    for target_cell, mapping_list in mappings.items():
        best_mapping = max(mapping_list, key=lambda x: x['confidence'])
        source_cell = best_mapping['source_cell']
        
        if source_cell in construction_data:
            value = construction_data[source_cell]
            calculated_values[target_cell] = value
            print(f"  ✅ {target_cell}: {value} (來源: {source_cell})")
        elif source_cell == 'calculated':
            # 特殊計算邏輯
            if target_cell == 'B6':  # 停工次數
                calculated_values[target_cell] = '0 次'
                print(f"  🧮 {target_cell}: 0 次 (計算: 停工次數)")
            elif target_cell == 'I6':  # 契約金額
                # 尋找最大的數字作為契約金額
                max_amount = find_contract_amount(construction_data)
                if max_amount:
                    calculated_values[target_cell] = str(max_amount)
                    print(f"  🧮 {target_cell}: {max_amount} (計算: 契約金額)")
    
    return calculated_values

def find_contract_amount(construction_data):
    """尋找契約金額"""
    max_amount = 0
    
    for cell, value in construction_data.items():
        try:
            # 移除非數字字符
            clean_value = ''.join(filter(str.isdigit, str(value)))
            if clean_value and len(clean_value) >= 8:  # 金額通常很大
                amount = int(clean_value)
                if amount > max_amount:
                    max_amount = amount
        except:
            continue
    
    return max_amount if max_amount > 100000 else None  # 至少10萬以上才算契約金額

def fix_existing_snapshot_file(date_str, calculated_values):
    """修復現有的快照檔案"""
    print(f"🔧 修復現有快照檔案: {date_str}")
    
    input_file = f"output/generated/correct_snapshot_{date_str}.xlsx"
    
    # 載入現有檔案
    try:
        workbook_data = working_excel_mcp.load_workbook(input_file)
        if not workbook_data['loaded']:
            print(f"  ❌ 無法載入檔案: {input_file}")
            return False
        
        worksheet = workbook_data['workbook'].active
        
        # 填充缺失的變數儲存格
        filled_count = 0
        for cell_addr, value in calculated_values.items():
            try:
                current_value = worksheet[cell_addr].value
                if current_value is None or str(current_value).strip() == '':
                    worksheet[cell_addr].value = value
                    filled_count += 1
                    print(f"    ✅ 填充 {cell_addr}: {value}")
                else:
                    print(f"    ⏭️ 跳過 {cell_addr}: 已有值 {current_value}")
            except Exception as e:
                print(f"    ❌ 填充 {cell_addr} 失敗: {e}")
        
        # 儲存檔案
        if filled_count > 0:
            try:
                # 使用正確的MCP調用方式
                save_result = working_excel_mcp.save_workbook(workbook_data['workbook'], input_file)
                print(f"    ✅ 檔案已更新，填充了 {filled_count} 個變數儲存格")
                return True
            except Exception as e:
                print(f"    ❌ 儲存失敗: {e}")
                return False
        else:
            print(f"    ℹ️ 沒有需要填充的儲存格")
            return True
            
    except Exception as e:
        print(f"  ❌ 處理檔案失敗: {e}")
        return False

def validate_fixed_file(date_str, sheet_name):
    """驗證修復後的檔案"""
    print(f"🔍 驗證修復後的檔案: {date_str}")
    
    input_file = f"output/generated/correct_snapshot_{date_str}.xlsx"
    database_path = "excel_reports.db"
    
    try:
        # 載入修復後的檔案
        workbook_data = working_excel_mcp.load_workbook(input_file)
        if not workbook_data['loaded']:
            print(f"  ❌ 無法載入檔案進行驗證")
            return 0.0
        
        worksheet = workbook_data['workbook'].active
        
        # 載入真實監造資料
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
        
        # 驗證變數儲存格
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
        
    except Exception as e:
        print(f"  ❌ 驗證失敗: {e}")
        return 0.0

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
        import re
        gen_num = float(re.sub(r'[^\d.-]', '', gen_str))
        real_num = float(re.sub(r'[^\d.-]', '', real_str))
        
        # 允許1%誤差
        if abs(gen_num - real_num) / max(abs(real_num), 1) < 0.01:
            return True
    except:
        pass
    
    # 部分匹配
    if len(gen_str) > 3 and gen_str in real_str:
        return True
    if len(real_str) > 3 and real_str in gen_str:
        return True
    
    return False

def process_date(date_str):
    """處理指定日期"""
    print(f"\n🎯 處理日期: {date_str}")
    print("=" * 50)
    
    sheet_name = f"{date_str}(星期四)"  # 假設都是星期四，實際需要調整
    
    # 步驟1: 獲取映射關係
    mappings = get_variable_mappings()
    
    # 步驟2: 獲取營造資料
    construction_data = get_construction_data_for_date(sheet_name)
    
    if not construction_data:
        print(f"  ❌ 沒有找到 {sheet_name} 的營造資料")
        return False
    
    # 步驟3: 計算變數值
    calculated_values = calculate_missing_variables(construction_data, mappings)
    
    if not calculated_values:
        print(f"  ❌ 無法計算變數儲存格值")
        return False
    
    # 步驟4: 修復現有檔案
    success = fix_existing_snapshot_file(date_str, calculated_values)
    
    if success:
        # 步驟5: 驗證結果
        accuracy = validate_fixed_file(date_str, sheet_name)
        
        print(f"\n🎉 {date_str} 處理完成!")
        print(f"📊 變數儲存格準確率: {accuracy:.1f}%")
        
        return accuracy > 80  # 要求80%以上準確率
    
    return False

def main():
    """主函數"""
    print("🚀 簡化版變數儲存格修復系統")
    print("=" * 60)
    print("目標：修復現有快照檔案中的空白變數儲存格")
    print()
    
    # 測試有營造資料的日期
    test_dates = ["2024-02-01", "2024-02-08", "2024-02-15", "2024-02-22", "2024-02-29"]
    
    success_count = 0
    for date_str in test_dates:
        success = process_date(date_str)
        if success:
            success_count += 1
    
    print(f"\n🎉 變數儲存格修復完成!")
    print(f"📊 成功處理: {success_count}/{len(test_dates)} 個日期")
    print(f"📈 成功率: {success_count/len(test_dates)*100:.1f}%")
    
    if success_count >= len(test_dates) * 0.6:
        print("✅ 變數儲存格修復基本成功")
        print("🎯 下一步可以進行整月批量處理")
    else:
        print("⚠️ 需要進一步調整映射關係和計算邏輯")

if __name__ == "__main__":
    main()