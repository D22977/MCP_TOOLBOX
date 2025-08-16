#!/usr/bin/env python3
"""
分析變數資料格映射關係
查詢2024-02-01的空白變數資料格，反向查詢真實資料找出對應關係
"""

import sys
sys.path.append('src/intelligent_converter')

from mcp_wrapper import sqlite_server_mcp, working_excel_mcp

def analyze_variable_cells_mapping():
    """分析變數資料格映射關係"""
    print("🔍 分析變數資料格映射關係")
    print("=" * 60)
    
    database_path = "excel_reports.db"
    sheet_name = "2024-02-01(星期四)"
    
    # 步驟1: 查詢生成檔案中的空白變數資料格
    print("📊 步驟1: 分析生成檔案中的空白變數資料格...")
    generated_file = "output/generated/correct_snapshot_2024-02-01.xlsx"
    
    empty_cells = find_empty_variable_cells(generated_file)
    print(f"  發現 {len(empty_cells)} 個空白變數資料格:")
    for cell in empty_cells:
        print(f"    - {cell}")
    
    # 步驟2: 反向查詢真實監造資料中這些儲存格的值
    print(f"\n📋 步驟2: 反向查詢真實監造資料...")
    real_supervision_data = query_real_supervision_data(sheet_name, empty_cells, database_path)
    
    # 步驟3: 分析營造資料中可能的來源
    print(f"\n🏗️ 步驟3: 分析營造資料中的可能來源...")
    construction_data = query_construction_data(sheet_name, database_path)
    
    # 步驟4: 建立映射關係
    print(f"\n🔗 步驟4: 建立變數資料格映射關係...")
    mappings = create_variable_mappings(empty_cells, real_supervision_data, construction_data)
    
    # 步驟5: 分析工期和契約相關資料
    print(f"\n📅 步驟5: 分析工期和契約相關資料...")
    contract_analysis = analyze_contract_and_schedule_data(construction_data, real_supervision_data)
    
    # 步驟6: 建立完整的資料表映射關係
    print(f"\n🗄️ 步驟6: 建立完整的資料表映射關係...")
    create_complete_mapping_table(mappings, contract_analysis, database_path)
    
    return mappings, contract_analysis

def find_empty_variable_cells(generated_file: str) -> list:
    """找出生成檔案中的空白變數資料格"""
    print(f"  🔍 分析檔案: {generated_file}")
    
    # 載入生成的檔案
    workbook_data = working_excel_mcp.load_workbook(generated_file)
    if not workbook_data['loaded']:
        print(f"  ❌ 無法載入檔案")
        return []
    
    worksheet = workbook_data['workbook'].active
    
    # 檢查常見的變數資料格
    variable_cells_to_check = [
        'B5', 'B6', 'B7', 'C5', 'C6', 'C7', 'D5', 'D6', 'D7',
        'E5', 'E6', 'E7', 'F5', 'F6', 'F7', 'G5', 'G6', 'G7',
        'H5', 'H6', 'H7', 'I5', 'I6', 'I7', 'J5', 'J6', 'J7',
        'E10', 'F10', 'G10', 'H10', 'I10', 'J10'
    ]
    
    empty_cells = []
    for cell_addr in variable_cells_to_check:
        try:
            cell_value = worksheet[cell_addr].value
            if cell_value is None or str(cell_value).strip() == '':
                empty_cells.append(cell_addr)
                print(f"    空白: {cell_addr}")
            else:
                print(f"    有值: {cell_addr} = {str(cell_value)[:30]}...")
        except Exception as e:
            print(f"    錯誤: {cell_addr} - {e}")
    
    return empty_cells

def query_real_supervision_data(sheet_name: str, empty_cells: list, database_path: str) -> dict:
    """查詢真實監造資料中這些儲存格的值"""
    print(f"  🔍 查詢真實監造資料...")
    
    # 查詢這些空白儲存格在真實監造資料中的值
    placeholders = ','.join(['?' for _ in empty_cells])
    query = f"""
    SELECT cell_address, cell_value 
    FROM complete_cell_data 
    WHERE sheet_name = ? 
    AND file_name LIKE '%(i)%'
    AND cell_address IN ({placeholders})
    AND cell_value IS NOT NULL 
    AND cell_value != ''
    ORDER BY cell_address
    """
    
    params = (sheet_name,) + tuple(empty_cells)
    results = sqlite_server_mcp.execute_query(query, database_path, params)
    
    real_data = {}
    for row in results:
        real_data[row['cell_address']] = row['cell_value']
        print(f"    真實值: {row['cell_address']} = {str(row['cell_value'])[:50]}...")
    
    print(f"  📊 找到 {len(real_data)} 個有值的變數資料格")
    return real_data

