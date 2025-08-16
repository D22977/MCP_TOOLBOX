#!/usr/bin/env python3
"""
分析快照資料庫 - 查看A10, A11, A13等儲存格的實際行為
基於營造快照資料庫的位移計算邏輯分析
"""

import sqlite3
from collections import defaultdict

def analyze_database_structure():
    """分析資料庫結構"""
    print("🔍 分析資料庫結構")
    print("=" * 50)
    
    conn = sqlite3.connect('excel_report_converter/excel_reports.db')
    cursor = conn.cursor()
    
    # 查看表格結構
    cursor.execute("PRAGMA table_info(complete_cell_data)")
    columns = cursor.fetchall()
    print("complete_cell_data 表格欄位:")
    for col in columns:
        print(f"  {col[1]} ({col[2]})")
    
    # 查看工作表類型
    cursor.execute("SELECT DISTINCT sheet_name FROM complete_cell_data WHERE sheet_name NOT LIKE '%統計%' LIMIT 10")
    sheets = cursor.fetchall()
    print(f"\n非統計類工作表 (前10個):")
    for sheet in sheets:
        print(f"  {sheet[0]}")
    
    # 查看檔案類型
    cursor.execute("SELECT DISTINCT file_name FROM complete_cell_data LIMIT 10")
    files = cursor.fetchall()
    print(f"\n檔案類型 (前10個):")
    for file in files:
        print(f"  {file[0]}")
    
    conn.close()

def find_daily_report_data():
    """尋找真正的日報表資料"""
    print("\n🔍 尋找真正的日報表資料")
    print("=" * 50)
    
    conn = sqlite3.connect('excel_report_converter/excel_reports.db')
    cursor = conn.cursor()
    
    # 尋找日報表 - 工作表名稱包含日期和星期
    cursor.execute("""
        SELECT sheet_name, file_name, COUNT(*) as cell_count
        FROM complete_cell_data 
        WHERE sheet_name LIKE '%星期%'
        AND sheet_name NOT LIKE '%統計%'
        GROUP BY sheet_name, file_name
        HAVING cell_count < 1000
        ORDER BY sheet_name DESC
        LIMIT 30
    """)
    
    results = cursor.fetchall()
    print("找到的日報表資料:")
    for sheet, file, count in results:
        print(f"  📄 {file} - {sheet} ({count} 個儲存格)")
    
    # 特別尋找快照日期 (1日和15日)
    print(f"\n🎯 尋找快照日期 (1日和15日):")
    cursor.execute("""
        SELECT DISTINCT sheet_name, file_name, COUNT(*) as cell_count
        FROM complete_cell_data 
        WHERE (sheet_name LIKE '%-01(%' OR sheet_name LIKE '%-15(%')
        AND sheet_name LIKE '%星期%'
        GROUP BY sheet_name, file_name
        ORDER BY sheet_name DESC
        LIMIT 10
    """)
    
    snapshot_results = cursor.fetchall()
    for sheet, file, count in snapshot_results:
        print(f"  📸 {file} - {sheet} ({count} 個儲存格)")
    
    conn.close()
    return results, snapshot_results

def analyze_daily_report_structure(sheet_name, file_name):
    """分析日報表結構 - 重點關注A10區域的施工項目"""
    print(f"\n🔍 分析日報表結構: {sheet_name}")
    print("=" * 60)
    
    conn = sqlite3.connect('excel_report_converter/excel_reports.db')
    cursor = conn.cursor()
    
    # 獲取A欄的所有儲存格 (重點A10-A20區域)
    cursor.execute("""
        SELECT cell_address, cell_value, is_merged, merge_range
        FROM complete_cell_data 
        WHERE sheet_name = ? AND file_name = ?
        AND cell_address LIKE 'A%'
        ORDER BY CAST(SUBSTR(cell_address, 2) AS INTEGER)
    """, (sheet_name, file_name))
    
    a_column_cells = cursor.fetchall()
    
    print(f"A欄儲存格分布 (共 {len(a_column_cells)} 個):")
    
    # 重點分析A10-A20區域 (施工項目區域)
    construction_items = []
    for cell_addr, cell_value, is_merged, merge_range in a_column_cells:
        try:
            row_num = int(cell_addr[1:])
            if 10 <= row_num <= 20:
                construction_items.append({
                    'cell': cell_addr,
                    'value': cell_value,
                    'row': row_num,
                    'is_merged': bool(is_merged),
                    'merge_range': merge_range
                })
        except:
            continue
    
    print(f"\n🏗️ 施工項目區域 A10-A20 分析 (共 {len(construction_items)} 個):")
    for item in construction_items:
        value_preview = str(item['value'])[:40] if item['value'] else "(空)"
        merge_info = f" [合併: {item['merge_range']}]" if item['is_merged'] else ""
        print(f"  {item['cell']:4s}: {value_preview}{merge_info}")
    
    # 檢查施工項目的動態插入模式
    print(f"\n🎯 施工項目動態插入分析:")
    
    # 檢查A10~A16是否存在
    project_cells = ['A10', 'A11', 'A12', 'A13', 'A14', 'A15', 'A16']
    existing_projects = []
    missing_projects = []
    
    for project_cell in project_cells:
        found = False
        for item in construction_items:
            if item['cell'] == project_cell and item['value']:
                existing_projects.append({
                    'cell': project_cell,
                    'value': item['value'],
                    'is_merged': item['is_merged'],
                    'merge_range': item['merge_range']
                })
                found = True
                break
        if not found:
            missing_projects.append(project_cell)
    
    print(f"存在的施工項目 ({len(existing_projects)} 個):")
    for project in existing_projects:
        merge_info = f" [合併: {project['merge_range']}]" if project['is_merged'] else ""
        print(f"  ✅ {project['cell']}: {str(project['value'])[:30]}...{merge_info}")
    
    print(f"\n缺少的施工項目 ({len(missing_projects)} 個):")
    for cell in missing_projects:
        print(f"  ❌ {cell}: 不存在")
    
    # 檢查A17以下的內容 (可能被位移的區域)
    print(f"\n📍 A17以下內容 (位移檢查):")
    cursor.execute("""
        SELECT cell_address, cell_value
        FROM complete_cell_data 
        WHERE sheet_name = ? AND file_name = ?
        AND cell_address IN ('A17', 'A18', 'A19', 'A20', 'A21', 'A22', 'A25', 'A26', 'A27', 'A28')
        ORDER BY CAST(SUBSTR(cell_address, 2) AS INTEGER)
    """, (sheet_name, file_name))
    
    post_a17_cells = cursor.fetchall()
    for cell_addr, cell_value in post_a17_cells:
        value_preview = str(cell_value)[:30] if cell_value else "(空)"
        print(f"  {cell_addr}: {value_preview}")
    
    conn.close()
    return existing_projects, missing_projects, post_a17_cells

