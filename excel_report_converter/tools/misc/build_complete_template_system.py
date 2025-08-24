#!/usr/bin/env python3
"""
建立完整的資料庫範本定義系統
基於交接指令和DEFINITIVE_SNAPSHOT_TEMPLATE_RULES.md
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'intelligent_converter'))

from mcp_wrapper import sqlite_server_mcp

def create_all_tables():
    """建立所有範本定義表格"""
    print("🔧 建立範本定義表格...")
    
    database_path = "excel_reports.db"
    
    # 1. template_definitions 表格
    create_template_definitions_sql = """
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
    
    # 2. conversion_rules 表格
    create_conversion_rules_sql = """
    CREATE TABLE IF NOT EXISTS conversion_rules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        rule_name TEXT NOT NULL,
        source_pattern TEXT NOT NULL,
        target_pattern TEXT NOT NULL,
        transformation_type TEXT NOT NULL,
        rule_description TEXT,
        priority INTEGER DEFAULT 1,
        created_date TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    # 3. template_validation_rules 表格
    create_validation_rules_sql = """
    CREATE TABLE IF NOT EXISTS template_validation_rules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        template_type TEXT NOT NULL,
        validation_type TEXT NOT NULL,
        validation_rule TEXT NOT NULL,
        expected_result TEXT,
        error_message TEXT,
        created_date TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    tables = [
        ("template_definitions", create_template_definitions_sql),
        ("conversion_rules", create_conversion_rules_sql),
        ("template_validation_rules", create_validation_rules_sql)
    ]
    
    for table_name, sql in tables:
        try:
            sqlite_server_mcp.execute_query(sql, database_path)
            print(f"  ✅ {table_name} 表格建立成功")
        except Exception as e:
            print(f"  ❌ {table_name} 表格建立失敗: {e}")

def insert_template_definitions():
    """插入範本定義資料"""
    print("📋 插入範本定義資料...")
    
    database_path = "excel_reports.db"
    
    # 清除舊資料
    sqlite_server_mcp.execute_query("DELETE FROM template_definitions WHERE id > 0", database_path)
    
    # 快照範本定義
    snapshot_definitions = [
        ('snapshot', 'A10:J10', 'single', 'dynamic', 'A10單獨儲存格，可動態複製插入到A+(x)'),
        ('snapshot', 'A11:J13', 'merged', 'dynamic', 'A11:J13合併儲存格，會因A10+插入而下位移'),
        ('snapshot', 'A14+(x)', 'single', 'title', 'A14+(x)固定標題列'),
    ]
    
    # 普通範本定義
    normal_definitions = [
        ('normal', 'A10:J12', 'merged', 'dynamic', 'A10:J12合併儲存格，彙總插入'),
        ('normal', 'A13', 'single', 'title', 'A13固定標題列'),
    ]
    
    insert_sql = """
    INSERT INTO template_definitions (template_type, cell_range, merge_type, content_type, description)
    VALUES (?, ?, ?, ?, ?)
    """
    
    for template_type, cell_range, merge_type, content_type, description in snapshot_definitions + normal_definitions:
        try:
            sqlite_server_mcp.execute_query(insert_sql, database_path, 
                (template_type, cell_range, merge_type, content_type, description))
            print(f"  ✅ 插入範本定義: {template_type} - {cell_range}")
        except Exception as e:
            print(f"  ❌ 插入範本定義失敗: {e}")

