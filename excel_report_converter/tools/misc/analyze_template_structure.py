#!/usr/bin/env python3
"""
分析範本檔案結構，驗證是否符合資料庫定義
"""

import sys
sys.path.append('src/intelligent_converter')

from mcp_wrapper import working_excel_mcp, sqlite_server_mcp

def analyze_template_structure():
    """分析範本檔案結構"""
    print("🔍 分析範本檔案結構...")
    
    # 從資料庫讀取範本定義
    database_path = "excel_reports.db"
    
    # 讀取快照範本定義
    snapshot_query = "SELECT * FROM template_definitions WHERE template_type = 'snapshot' ORDER BY id"
    snapshot_definitions = sqlite_server_mcp.execute_query(snapshot_query, database_path)
    
    # 讀取普通範本定義
    normal_query = "SELECT * FROM template_definitions WHERE template_type = 'normal' ORDER BY id"
    normal_definitions = sqlite_server_mcp.execute_query(normal_query, database_path)
    
    print(f"\n📊 資料庫範本定義:")
    print(f"  快照範本: {len(snapshot_definitions)} 個定義")
    print(f"  普通範本: {len(normal_definitions)} 個定義")
    
    # 分析快照範本檔案
    print(f"\n📸 分析快照範本檔案...")
    snapshot_file = "output/generated/監造快照單一範本.xlsx"
    analyze_single_template(snapshot_file, snapshot_definitions, 'snapshot')
    
    # 分析普通範本檔案
    print(f"\n📋 分析普通範本檔案...")
    normal_file = "output/generated/監造最佳單一範本.xlsx"
    analyze_single_template(normal_file, normal_definitions, 'normal')

def analyze_single_template(template_file: str, definitions: list, template_type: str):
    """分析單個範本檔案"""
    print(f"  檔案: {template_file}")
    
    # 載入範本檔案
    workbook_data = working_excel_mcp.load_workbook(template_file)
    if not workbook_data['loaded']:
        print(f"  ❌ 無法載入範本檔案")
        return
    
    worksheet = workbook_data['workbook'].active
    
    # 獲取合併儲存格
    merged_ranges = [str(range_) for range_ in worksheet.merged_cells.ranges]
    print(f"  📊 實際合併儲存格: {len(merged_ranges)} 個")
    
    # 驗證範本定義
    print(f"  🔍 驗證範本定義:")
    
    for definition in definitions:
        cell_range = definition['cell_range']
        merge_type = definition['merge_type']
        content_type = definition['content_type']
        description = definition['description']
        
        print(f"    檢查 {cell_range} ({merge_type}):")
        
        if merge_type == 'merged':
            # 檢查是否在合併儲存格中
            is_merged = cell_range in merged_ranges
            status = "✅" if is_merged else "❌"
            print(f"      {status} 合併狀態: {'已合併' if is_merged else '未合併'}")
        else:
            # 檢查是否為單獨儲存格 (不在合併儲存格中)
            is_single = not any(cell_range.split(':')[0] in merged_range for merged_range in merged_ranges)
            status = "✅" if is_single else "❌"
            print(f"      {status} 單獨狀態: {'單獨儲存格' if is_single else '在合併儲存格中'}")
        
        # 檢查內容
        if ':' in cell_range:
            # 合併儲存格，檢查左上角儲存格
            cell_addr = cell_range.split(':')[0]
        else:
            # 單獨儲存格
            cell_addr = cell_range
        
        try:
            cell_value = worksheet[cell_addr].value
            has_content = cell_value is not None and str(cell_value).strip() != ''
            content_status = "✅" if has_content else "⚠️"
            print(f"      {content_status} 內容: {str(cell_value)[:50] if cell_value else '空白'}...")
        except Exception as e:
            print(f"      ❌ 無法讀取 {cell_addr}: {e}")
        
        print(f"      📝 說明: {description}")
    
    # 顯示所有合併儲存格 (用於調試)
    print(f"  📋 所有合併儲存格:")
    for i, merged_range in enumerate(merged_ranges[:10]):  # 只顯示前10個
        print(f"    {i+1}. {merged_range}")
    if len(merged_ranges) > 10:
        print(f"    ... 還有 {len(merged_ranges) - 10} 個")

def compare_with_expected():
    """與預期的範本特徵比較"""
    print(f"\n🎯 與預期範本特徵比較:")
    
    expected_snapshot = {
        'A10:J10': 'single',  # 應該是單獨儲存格
        'A11:J13': 'merged',  # 應該是合併儲存格
        'A14': 'single'       # 應該是單獨儲存格 (固定標題)
    }
    
    expected_normal = {
        'A10:J12': 'merged',  # 應該是合併儲存格
        'A13': 'single'       # 應該是單獨儲存格 (固定標題)
    }
    
    print(f"  📸 快照範本預期特徵:")
    for cell_range, expected_type in expected_snapshot.items():
        print(f"    {cell_range}: {expected_type}")
    
    print(f"  📋 普通範本預期特徵:")
    for cell_range, expected_type in expected_normal.items():
        print(f"    {cell_range}: {expected_type}")

def main():
    """主函數"""
    print("🎯 範本檔案結構分析")
    print("=" * 60)
    
    # 分析範本結構
    analyze_template_structure()
    
    # 比較預期特徵
    compare_with_expected()
    
    print(f"\n🎉 範本結構分析完成！")
    print(f"📋 請檢查上述結果，確保範本檔案符合資料庫定義")

if __name__ == "__main__":
    main()