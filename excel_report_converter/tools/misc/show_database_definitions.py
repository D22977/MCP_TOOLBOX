#!/usr/bin/env python3
"""
顯示資料庫中的完整範本定義
"""

import sys
sys.path.append('src/intelligent_converter')

from mcp_wrapper import sqlite_server_mcp

def show_complete_definitions():
    """顯示完整的資料庫範本定義"""
    print("📊 資料庫範本定義系統 - 完整內容")
    print("=" * 80)
    
    database_path = "excel_reports.db"
    
    # 1. 範本定義
    print("📋 1. 範本定義 (template_definitions)")
    print("-" * 50)
    template_query = "SELECT * FROM template_definitions ORDER BY template_type, id"
    templates = sqlite_server_mcp.execute_query(template_query, database_path)
    
    for template in templates:
        print(f"🔸 {template['template_type'].upper()} 範本:")
        print(f"   儲存格範圍: {template['cell_range']}")
        print(f"   合併類型: {template['merge_type']}")
        print(f"   內容類型: {template['content_type']}")
        print(f"   說明: {template['description']}")
        print()
    
    # 2. 可變動儲存格
    print("📊 2. 可變動儲存格 (variable_cells)")
    print("-" * 50)
    variable_query = "SELECT * FROM variable_cells ORDER BY priority"
    variables = sqlite_server_mcp.execute_query(variable_query, database_path)
    
    for variable in variables:
        print(f"🔸 {variable['cell_address']} ({variable['cell_type']}):")
        print(f"   欄位名稱: {variable['field_name']}")
        print(f"   來源模式: {variable['source_pattern']}")
        print(f"   目標模式: {variable['target_pattern']}")
        print(f"   轉換規則: {variable['transformation_rule']}")
        print(f"   優先級: {variable['priority']}")
        print()
    
    # 3. 轉換映射
    print("🔄 3. 轉換映射 (conversion_mappings)")
    print("-" * 50)
    mapping_query = "SELECT * FROM conversion_mappings ORDER BY priority"
    mappings = sqlite_server_mcp.execute_query(mapping_query, database_path)
    
    for mapping in mappings:
        print(f"🔸 {mapping['mapping_name']} ({mapping['conversion_type']}):")
        print(f"   來源欄位: {mapping['source_field']}")
        print(f"   目標欄位: {mapping['target_field']}")
        print(f"   轉換規則: {mapping['conversion_rule']}")
        print(f"   範例來源: {mapping['example_source']}")
        print(f"   範例目標: {mapping['example_target']}")
        print(f"   優先級: {mapping['priority']}")
        print()
    
    # 4. 統計摘要
    print("📈 4. 統計摘要")
    print("-" * 50)
    
    # 範本類型統計
    template_stats_query = """
    SELECT template_type, COUNT(*) as count 
    FROM template_definitions 
    GROUP BY template_type
    """
    template_stats = sqlite_server_mcp.execute_query(template_stats_query, database_path)
    print("範本類型統計:")
    for stat in template_stats:
        print(f"  {stat['template_type']}: {stat['count']} 個定義")
    
    # 儲存格類型統計
    cell_stats_query = """
    SELECT cell_type, COUNT(*) as count 
    FROM variable_cells 
    GROUP BY cell_type
    """
    cell_stats = sqlite_server_mcp.execute_query(cell_stats_query, database_path)
    print("\n儲存格類型統計:")
    for stat in cell_stats:
        print(f"  {stat['cell_type']}: {stat['count']} 個儲存格")
    
    # 轉換類型統計
    conversion_stats_query = """
    SELECT conversion_type, COUNT(*) as count 
    FROM conversion_mappings 
    GROUP BY conversion_type
    """
    conversion_stats = sqlite_server_mcp.execute_query(conversion_stats_query, database_path)
    print("\n轉換類型統計:")
    for stat in conversion_stats:
        print(f"  {stat['conversion_type']}: {stat['count']} 個映射")
    
    print("\n" + "=" * 80)
    print("🎯 下一個AI使用指南:")
    print("1. 讀取範本定義: SELECT * FROM template_definitions WHERE template_type = ?")
    print("2. 讀取可變動儲存格: SELECT * FROM variable_cells ORDER BY priority")
    print("3. 讀取轉換映射: SELECT * FROM conversion_mappings WHERE conversion_type = ?")
    print("4. 所有邏輯都基於資料庫，不需要硬編碼！")

if __name__ == "__main__":
    show_complete_definitions()