def insert_conversion_rules():
    """插入轉換規則"""
    print("🔄 插入轉換規則...")
    
    database_path = "excel_reports.db"
    
    # 清除舊資料
    sqlite_server_mcp.execute_query("DELETE FROM conversion_rules WHERE id > 0", database_path)
    
    conversion_rules_data = [
        # 基本轉換規則
        ('title_conversion', 'A1:建築物施工日誌', 'A1:公共工程監造報表', 'direct', '標題固定轉換', 1),
        ('project_name_copy', 'construction_data[A2]', 'supervision_data[A2]', 'direct', '工程名稱直接複製', 2),
        ('contractor_to_supervisor', 'construction_data[B4]', 'supervision_data[B4]', 'transform', '承攬廠商→監造單位', 3),
        ('date_copy', 'construction_data[G3]', 'supervision_data[G3]', 'direct', '日期直接複製', 4),
        
        # 快照範本特殊規則
        ('snapshot_dynamic_insertion', 'construction_data[A10+]', 'supervision_data[A10逐個插入]', 'dynamic_insertion', 
         '快照範本：A10+資料逐個插入，A11:J13下位移', 5),
        ('snapshot_content_transform', 'construction_data[施工內容]', 'supervision_data[監督內容]', 'semantic_transform', 
         '快照範本：施工→監督語義轉換', 6),
        
        # 普通範本規則
        ('normal_aggregate_insertion', 'construction_data[A10+所有]', 'supervision_data[A10:J12彙總]', 'aggregate', 
         '普通範本：A10+所有資料彙總到A10:J12', 7),
        
        # 變數儲存格規則
        ('variable_cell_B5', 'construction_data[B5]', 'supervision_data[B5]', 'direct', '總工期天數', 8),
        ('variable_cell_B6', 'calculated[停工次數]', 'supervision_data[B6]', 'calculated', '停工次數計算', 9),
        ('variable_cell_B7', 'calculated[進度百分比]', 'supervision_data[B7]', 'calculated', '進度百分比計算', 10),
        ('variable_cell_D6', 'construction_data[已過天數]', 'supervision_data[D6]', 'direct', '已過工期天數', 11),
        ('variable_cell_D7', 'calculated[實際進度]', 'supervision_data[D7]', 'calculated', '實際進度百分比', 12),
        ('variable_cell_H5', 'construction_data[預定完工日]', 'supervision_data[H5]', 'direct', '預定完工日期', 13),
        ('variable_cell_I6', 'contract_data[契約金額]', 'supervision_data[I6]', 'direct', '契約金額', 14),
    ]
    
    insert_sql = """
    INSERT INTO conversion_rules (rule_name, source_pattern, target_pattern, transformation_type, rule_description, priority)
    VALUES (?, ?, ?, ?, ?, ?)
    """
    
    for rule_name, source_pattern, target_pattern, transformation_type, rule_description, priority in conversion_rules_data:
        try:
            sqlite_server_mcp.execute_query(insert_sql, database_path, 
                (rule_name, source_pattern, target_pattern, transformation_type, rule_description, priority))
            print(f"  ✅ 插入轉換規則: {rule_name}")
        except Exception as e:
            print(f"  ❌ 插入轉換規則失敗: {e}")

