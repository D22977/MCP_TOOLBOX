#!/usr/bin/env python3
"""
驗證工具註冊是否成功
"""

import json

def verify_registration():
    """驗證工具註冊"""
    print("🔍 驗證工具註冊...")
    
    with open('MCP_Toolbox/data/project_tools_registry.json', 'r', encoding='utf-8') as f:
        registry = json.load(f)
    
    print(f"📊 專案工具註冊表狀態:")
    print(f"  總工具數: {registry['total_tools']}")
    print(f"  最後更新: {registry['last_updated']}")
    print(f"  版本: {registry['version']}")
    
    # 檢查新工具
    show_db_tool = None
    for tool in registry['tools']:
        if tool['id'] == 'show_database_definitions':
            show_db_tool = tool
            break
    
    if show_db_tool:
        print(f"\n✅ show_database_definitions.py 已成功註冊:")
        print(f"  名稱: {show_db_tool['name']}")
        print(f"  類別: {show_db_tool['category']}")
        print(f"  狀態: {show_db_tool['status']}")
        print(f"  功能數量: {len(show_db_tool['features'])}")
        print(f"  資料庫表格: {len(show_db_tool['database_integration']['tables_accessed'])}")
        
        print(f"\n📋 工具功能:")
        for feature in show_db_tool['features']:
            print(f"    - {feature}")
        
        print(f"\n🗄️ 存取的資料庫表格:")
        for table in show_db_tool['database_integration']['tables_accessed']:
            print(f"    - {table}")
    else:
        print("❌ show_database_definitions.py 註冊失敗")
    
    # 檢查資料庫範本系統狀態
    if 'database_template_system' in registry['handover_info']:
        db_system = registry['handover_info']['database_template_system']
        print(f"\n🎯 資料庫範本系統狀態:")
        print(f"  狀態: {db_system['status']}")
        print(f"  完成時間: {db_system['completion_date']}")
        print(f"  查看工具: {db_system['viewer_tool']}")
        
        print(f"\n📊 建立的表格:")
        for table in db_system['tables_created']:
            print(f"    - {table}")
    
    print(f"\n🎉 工具註冊驗證完成！")

if __name__ == "__main__":
    verify_registration()