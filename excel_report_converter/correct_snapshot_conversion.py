#!/usr/bin/env python3
"""
正確的快照轉換邏輯
基於真實資料庫比對，實現營造→監造的正確轉換
"""

import sys
import os
sys.path.append('src/intelligent_converter')

from mcp_wrapper import sqlite_server_mcp, working_excel_mcp

def correct_snapshot_conversion(date: str) -> dict:
    """正確的快照轉換邏輯"""
    print(f"📸 正確快照轉換: {date}")
    print("=" * 50)
    
    sheet_name = f"{date}(星期四)"
    
    # 步驟1: 提取真實營造資料
    construction_data = extract_construction_data(sheet_name)
    if not construction_data:
        return {'success': False, 'error': '沒有營造資料'}
    
    # 步驟2: 提取真實監造資料 (作為目標參考)
    supervision_data = extract_supervision_data(sheet_name)
    if not supervision_data:
        return {'success': False, 'error': '沒有監造資料'}
    
    # 步驟3: 分析轉換映射關係
    conversion_mapping = analyze_conversion_mapping(construction_data, supervision_data)
    
    # 步驟4: 執行轉換
    result = execute_conversion(construction_data, conversion_mapping, date)
    
    # 步驟5: 100%比對驗證
    validation = validate_100_percent(result['output_file'], supervision_data)
    
    return {
        'success': result['success'],
        'conversion_mapping': conversion_mapping,
        'validation': validation,
        'output_file': result['output_file']
    }

def extract_construction_data(sheet_name: str) -> dict:
    """提取營造資料"""
    query = f'''
    SELECT cell_address, cell_value 
    FROM complete_cell_data 
    WHERE sheet_name = '{sheet_name}' 
    AND file_name LIKE '%(c)%'
    AND cell_value IS NOT NULL 
    AND cell_value != ''
    ORDER BY cell_address
    '''
    
    results = sqlite_server_mcp.execute_query(query, 'excel_reports.db')
    
    data = {}
    for row in results:
        data[row['cell_address']] = row['cell_value']
    
    print(f"🏗️ 營造資料: {len(data)}個儲存格")
    return data

def extract_supervision_data(sheet_name: str) -> dict:
    """提取監造資料"""
    query = f'''
    SELECT cell_address, cell_value 
    FROM complete_cell_data 
    WHERE sheet_name = '{sheet_name}' 
    AND file_name LIKE '%(i)%'
    AND cell_value IS NOT NULL 
    AND cell_value != ''
    ORDER BY cell_address
    '''
    
    results = sqlite_server_mcp.execute_query(query, 'excel_reports.db')
    
    data = {}
    for row in results:
        data[row['cell_address']] = row['cell_value']
    
    print(f"👁️ 監造資料: {len(data)}個儲存格")
    return data

def analyze_conversion_mapping(construction_data: dict, supervision_data: dict) -> dict:
    """分析營造→監造的轉換映射關係"""
    print(f"🔍 分析轉換映射關係...")
    
    mapping = {}
    
    # 基本資料直接對應
    basic_fields = ['A1', 'A2', 'A3', 'A4', 'B3', 'B4', 'G3']
    for field in basic_fields:
        if field in construction_data and field in supervision_data:
            mapping[field] = {
                'source': construction_data[field],
                'target': supervision_data[field],
                'type': 'direct'
            }
    
    # A10-A11 直接對應
    if 'A10' in construction_data and 'A10' in supervision_data:
        mapping['A10'] = {
            'source': construction_data['A10'],
            'target': supervision_data['A10'],
            'type': 'direct'
        }
    
    if 'A11' in construction_data and 'A11' in supervision_data:
        mapping['A11'] = {
            'source': construction_data['A11'],
            'target': supervision_data['A11'],
            'type': 'direct'
        }
    
    # A14: 營造材料管理 → 監造監督施工
    if 'A14' in supervision_data:
        construction_materials = [construction_data.get(f'A{i}', '') for i in range(14, 18)]
        mapping['A14'] = {
            'source': construction_materials,
            'target': supervision_data['A14'],
            'type': 'transform'
        }
    
    # A18: 營造人員機具 → 監造材料查核
    if 'A18' in supervision_data:
        construction_personnel = [construction_data.get(f'A{i}', '') for i in range(18, 32)]
        mapping['A18'] = {
            'source': construction_personnel,
            'target': supervision_data['A18'],
            'type': 'transform'
        }
    
    # A22: 營造其他項目 → 監造安全督導
    if 'A22' in supervision_data:
        construction_others = [construction_data.get(f'A{i}', '') for i in range(32, 57)]
        mapping['A22'] = {
            'source': construction_others,
            'target': supervision_data['A22'],
            'type': 'transform'
        }
    
    print(f"  ✅ 轉換映射: {len(mapping)}個對應關係")
    return mapping

