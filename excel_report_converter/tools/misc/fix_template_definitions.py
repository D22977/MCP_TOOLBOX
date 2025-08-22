#!/usr/bin/env python3
"""
修正資料庫範本定義，使其與實際範本檔案匹配
"""

import sys
sys.path.append('src/intelligent_converter')

from mcp_wrapper import sqlite_server_mcp

def fix_template_definitions():
    """修正資料庫範本定義"""
    print("🔧 修正資料庫範本定義...")
    
    database_path = "excel_reports.db"
    
    # 清除現有的範本定義
    print("  🗑️ 清除現有範本定義...")
    delete_query = "DELETE FROM template_definitions"
    sqlite_server_mcp.execute_query(delete_query, database_path)
    
    # 插入正確的範本定義 (基於實際範本檔案分析)
    print("  📋 插入正確的範本定義...")
    
    # 快照範本定義 (基於實際檔案結構)
    snapshot_definitions = [
        ('snapshot', 'A10:D10', 'merged', 'dynamic', 'A10:D10合併儲存格，可動態插入內容'),
        ('snapshot', 'A11:J13', 'merged', 'dynamic', 'A11:J13合併儲存格，會因A10+插入而下位移'),
        ('snapshot', 'A14:J14', 'merged', 'title', 'A14:J14合併儲存格，固定標題列'),
    ]
    
    # 普通範本定義 (基於實際檔案結構)
    normal_definitions = [
        ('normal', 'A10:J12', 'merged', 'dynamic', 'A10:J12合併儲存格，彙總插入'),
        ('normal', 'A13:J13', 'merged', 'title', 'A13:J13合併儲存格，固定標題列'),
    ]
    
    insert_sql = """
    INSERT INTO template_definitions (template_type, cell_range, merge_type, content_type, description)
    VALUES (?, ?, ?, ?, ?)
    """
    
    # 插入快照範本定義
    for definition in snapshot_definitions:
        sqlite_server_mcp.execute_query(insert_sql, database_path, definition)
        print(f"    ✅ 快照: {definition[1]} ({definition[2]})")
    
    # 插入普通範本定義
    for definition in normal_definitions:
        sqlite_server_mcp.execute_query(insert_sql, database_path, definition)
        print(f"    ✅ 普通: {definition[1]} ({definition[2]})")
    
    # 驗證修正結果
    print("\n🔍 驗證修正結果...")
    
    # 檢查快照範本定義
    snapshot_query = "SELECT * FROM template_definitions WHERE template_type = 'snapshot'"
    snapshot_results = sqlite_server_mcp.execute_query(snapshot_query, database_path)
    print(f"  📸 快照範本: {len(snapshot_results)} 個定義")
    for result in snapshot_results:
        print(f"    - {result['cell_range']} ({result['merge_type']}): {result['description']}")
    
    # 檢查普通範本定義
    normal_query = "SELECT * FROM template_definitions WHERE template_type = 'normal'"
    normal_results = sqlite_server_mcp.execute_query(normal_query, database_path)
    print(f"  📋 普通範本: {len(normal_results)} 個定義")
    for result in normal_results:
        print(f"    - {result['cell_range']} ({result['merge_type']}): {result['description']}")

def update_range_identification_logic():
    """更新範本識別邏輯說明"""
    print(f"\n📝 更新範本識別邏輯說明...")
    
    print(f"""
🎯 修正後的範本識別邏輯:

快照範本特徵 (基於實際檔案):
- A10:D10 = 合併儲存格 (動態內容區)
- A11:J13 = 合併儲存格 (會因A10+插入而下位移)
- A14:J14 = 合併儲存格 (固定標題列)

普通範本特徵 (基於實際檔案):
- A10:J12 = 合併儲存格 (彙總插入區)
- A13:J13 = 合併儲存格 (固定標題列)

範本識別方法:
def identify_template_type(worksheet) -> str:
    merged_ranges = [str(range_) for range_ in worksheet.merged_cells.ranges]
    
    # 檢查快照範本特徵
    has_a10_d10 = 'A10:D10' in merged_ranges
    has_a11_j13 = 'A11:J13' in merged_ranges
    has_a14_j14 = 'A14:J14' in merged_ranges
    
    # 檢查普通範本特徵
    has_a10_j12 = 'A10:J12' in merged_ranges
    has_a13_j13 = 'A13:J13' in merged_ranges
    
    if has_a10_d10 and has_a11_j13:
        return 'snapshot'
    elif has_a10_j12 and has_a13_j13:
        return 'normal'
    else:
        return 'unknown'
    """)

def main():
    """主函數"""
    print("🎯 修正資料庫範本定義")
    print("=" * 60)
    
    # 修正範本定義
    fix_template_definitions()
    
    # 更新識別邏輯說明
    update_range_identification_logic()
    
    print(f"\n🎉 範本定義修正完成！")
    print(f"✅ 資料庫定義現在與實際範本檔案匹配")
    print(f"🚀 可以重新執行: python analyze_template_structure.py")

if __name__ == "__main__":
    main()