def insert_validation_rules():
    """插入驗證規則"""
    print("✅ 插入驗證規則...")
    
    database_path = "excel_reports.db"
    
    # 清除舊資料
    sqlite_server_mcp.execute_query("DELETE FROM template_validation_rules WHERE id > 0", database_path)
    
    validation_rules_data = [
        # 快照範本驗證規則
        ('snapshot', 'structure', 'A10:J10必須為單獨儲存格', 'A10未在合併儲存格中', 'A10:J10合併檢查失敗'),
        ('snapshot', 'structure', 'A11:J13必須為合併儲存格', 'A11:J13在合併儲存格中', 'A11:J13合併檢查失敗'),
        ('snapshot', 'content', 'A10+資料必須正確動態插入', '所有A10+項目都已插入', 'A10+動態插入檢查失敗'),
        ('snapshot', 'content', 'A11:J13必須因插入而下位移', 'A11位置根據插入數量調整', 'A11下位移邏輯檢查失敗'),
        
        # 普通範本驗證規則
        ('normal', 'structure', 'A10:J12必須為合併儲存格', 'A10:J12在合併儲存格中', 'A10:J12合併檢查失敗'),
        ('normal', 'content', 'A10+資料必須正確彙總插入', 'A10:J12包含所有A10+內容', 'A10+彙總插入檢查失敗'),
        
        # 通用驗證規則
        ('both', 'format', '標題必須為"公共工程監造報表"', 'A1="公共工程監造報表"', '標題格式檢查失敗'),
        ('both', 'content', '變數儲存格必須正確填入', 'B5,B6,B7,D6,D7,H5,I6都有正確值', '變數儲存格檢查失敗'),
        ('both', 'content', '與真實監造資料比對>95%', '比對準確率>0.95', '轉換準確性檢查失敗'),
    ]
    
    insert_sql = """
    INSERT INTO template_validation_rules (template_type, validation_type, validation_rule, expected_result, error_message)
    VALUES (?, ?, ?, ?, ?)
    """
    
    for template_type, validation_type, validation_rule, expected_result, error_message in validation_rules_data:
        try:
            sqlite_server_mcp.execute_query(insert_sql, database_path, 
                (template_type, validation_type, validation_rule, expected_result, error_message))
            print(f"  ✅ 插入驗證規則: {template_type} - {validation_type}")
        except Exception as e:
            print(f"  ❌ 插入驗證規則失敗: {e}")

def verify_system():
    """驗證系統建立結果"""
    print("🔍 驗證系統建立結果...")
    
    database_path = "excel_reports.db"
    
    # 檢查各表格資料數量
    tables = ['template_definitions', 'conversion_rules', 'template_validation_rules']
    
    for table_name in tables:
        try:
            count_sql = f"SELECT COUNT(*) as count FROM {table_name}"
            result = sqlite_server_mcp.execute_query(count_sql, database_path)
            count = result[0]['count'] if result else 0
            print(f"  📊 {table_name}: {count} 筆資料")
        except Exception as e:
            print(f"  ❌ {table_name} 檢查失敗: {e}")
    
    # 顯示範本定義摘要
    print("\n📋 範本定義摘要:")
    try:
        template_sql = "SELECT template_type, COUNT(*) as count FROM template_definitions GROUP BY template_type"
        results = sqlite_server_mcp.execute_query(template_sql, database_path)
        for row in results:
            print(f"  {row['template_type']}: {row['count']} 個定義")
    except Exception as e:
        print(f"  ❌ 範本摘要查詢失敗: {e}")
    
    # 顯示轉換規則摘要
    print("\n🔄 轉換規則摘要:")
    try:
        rules_sql = "SELECT transformation_type, COUNT(*) as count FROM conversion_rules GROUP BY transformation_type"
        results = sqlite_server_mcp.execute_query(rules_sql, database_path)
        for row in results:
            print(f"  {row['transformation_type']}: {row['count']} 個規則")
    except Exception as e:
        print(f"  ❌ 規則摘要查詢失敗: {e}")

def main():
    """主函數"""
    print("🚀 建立完整的資料庫範本定義系統")
    print("=" * 60)
    print("基於交接指令和DEFINITIVE_SNAPSHOT_TEMPLATE_RULES.md")
    print()
    
    # 步驟1: 建立表格
    create_all_tables()
    print()
    
    # 步驟2: 插入範本定義
    insert_template_definitions()
    print()
    
    # 步驟3: 插入轉換規則
    insert_conversion_rules()
    print()
    
    # 步驟4: 插入驗證規則
    insert_validation_rules()
    print()
    
    # 步驟5: 驗證系統
    verify_system()
    print()
    
    print("🎉 資料庫範本定義系統建立完成！")
    print("✅ 所有範本定義、轉換規則、驗證規則已存入資料庫")
    print("✅ 下一步可以開發基於資料庫的範本讀取和轉換系統")
    print("✅ 不再需要硬編碼，所有邏輯都基於資料庫驅動")

if __name__ == "__main__":
    main()