def query_construction_data(sheet_name: str, database_path: str) -> dict:
    """查詢營造資料"""
    print(f"  🔍 查詢營造資料...")
    
    query = """
    SELECT cell_address, cell_value 
    FROM complete_cell_data 
    WHERE sheet_name = ? 
    AND file_name LIKE '%(c)%'
    AND cell_value IS NOT NULL 
    AND cell_value != ''
    ORDER BY cell_address
    """
    
    results = sqlite_server_mcp.execute_query(query, database_path, (sheet_name,))
    
    construction_data = {}
    for row in results:
        construction_data[row['cell_address']] = row['cell_value']
    
    print(f"  📊 營造資料: {len(construction_data)} 個儲存格")
    return construction_data

def create_variable_mappings(empty_cells: list, real_supervision_data: dict, construction_data: dict) -> dict:
    """建立變數資料格映射關係"""
    print(f"  🔗 建立映射關係...")
    
    mappings = {}
    
    for cell_addr in empty_cells:
        if cell_addr in real_supervision_data:
            real_value = real_supervision_data[cell_addr]
            
            # 嘗試在營造資料中找到相似的值
            possible_sources = []
            
            # 精確匹配
            for c_addr, c_value in construction_data.items():
                if str(c_value).strip() == str(real_value).strip():
                    possible_sources.append({
                        'source_cell': c_addr,
                        'match_type': 'exact',
                        'confidence': 1.0
                    })
            
            # 如果沒有精確匹配，嘗試部分匹配
            if not possible_sources:
                for c_addr, c_value in construction_data.items():
                    if len(str(real_value)) > 5 and str(real_value) in str(c_value):
                        possible_sources.append({
                            'source_cell': c_addr,
                            'match_type': 'partial',
                            'confidence': 0.8
                        })
            
            # 如果還是沒有，可能是計算欄位
            if not possible_sources:
                possible_sources.append({
                    'source_cell': 'calculated',
                    'match_type': 'calculated',
                    'confidence': 0.5
                })
            
            mappings[cell_addr] = {
                'target_value': real_value,
                'possible_sources': possible_sources,
                'mapping_type': determine_mapping_type(cell_addr, real_value)
            }
            
            print(f"    {cell_addr}: {len(possible_sources)} 個可能來源")
    
    return mappings

def determine_mapping_type(cell_addr: str, value) -> str:
    """判斷映射類型"""
    value_str = str(value)
    
    # 數字類型判斷
    if value_str.replace(',', '').replace('.', '').isdigit():
        if '.' in value_str:
            return 'decimal'  # 小數
        else:
            return 'integer'  # 整數
    
    # 日期類型判斷
    if '年' in value_str and '月' in value_str and '日' in value_str:
        return 'date'
    
    # 百分比判斷
    if '%' in value_str or ('0.' in value_str and len(value_str) < 10):
        return 'percentage'
    
    # 金額判斷
    if '元' in value_str or len(value_str) > 8 and value_str.isdigit():
        return 'currency'
    
    return 'text'

def analyze_contract_and_schedule_data(construction_data: dict, supervision_data: dict) -> dict:
    """分析工期和契約相關資料"""
    print(f"  📅 分析工期和契約資料...")
    
    contract_info = {
        'contract_amount': None,
        'contract_start_date': None,
        'contract_end_date': None,
        'current_progress': None,
        'days_elapsed': None,
        'days_remaining': None,
        'schedule_impact': None
    }
    
    # 在營造和監造資料中尋找契約相關資訊
    all_data = {**construction_data, **supervision_data}
    
    for cell_addr, value in all_data.items():
        value_str = str(value)
        
        # 契約金額
        if '元' in value_str or (len(value_str) > 8 and value_str.replace(',', '').isdigit()):
            if not contract_info['contract_amount'] or len(value_str) > len(str(contract_info['contract_amount'])):
                contract_info['contract_amount'] = {
                    'value': value,
                    'cell': cell_addr,
                    'type': 'currency'
                }
        
        # 日期資訊
        if '年' in value_str and '月' in value_str and '日' in value_str:
            if '開工' in value_str or '起始' in value_str:
                contract_info['contract_start_date'] = {
                    'value': value,
                    'cell': cell_addr,
                    'type': 'start_date'
                }
            elif '完工' in value_str or '結束' in value_str or '到期' in value_str:
                contract_info['contract_end_date'] = {
                    'value': value,
                    'cell': cell_addr,
                    'type': 'end_date'
                }
        
        # 進度百分比
        if '%' in value_str or ('0.' in value_str and len(value_str) < 8):
            contract_info['current_progress'] = {
                'value': value,
                'cell': cell_addr,
                'type': 'percentage'
            }
        
        # 天數資訊
        if '天' in value_str and value_str.replace('天', '').strip().isdigit():
            days = int(value_str.replace('天', '').strip())
            if days > 300:  # 可能是總工期
                contract_info['total_days'] = {
                    'value': value,
                    'cell': cell_addr,
                    'type': 'total_days'
                }
            elif days < 300:  # 可能是已過天數或剩餘天數
                if not contract_info['days_elapsed']:
                    contract_info['days_elapsed'] = {
                        'value': value,
                        'cell': cell_addr,
                        'type': 'elapsed_days'
                    }
    
    # 顯示找到的契約資訊
    for key, info in contract_info.items():
        if info:
            print(f"    {key}: {info['cell']} = {info['value']}")
    
    return contract_info