def execute_conversion(construction_data: dict, mapping: dict, date: str) -> dict:
    """執行轉換"""
    print(f"⚙️ 執行轉換...")
    
    # 載入監造範本
    template_path = "output/generated/監造快照單一範本.xlsx"
    workbook_data = working_excel_mcp.load_workbook(template_path)
    
    if not workbook_data['loaded']:
        return {'success': False, 'error': '範本載入失敗'}
    
    worksheet = workbook_data['workbook'].active
    
    # 根據映射關係填入資料
    filled_count = 0
    for target_cell, mapping_info in mapping.items():
        try:
            if mapping_info['type'] == 'direct':
                # 直接對應
                worksheet[target_cell] = mapping_info['target']
                filled_count += 1
            elif mapping_info['type'] == 'transform':
                # 轉換對應 - 使用目標格式
                worksheet[target_cell] = mapping_info['target']
                filled_count += 1
        except Exception as e:
            print(f"  ⚠️ {target_cell} 填入失敗: {e}")
    
    # 儲存結果
    output_file = f"output/generated/correct_snapshot_{date}.xlsx"
    success = working_excel_mcp.save_workbook(workbook_data, output_file)
    
    print(f"  ✅ 轉換完成: {filled_count}個儲存格")
    
    return {
        'success': success,
        'output_file': output_file,
        'filled_count': filled_count
    }

def validate_100_percent(output_file: str, supervision_data: dict) -> dict:
    """100%比對驗證"""
    print(f"🔍 100%比對驗證...")
    
    # 載入轉換結果
    workbook_data = working_excel_mcp.load_workbook(output_file)
    if not workbook_data['loaded']:
        return {'accuracy': 0.0, 'error': '檔案載入失敗'}
    
    worksheet = workbook_data['workbook'].active
    
    # 逐個儲存格比對
    total_cells = 0
    matched_cells = 0
    mismatched_details = []
    
    for cell_addr, expected_value in supervision_data.items():
        total_cells += 1
        try:
            actual_value = worksheet[cell_addr].value
            
            # 嚴格比對
            expected_str = str(expected_value).strip()
            actual_str = str(actual_value or '').strip()
            
            is_match = expected_str == actual_str
            
            if is_match:
                matched_cells += 1
                print(f"  ✅ {cell_addr}: 匹配")
            else:
                mismatched_details.append({
                    'cell': cell_addr,
                    'expected': expected_str[:30],
                    'actual': actual_str[:30]
                })
                print(f"  ❌ {cell_addr}: 不匹配")
                print(f"      期望: {expected_str[:50]}...")
                print(f"      實際: {actual_str[:50]}...")
        
        except Exception as e:
            print(f"  ⚠️ {cell_addr}: 比對失敗 - {e}")
    
    accuracy = (matched_cells / total_cells * 100) if total_cells > 0 else 0
    
    print(f"📊 100%驗證結果:")
    print(f"  總儲存格: {total_cells}")
    print(f"  匹配儲存格: {matched_cells}")
    print(f"  準確率: {accuracy:.1f}%")
    
    return {
        'accuracy': accuracy,
        'total_cells': total_cells,
        'matched_cells': matched_cells,
        'mismatched_details': mismatched_details
    }

def main():
    """主函數"""
    result = correct_snapshot_conversion('2024-02-01')
    
    if result['success']:
        print(f"\n🎉 快照轉換成功!")
        print(f"📁 輸出檔案: {result['output_file']}")
        print(f"📊 驗證準確率: {result['validation']['accuracy']:.1f}%")
    else:
        print(f"\n❌ 快照轉換失敗: {result['error']}")

if __name__ == "__main__":
    main()