#!/usr/bin/env python3
"""
執行範本定義建立並顯示結果
"""

import sys
sys.path.append('src/intelligent_converter')

from mcp_wrapper import sqlite_server_mcp

def run_template_creation():
    """執行範本定義建立"""
    print("🚀 執行範本定義建立...")
    
    # 執行建立範本定義的程式
    exec(open('create_template_definitions_in_database.py').read())
    
    print("\n🔍 檢查建立結果...")
    
    # 檢查新建立的表格
    tables_query = 'SELECT name FROM sqlite_master WHERE type="table"'
    tables = sqlite_server_mcp.execute_query(tables_query, 'excel_reports.db')
    
    new_tables = []
    for table in tables:
        table_name = table['name']
        if any(keyword in table_name for keyword in ['template_definitions', 'variable_cells', 'conversion_mappings', 'template_validation_rules']):
            new_tables.append(table_name)
    
    print(f"📊 新建立的範本表格: {len(new_tables)} 個")
    for table in new_tables:
        # 檢查資料數量
        count_query = f'SELECT COUNT(*) as count FROM {table}'
        result = sqlite_server_mcp.execute_query(count_query, 'excel_reports.db')
        count = result[0]['count'] if result else 0
        print(f"  ✅ {table}: {count} 筆資料")
    
    # 顯示範本定義內容
    if 'template_definitions' in new_tables:
        print("\n📋 範本定義內容:")
        template_query = 'SELECT * FROM template_definitions'
        templates = sqlite_server_mcp.execute_query(template_query, 'excel_reports.db')
        for template in templates:
            print(f"  {template['template_type']}: {template['cell_range']} - {template['description']}")
    
    # 顯示可變動儲存格
    if 'variable_cells' in new_tables:
        print("\n📊 可變動儲存格:")
        variable_query = 'SELECT * FROM variable_cells ORDER BY priority'
        variables = sqlite_server_mcp.execute_query(variable_query, 'excel_reports.db')
        for variable in variables:
            print(f"  {variable['cell_address']}: {variable['field_name']} ({variable['transformation_rule']})")
    
    # 顯示轉換映射
    if 'conversion_mappings' in new_tables:
        print("\n🔄 轉換映射:")
        mapping_query = 'SELECT * FROM conversion_mappings ORDER BY priority'
        mappings = sqlite_server_mcp.execute_query(mapping_query, 'excel_reports.db')
        for mapping in mappings:
            print(f"  {mapping['mapping_name']}: {mapping['conversion_type']}")
            print(f"    {mapping['source_field']} → {mapping['target_field']}")

if __name__ == "__main__":
    run_template_creation()