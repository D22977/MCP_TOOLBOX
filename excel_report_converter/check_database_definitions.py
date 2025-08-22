#!/usr/bin/env python3
"""
檢查資料庫範本定義是否建立成功
"""

import sys
import os
from pathlib import Path

# Ensure imports work regardless of CWD
PROJECT_ROOT = Path(__file__).resolve().parents[1]  # excel_report_converter
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / 'src' / 'intelligent_converter'))

from src.config.constants import DB_PATH
from mcp_wrapper import sqlite_server_mcp

def check_database_definitions():
    """檢查資料庫範本定義"""
    print("🔍 檢查資料庫範本定義...")
    
    database_path = DB_PATH
    
    # 檢查表格是否建立成功
    tables_query = "SELECT name FROM sqlite_master WHERE type='table'"
    tables = sqlite_server_mcp.execute_query(tables_query, database_path)
    
    print("📊 所有資料庫表格:")
    template_tables = []
    for table in tables:
        table_name = table['name']
        if any(keyword in table_name for keyword in ['template', 'conversion', 'variable', 'validation']):
            template_tables.append(table_name)
            
            print(f"  ✅ {table_name}")
        else:
            print(f"  - {table_name}")
    
    print(f"\n🎯 範本相關表格數量: {len(template_tables)}")
    


    
    # 檢查各表格的資料數量
    for table_name in template_tables:
        try:
            count_query = f"SELECT COUNT(*) as count FROM {table_name}"
            result = sqlite_server_mcp.execute_query(count_query, database_path)
            count = result[0]['count'] if result else 0
            print(f"  📊 {table_name}: {count} 筆資料")
        except Exception as e:
            print(f"  ❌ {table_name}: 查詢失敗 - {e}")
    
    # 顯示範本定義詳細內容
    if 'template_definitions' in template_tables:
        print("\n📋 範本定義詳細內容:")
        template_query = "SELECT * FROM template_definitions"
        templates = sqlite_server_mcp.execute_query(template_query, database_path)
        for template in templates:
            print(f"  {template['template_type']}: {template['cell_range']} ({template['merge_type']}) - {template['description']}")
    
    # 顯示轉換映射詳細內容
    if 'conversion_mappings' in template_tables:
        print("\n🔄 轉換映射詳細內容:")
        mapping_query = "SELECT * FROM conversion_mappings LIMIT 5"
        mappings = sqlite_server_mcp.execute_query(mapping_query, database_path)
        for mapping in mappings:
            print(f"  {mapping['mapping_name']}: {mapping['source_field']} → {mapping['target_field']}")
    
    # 顯示可變動儲存格
    if 'variable_cells' in template_tables:
        print("\n📊 可變動儲存格:")
        variable_query = "SELECT * FROM variable_cells LIMIT 5"
        variables = sqlite_server_mcp.execute_query(variable_query, database_path)
        for variable in variables:
            print(f"  {variable['cell_address']}: {variable['field_name']} ({variable['transformation_rule']})")

if __name__ == "__main__":
    check_database_definitions()
