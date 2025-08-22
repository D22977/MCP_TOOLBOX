#!/usr/bin/env python3
"""
修正並執行現有的驗證系統
"""

import sys
sys.path.append('src/intelligent_converter')

from mcp_wrapper import sqlite_server_mcp, working_excel_mcp, data_analyzer_mcp

def analyze_2024_02_01_data():
    """分析2024-02-01的真實資料"""
    print("🔍 分析2024-02-01的真實資料...")
    
    database_path = "excel_reports.db"
    
    # 先查詢正確的工作表名稱
    sheet_query = """
    SELECT DISTINCT sheet_name 
    FROM complete_cell_data 
    WHERE sheet_name LIKE '2024-02-01%'
    ORDER BY sheet_name
    """
    
    sheets = sqlite_server_mcp.execute_query(sheet_query, database_path)
    print(f"📋 找到的工作表:")
    for sheet in sheets:
        print(f"  - {sheet['sheet_name']}")
    
    if not sheets:
        print("❌ 沒有找到2024-02-01的資料")
        return
    
    # 使用第一個找到的工作表名稱
    correct_sheet_name = sheets[0]['sheet_name']
    print(f"✅ 使用工作表: {correct_sheet_name}")
    
    # 查詢營造資料
    construction_query = """
    SELECT cell_address, cell_value 
    FROM complete_cell_data 
    WHERE sheet_name = ? 
    AND file_name LIKE '%(c)%'
    AND cell_value IS NOT NULL 
    AND cell_value != ''
    ORDER BY cell_address
    """
    
    construction_data = sqlite_server_mcp.execute_query(construction_query, database_path, (correct_sheet_name,))
    print(f"📊 營造資料: {len(construction_data)} 個儲存格")
    
    # 分析A10+資料
    a10_plus_data = []
    for row in construction_data:
        cell_addr = row['cell_address']
        if cell_addr.startswith('A') and cell_addr[1:].isdigit():
            row_num = int(cell_addr[1:])
            if row_num >= 10:
                a10_plus_data.append({
                    'cell': cell_addr,
                    'value': row['cell_value'],
                    'length': len(str(row['cell_value']))
                })
    
    print(f"📋 A10+資料分析:")
    print(f"  項目數量: {len(a10_plus_data)}")
    if a10_plus_data:
        total_length = sum(item['length'] for item in a10_plus_data)
        avg_length = total_length / len(a10_plus_data)
        print(f"  平均長度: {avg_length:.1f} 字")
        print(f"  總長度: {total_length} 字")
        
        # 顯示前10個A10+項目
        print(f"  前10個A10+項目:")
        for item in a10_plus_data[:10]:
            value_preview = str(item['value'])[:30]
            print(f"    {item['cell']}: {value_preview}... ({item['length']}字)")
        
        # 快照判定
        is_snapshot = len(a10_plus_data) > 33 and avg_length > 35
        print(f"  🎯 快照判定: {'是快照' if is_snapshot else '不是快照'}")
        print(f"     (標準: >33項且平均>35字)")
    
    # 查詢監造資料進行比對
    supervision_query = """
    SELECT cell_address, cell_value 
    FROM complete_cell_data 
    WHERE sheet_name = ? 
    AND file_name LIKE '%(i)%'
    AND cell_value IS NOT NULL 
    AND cell_value != ''
    ORDER BY cell_address
    """
    
    supervision_data = sqlite_server_mcp.execute_query(supervision_query, database_path, (correct_sheet_name,))
    print(f"👁️ 監造資料: {len(supervision_data)} 個儲存格")
    
    if supervision_data:
        print(f"📋 監造資料前10個儲存格:")
        for row in supervision_data[:10]:
            value_preview = str(row['cell_value'])[:30]
            print(f"  {row['cell_address']}: {value_preview}...")

def run_existing_validation_system():
    """執行現有的驗證系統"""
    print(f"\n🚀 執行現有的完整驗證系統...")
    
    try:
        # 導入現有的驗證系統
        from complete_validation_system import CompleteValidationSystem
        
        # 創建驗證系統實例
        validator = CompleteValidationSystem()
        
        # 執行驗證 (只測試2024-02-01)
        print(f"📅 測試單日驗證: 2024-02-01")
        
        # 手動測試2024-02-01
        test_date = {
            'date': '2024-02-01',
            'sheet_name': '2024-02-01(星期四)',  # 修正工作表名稱
            'day': 1,
            'weekday': '星期四'
        }
        
        # 讀取營造資料
        construction_data = validator._read_construction_data(test_date['sheet_name'])
        if construction_data:
            print(f"✅ 成功讀取營造資料: {len(construction_data)} 個儲存格")
            
            # 判斷範本類型
            is_snapshot = validator._determine_template_type(construction_data, test_date['date'])
            template_type = 'snapshot' if is_snapshot else 'normal'
            print(f"📋 範本類型判定: {template_type}")
            
            # 執行轉換
            conversion_result = validator._convert_using_database_template(
                construction_data, template_type, test_date
            )
            
            if conversion_result['success']:
                print(f"✅ 轉換成功: {conversion_result['output_file']}")
                
                # 執行驗證
                validation_score = validator._validate_against_real_data(
                    conversion_result['output_file'], test_date['sheet_name']
                )
                print(f"🎯 驗證分數: {validation_score:.1f}%")
            else:
                print(f"❌ 轉換失敗: {conversion_result.get('error', '未知錯誤')}")
        else:
            print(f"❌ 無法讀取營造資料")
            
    except Exception as e:
        print(f"❌ 執行驗證系統失敗: {e}")
        import traceback
        traceback.print_exc()

def main():
    """主函數"""
    print("🎯 修正並執行現有驗證系統")
    print("=" * 60)
    
    # 分析2024-02-01資料
    analyze_2024_02_01_data()
    
    # 執行現有驗證系統
    run_existing_validation_system()
    
    print(f"\n🎉 驗證完成！")
    print(f"📁 檢查輸出檔案: output/validation_results/")

if __name__ == "__main__":
    main()