def create_complete_mapping_table(mappings: dict, contract_analysis: dict, database_path: str):
    """建立完整的資料表映射關係"""
    print(f"  🗄️ 建立完整映射表...")
    
    # 建立 variable_cells_mapping 表格
    create_mapping_table_sql = """
    CREATE TABLE IF NOT EXISTS variable_cells_mapping (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        target_cell TEXT NOT NULL,
        target_value TEXT,
        source_cell TEXT,
        source_value TEXT,
        mapping_type TEXT,
        confidence REAL,
        data_type TEXT,
        calculation_rule TEXT,
        created_date TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    sqlite_server_mcp.execute_query(create_mapping_table_sql, database_path)
    print(f"    ✅ variable_cells_mapping 表格建立完成")
    
    # 插入映射資料
    insert_sql = """
    INSERT INTO variable_cells_mapping 
    (target_cell, target_value, source_cell, source_value, mapping_type, confidence, data_type)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    
    inserted_count = 0
    for target_cell, mapping_info in mappings.items():
        target_value = mapping_info['target_value']
        mapping_type = mapping_info['mapping_type']
        
        for source_info in mapping_info['possible_sources']:
            source_cell = source_info['source_cell']
            confidence = source_info['confidence']
            match_type = source_info['match_type']
            
            # 如果是計算欄位，source_value為空
            source_value = '' if source_cell == 'calculated' else 'from_construction_data'
            
            sqlite_server_mcp.execute_query(insert_sql, database_path, 
                (target_cell, str(target_value), source_cell, source_value, match_type, confidence, mapping_type))
            inserted_count += 1
    
    print(f"    ✅ 插入 {inserted_count} 個映射關係")
    
    # 插入契約和工期相關映射
    for contract_key, contract_info in contract_analysis.items():
        if contract_info:
            sqlite_server_mcp.execute_query(insert_sql, database_path,
                (contract_info['cell'], str(contract_info['value']), 'contract_data', 
                 str(contract_info['value']), 'contract', 1.0, contract_info['type']))
            inserted_count += 1
    
    print(f"    ✅ 總共插入 {inserted_count} 個映射關係")

def generate_february_reports():
    """生成2024年2月全部日報表"""
    print(f"\n🚀 生成2024年2月全部日報表...")
    
    database_path = "excel_reports.db"
    
    # 查詢2024年2月所有可用的日期
    dates_query = """
    SELECT DISTINCT sheet_name 
    FROM complete_cell_data 
    WHERE sheet_name LIKE '2024-02-%'
    AND file_name LIKE '%(c)%'
    ORDER BY sheet_name
    """
    
    available_dates = sqlite_server_mcp.execute_query(dates_query, database_path)
    print(f"  📅 找到 {len(available_dates)} 個可用日期")
    
    success_count = 0
    for date_row in available_dates:
        sheet_name = date_row['sheet_name']
        date_str = sheet_name.split('(')[0]  # 提取日期部分
        
        print(f"\n  📅 處理: {sheet_name}")
        
        try:
            # 使用現有的轉換系統
            from correct_snapshot_conversion import correct_snapshot_conversion
            
            result = correct_snapshot_conversion(date_str)
            
            if result['success']:
                print(f"    ✅ 轉換成功: {result['output_file']}")
                print(f"    📊 驗證準確率: {result['validation']['accuracy']:.1f}%")
                success_count += 1
            else:
                print(f"    ❌ 轉換失敗: {result.get('error', '未知錯誤')}")
                
        except Exception as e:
            print(f"    ❌ 處理失敗: {e}")
    
    print(f"\n📊 2024年2月報表生成完成:")
    print(f"  總日期: {len(available_dates)}")
    print(f"  成功生成: {success_count}")
    print(f"  成功率: {success_count/len(available_dates)*100:.1f}%")

def main():
    """主函數"""
    print("🎯 變數資料格映射關係分析")
    print("=" * 80)
    
    # 分析映射關係
    mappings, contract_analysis = analyze_variable_cells_mapping()
    
    # 生成2月份全部報表
    generate_february_reports()
    
    print(f"\n🎉 完整分析和生成完成！")
    print(f"✅ 變數資料格映射關係已建立")
    print(f"✅ 契約和工期資料已分析")
    print(f"✅ 2024年2月報表已生成")

if __name__ == "__main__":
    main()