def compare_snapshot_vs_normal_reports():
    """比較快照日期 vs 一般日期的日報表差異"""
    print(f"\n🔍 比較快照 vs 一般日期的日報表差異")
    print("=" * 60)
    
    # 找到日報表資料
    daily_reports, snapshot_reports = find_daily_report_data()
    
    if not daily_reports:
        print("❌ 未找到日報表資料")
        return
    
    print(f"\n📊 分析快照日期報表:")
    # 分析快照日期報表
    for i, (sheet_name, file_name, cell_count) in enumerate(snapshot_reports[:2]):
        print(f"\n📸 快照報表 {i+1}: {sheet_name}")
        existing_projects, missing_projects, post_a17_cells = analyze_daily_report_structure(sheet_name, file_name)
        
        # 分析快照的施工項目插入模式
        print(f"\n💡 快照插入模式分析:")
        print(f"  - 存在施工項目: {len(existing_projects)} 個")
        print(f"  - 缺少施工項目: {len(missing_projects)} 個")
        print(f"  - A17後內容: {len(post_a17_cells)} 個")
        
        if len(existing_projects) > 1:
            print(f"  🎯 快照特徵: 多個施工項目同時存在")
            for project in existing_projects:
                if project['is_merged']:
                    print(f"    - {project['cell']}: 合併儲存格 {project['merge_range']}")
    
    print(f"\n📊 分析一般日期報表:")
    # 分析一般日期報表 (非1日、15日)
    normal_reports = [r for r in daily_reports if not ('-01(' in r[0] or '-15(' in r[0])]
    
    for i, (sheet_name, file_name, cell_count) in enumerate(normal_reports[:2]):
        print(f"\n📅 一般報表 {i+1}: {sheet_name}")
        existing_projects, missing_projects, post_a17_cells = analyze_daily_report_structure(sheet_name, file_name)
        
        # 分析一般日期的施工項目模式
        print(f"\n💡 一般日期模式分析:")
        print(f"  - 存在施工項目: {len(existing_projects)} 個")
        print(f"  - 缺少施工項目: {len(missing_projects)} 個")
        print(f"  - A17後內容: {len(post_a17_cells)} 個")
        
        if len(existing_projects) <= 1:
            print(f"  📋 一般特徵: 施工項目較少或單一")

def create_dynamic_insertion_logic():
    """創建動態插入邏輯 - 基於真實資料分析"""
    print(f"\n🚀 創建動態插入邏輯")
    print("=" * 60)
    
    print("""
    基於分析結果，動態插入邏輯應該是:
    
    1. 🔍 偵測現有施工項目 (A10~A16)
       - 檢查哪些項目已存在
       - 識別合併儲存格範圍
       - 記錄現有內容位置
    
    2. 📍 計算插入位置
       - 找到A10~A16區域的空隙
       - 確定需要插入的項目
       - 計算A17以下內容的位移量
    
    3. ⚙️ 執行動態插入
       - 插入缺少的施工項目
       - 設定合併儲存格
       - 位移A17以下的所有內容
    
    4. ✅ 驗證插入結果
       - 確認所有A10~A16項目存在
       - 驗證A17以下內容正確位移
       - 檢查合併儲存格完整性
    """)

def main():
    """主函數"""
    print("🔍 真正的快照日報表分析 - A10施工項目動態插入邏輯")
    print("=" * 70)
    
    # 1. 分析資料庫結構
    analyze_database_structure()
    
    # 2. 比較快照vs一般日期的日報表
    compare_snapshot_vs_normal_reports()
    
    # 3. 創建動態插入邏輯
    create_dynamic_insertion_logic()
    
    print(f"\n🎯 分析完成！")
    print(f"現在我們理解了真正的快照日報表動態插入邏輯：")
    print(f"- A10~A16: 施工項目區域 (合併儲存格)")
    print(f"- 快照日期: 多個施工項目同時存在")
    print(f"- 動態插入: 根據存在的項目插入，位移A17以下內容")
    print(f"- 位移邏輯: 不覆蓋現有資料，正確計算位移量")

if __name__ == "__main__":
    main()