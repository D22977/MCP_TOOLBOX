#!/usr/bin/env python3
"""
顯示資料庫中的完整範本定義
"""

import sys
import os
sys.path.append('src/intelligent_converter')

# 設定環境變數以支援 UTF-8 編碼
os.environ['PYTHONIOENCODING'] = 'utf-8'

try:
    from mcp_wrapper import sqlite_server_mcp
except ImportError as e:
    print(f"Import error: {e}")
    # Fallback to direct import if needed
    sys.path.append('.')
    try:
        from src.intelligent_converter.mcp_wrapper import sqlite_server_mcp
    except ImportError:
        print("Failed to import mcp_wrapper. Please check your Python path.")
        exit(1)

def show_complete_definitions():
    """顯示完整的資料庫範本定義"""
    print("=" * 80)
    print("Database Template Definition System - Complete Content")
    print("=" * 80)
    
    database_path = "excel_reports.db"
    
    # 1. 範本定義
    print()
    print("1. Template Definitions (template_definitions)")
    print("-" * 50)
    template_query = "SELECT * FROM template_definitions ORDER BY template_type, id"
    templates = sqlite_server_mcp.execute_query(template_query, database_path)
    
    for template in templates:
        print(f"Template Type: {template['template_type'].upper()}")
        print(f"  Cell Range: {template['cell_range']}")
        print(f"  Merge Type: {template['merge_type']}")
        print(f"  Content Type: {template['content_type']}")
        print(f"  Description: {template['description']}")
        print()

    # 2. 可變動儲存格
    print("2. Variable Cells (variable_cells)")
    print("-" * 50)
    variable_query = "SELECT * FROM variable_cells ORDER BY priority"
    variables = sqlite_server_mcp.execute_query(variable_query, database_path)
    
    for variable in variables:
        print(f"Cell Address: {variable['cell_address']} ({variable['cell_type']})")
        print(f"  Field Name: {variable['field_name']}")
        print(f"  Source Pattern: {variable['source_pattern']}")
        print(f"  Target Pattern: {variable['target_pattern']}")
        print(f"  Transformation Rule: {variable['transformation_rule']}")
        print(f"  Priority: {variable['priority']}")
        print()

    # 3. 轉換映射
    print("3. Conversion Mappings (conversion_mappings)")
    print("-" * 50)
    mapping_query = "SELECT * FROM conversion_mappings ORDER BY priority"
    mappings = sqlite_server_mcp.execute_query(mapping_query, database_path)
    
    for mapping in mappings:
        print(f"Mapping Name: {mapping['mapping_name']} ({mapping['conversion_type']})")
        print(f"  Source Field: {mapping['source_field']}")
        print(f"  Target Field: {mapping['target_field']}")
        print(f"  Conversion Rule: {mapping['conversion_rule']}")
        print(f"  Example Source: {mapping['example_source']}")
        print(f"  Example Target: {mapping['example_target']}")
        print(f"  Priority: {mapping['priority']}")
        print()

    # 4. 統計摘要
    print("4. Statistics Summary")
    print("-" * 50)
    
    # 範本類型統計
    template_stats_query = """
    SELECT template_type, COUNT(*) as count 
    FROM template_definitions 
    GROUP BY template_type
    """
    template_stats = sqlite_server_mcp.execute_query(template_stats_query, database_path)
    print("Template Type Statistics:")
    for stat in template_stats:
        print(f"  {stat['template_type']}: {stat['count']} definitions")
    
    # 儲存格類型統計
    cell_stats_query = """
    SELECT cell_type, COUNT(*) as count 
    FROM variable_cells 
    GROUP BY cell_type
    """
    cell_stats = sqlite_server_mcp.execute_query(cell_stats_query, database_path)
    print("\nCell Type Statistics:")
    for stat in cell_stats:
        print(f"  {stat['cell_type']}: {stat['count']} cells")
    
    # 轉換類型統計
    conversion_stats_query = """
    SELECT conversion_type, COUNT(*) as count 
    FROM conversion_mappings 
    GROUP BY conversion_type
    """
    conversion_stats = sqlite_server_mcp.execute_query(conversion_stats_query, database_path)
    print("\nConversion Type Statistics:")
    for stat in conversion_stats:
        print(f"  {stat['conversion_type']}: {stat['count']} mappings")
    
    print("\n" + "=" * 80)
    print("Next AI User Guide:")
    print("1. Read template definitions: SELECT * FROM template_definitions WHERE template_type = ?")
    print("2. Read variable cells: SELECT * FROM variable_cells ORDER BY priority")
    print("3. Read conversion mappings: SELECT * FROM conversion_mappings WHERE conversion_type = ?")
    print("4. All logic is based on the database, no hardcoding needed!")

if __name__ == "__main__":
    # 設定 stdout 編碼為 UTF-8
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    show_complete_definitions()