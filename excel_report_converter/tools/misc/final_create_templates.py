#!/usr/bin/env python3
"""
最終版本：建立範本定義系統
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'intelligent_converter'))

from mcp_wrapper import sqlite_server_mcp

def create_template_system():
    """建立完整的範本定義系統"""
    print("🚀 建立完整的範本定義系統")
    print("=" * 60)
    
    database_path = "excel_reports.db"
    
    # 步驟1: 建立 template_definitions 表格
    print("📋 建立 template_definitions 表格...")
    create_template_sql = """
    CREATE TABLE IF NOT EXISTS template_definitions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        template_type TEXT NOT NULL,
        cell_range TEXT NOT NULL,
        merge_type TEXT NOT NULL,
        content_type TEXT NOT NULL,
        description TEXT,
        created_date TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    sqlite_server_mcp.execute_query(create_template_sql, database_path)
    print("✅ template_definitions 表格建立完成")
    
    # 步驟2: 插入快照範本定義
    print("\n📸 插入快照範本定義...")
    snapshot_definitions = [
        ('snapshot', 'A10:J10', 'single', 'dynamic', 'A10單獨儲存格，可動態插入到A無限'),
        ('snapshot', 'A11:J13', 'merged', 'dynamic', 'A11:J13合併儲存格，會因A10+插入而下位移'),
        ('snapshot', 'A14', 'single', 'title', 'A14固定標題列'),
    ]
    
    insert_sql = """
    INSERT INTO template_definitions (template_type, cell_range, merge_type, content_type, description)
    VALUES (?, ?, ?, ?, ?)
    """
    
    for definition in snapshot_definitions:
        sqlite_server_mcp.execute_query(insert_sql, database_path, definition)
        print(f"  ✅ {definition[0]} - {definition[1]}")
    
    # 步驟3: 插入普通範本定義
    print("\n📋 插入普通範本定義...")
    normal_definitions = [
        ('normal', 'A10:J12', 'merged', 'dynamic', 'A10:J12合併儲存格，彙總插入'),
        ('normal', 'A13', 'single', 'title', 'A13固定標題列'),
    ]
    
    for definition in normal_definitions:
        sqlite_server_mcp.execute_query(insert_sql, database_path, definition)
        print(f"  ✅ {definition[0]} - {definition[1]}")
    
    # 步驟4: 建立 variable_cells 表格
    print("\n📊 建立 variable_cells 表格...")
    create_variable_sql = """
    CREATE TABLE IF NOT EXISTS variable_cells (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cell_address TEXT NOT NULL,
        cell_type TEXT NOT NULL,
        field_name TEXT NOT NULL,
        source_pattern TEXT,
        target_pattern TEXT,
        transformation_rule TEXT,
        priority INTEGER DEFAULT 1,
        created_date TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    sqlite_server_mcp.execute_query(create_variable_sql, database_path)
    print("✅ variable_cells 表格建立完成")
    
    # 步驟5: 插入可變動儲存格定義
    print("\n📊 插入可變動儲存格定義...")
    variable_cells = [
        ('A1', 'basic', 'report_title', '建築物施工日誌', '公共工程監造報表', 'fixed_conversion', 1),
        ('A2', 'basic', 'project_name', 'construction_data[A2]', 'construction_data[A2]', 'direct_copy', 2),
        ('B4', 'basic', 'project_name_alt', 'construction_data[B4]', 'construction_data[B4]', 'direct_copy', 3),
        ('G3', 'basic', 'report_date', 'construction_data[G3]', 'construction_data[G3]', 'direct_copy', 4),
        ('A10', 'dynamic', 'construction_items', 'A10+資料', 'A10逐個插入', 'dynamic_insertion', 5),
        ('A11', 'dynamic', 'construction_content', 'A10+彙總', 'A11:J13合併區', 'aggregate_insertion', 6),
    ]
    
    variable_insert_sql = """
    INSERT INTO variable_cells (cell_address, cell_type, field_name, source_pattern, target_pattern, transformation_rule, priority)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    
    for variable in variable_cells:
        sqlite_server_mcp.execute_query(variable_insert_sql, database_path, variable)
        print(f"  ✅ {variable[0]} - {variable[2]}")
    
    # 步驟6: 建立 conversion_mappings 表格
    print("\n🔄 建立 conversion_mappings 表格...")
    create_mapping_sql = """
    CREATE TABLE IF NOT EXISTS conversion_mappings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        mapping_name TEXT NOT NULL,
        source_field TEXT NOT NULL,
        target_field TEXT NOT NULL,
        conversion_type TEXT NOT NULL,
        conversion_rule TEXT,
        example_source TEXT,
        example_target TEXT,
        priority INTEGER DEFAULT 1,
        created_date TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    sqlite_server_mcp.execute_query(create_mapping_sql, database_path)
    print("✅ conversion_mappings 表格建立完成")
    
    # 步驟7: 插入轉換映射
    print("\n🔄 插入轉換映射...")
    conversion_mappings = [
        ('title_conversion', 'A1:建築物施工日誌', 'A1:公共工程監造報表', 'direct', 'fixed_title_replacement', '建築物施工日誌', '公共工程監造報表', 1),
        ('project_name', 'A2:工程名稱', 'A2:工程名稱', 'direct', 'direct_copy', '海軍馬祖基地指揮部住辦大樓新建工程', '海軍馬祖基地指揮部住辦大樓新建工程', 2),
        ('construction_to_supervision', 'A10+:施工內容', 'A11:監督施工', 'transform', 'semantic_conversion', '模板組立、混凝土澆置', '監督依照設計圖說及核定施工圖說施工', 3),
        ('snapshot_dynamic_insertion', 'A10~A無限', 'A10逐個插入+A11下位移', 'aggregate', 'dynamic_insertion_with_displacement', '34項A10+資料', '逐個插入A10並下位移A11:J13', 4),
    ]
    
    mapping_insert_sql = """
    INSERT INTO conversion_mappings (mapping_name, source_field, target_field, conversion_type, conversion_rule, example_source, example_target, priority)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """
    
    for mapping in conversion_mappings:
        sqlite_server_mcp.execute_query(mapping_insert_sql, database_path, mapping)
        print(f"  ✅ {mapping[0]}")
    
    # 步驟8: 驗證結果
    print("\n🔍 驗證建立結果...")
    
    # 檢查各表格資料數量
    tables = ['template_definitions', 'variable_cells', 'conversion_mappings']
    for table in tables:
        count_query = f"SELECT COUNT(*) as count FROM {table}"
        result = sqlite_server_mcp.execute_query(count_query, database_path)
        count = result[0]['count'] if result else 0
        print(f"  📊 {table}: {count} 筆資料")
    
    # 顯示範本定義
    print("\n📋 範本定義內容:")
    template_query = "SELECT * FROM template_definitions"
    templates = sqlite_server_mcp.execute_query(template_query, database_path)
    for template in templates:
        print(f"  {template['template_type']}: {template['cell_range']} ({template['merge_type']}) - {template['description']}")
    
    print("\n🎉 範本定義系統建立完成！")
    print("✅ 所有範本定義、可變動儲存格和轉換映射都已存入資料庫")
    print("✅ 下一個AI可以直接從資料庫讀取所有定義，不需要硬編碼")

if __name__ == "__main__":
    create_template_system()