#!/usr/bin/env python3
"""
查詢同時有營造和監造資料的日期
為100%準確率測試做準備
"""

import sys
sys.path.append('src/intelligent_converter')

from mcp_wrapper import sqlite_server_mcp

def find_dates_with_both_data():
    """查詢同時有營造和監造資料的日期"""
    print("🔍 查詢同時有營造和監造資料的日期...")
    
    database_path = "excel_reports.db"
    
    # 查詢有營造資料的日期
    construction_dates_query = """
    SELECT DISTINCT sheet_name 
    FROM complete_cell_data 
    WHERE file_name LIKE '%(c)%'
    AND cell_value IS NOT NULL 
    AND cell_value != ''
    ORDER BY sheet_name
    """
    
    construction_dates = sqlite_server_mcp.execute_query(construction_dates_query, database_path)
    construction_set = {row['sheet_name'] for row in construction_dates}
    
    print(f"📊 營造資料日期: {len(construction_set)} 個")
    for date in sorted(construction_set):
        print(f"  - {date}")
    
    # 查詢有監造資料的日期
    supervision_dates_query = """
    SELECT DISTINCT sheet_name 
    FROM complete_cell_data 
    WHERE file_name LIKE '%(i)%'
    AND cell_value IS NOT NULL 
    AND cell_value != ''
    ORDER BY sheet_name
    """
    
    supervision_dates = sqlite_server_mcp.execute_query(supervision_dates_query, database_path)
    supervision_set = {row['sheet_name'] for row in supervision_dates}
    
    print(f"\n👁️ 監造資料日期: {len(supervision_set)} 個")
    for date in sorted(supervision_set):
        print(f"  - {date}")
    
    # 找出交集
    both_data_dates = construction_set.intersection(supervision_set)
    
    print(f"\n🎯 同時有營造和監造資料的日期: {len(both_data_dates)} 個")
    for date in sorted(both_data_dates):
        print(f"  ✅ {date}")
    
    return sorted(both_data_dates)

def analyze_data_completeness(date_list):
    """分析每個日期的資料完整性"""
    print(f"\n📊 分析資料完整性...")
    
    database_path = "excel_reports.db"
    
    date_analysis = {}
    
    for sheet_name in date_list:
        print(f"\n📅 分析: {sheet_name}")
        
        # 營造資料統計
        construction_query = """
        SELECT COUNT(*) as count 
        FROM complete_cell_data 
        WHERE sheet_name = ? 
        AND file_name LIKE '%(c)%'
        AND cell_value IS NOT NULL 
        AND cell_value != ''
        """
        
        c_result = sqlite_server_mcp.execute_query(construction_query, database_path, (sheet_name,))
        c_count = c_result[0]['count'] if c_result else 0
        
        # 監造資料統計
        supervision_query = """
        SELECT COUNT(*) as count 
        FROM complete_cell_data 
        WHERE sheet_name = ? 
        AND file_name LIKE '%(i)%'
        AND cell_value IS NOT NULL 
        AND cell_value != ''
        """
        
        s_result = sqlite_server_mcp.execute_query(supervision_query, database_path, (sheet_name,))
        s_count = s_result[0]['count'] if s_result else 0
        
        # 變數儲存格檢查
        variable_cells = ['B5', 'B6', 'B7', 'D6', 'D7', 'H5', 'I6', 'E10', 'F10', 'H10', 'I10']
        
        variable_query = """
        SELECT cell_address, cell_value 
        FROM complete_cell_data 
        WHERE sheet_name = ? 
        AND file_name LIKE '%(i)%'
        AND cell_address IN ({})
        AND cell_value IS NOT NULL 
        AND cell_value != ''
        """.format(','.join(['?' for _ in variable_cells]))
        
        params = (sheet_name,) + tuple(variable_cells)
        v_result = sqlite_server_mcp.execute_query(variable_query, database_path, params)
        v_count = len(v_result)
        
        date_analysis[sheet_name] = {
            'construction_count': c_count,
            'supervision_count': s_count,
            'variable_cells_count': v_count,
            'completeness_score': (c_count + s_count + v_count * 10) / 100  # 變數儲存格權重更高
        }
        
        print(f"  🏗️ 營造資料: {c_count} 個儲存格")
        print(f"  👁️ 監造資料: {s_count} 個儲存格")
        print(f"  🎯 變數儲存格: {v_count}/{len(variable_cells)} 個")
        print(f"  📊 完整性評分: {date_analysis[sheet_name]['completeness_score']:.1f}")
    
    return date_analysis

def recommend_test_dates(date_analysis):
    """推薦最適合測試的日期"""
    print(f"\n🎯 推薦測試日期...")
    
    # 按完整性評分排序
    sorted_dates = sorted(date_analysis.items(), key=lambda x: x[1]['completeness_score'], reverse=True)
    
    print(f"📊 按資料完整性排序:")
    for i, (date, analysis) in enumerate(sorted_dates):
        status = "🥇" if i == 0 else "🥈" if i == 1 else "🥉" if i == 2 else "📅"
        print(f"  {status} {date}: 評分 {analysis['completeness_score']:.1f}")
        print(f"      營造:{analysis['construction_count']}, 監造:{analysis['supervision_count']}, 變數:{analysis['variable_cells_count']}")
    
    # 推薦前3個最完整的日期
    recommended = [date for date, _ in sorted_dates[:3]]
    
    print(f"\n🎯 推薦用於100%準確率測試的日期:")
    for i, date in enumerate(recommended):
        print(f"  {i+1}. {date}")
    
    return recommended

def main():
    """主函數"""
    print("🎯 查詢完整資料日期，準備100%準確率測試")
    print("=" * 60)
    
    # 步驟1: 找出同時有營造和監造資料的日期
    both_data_dates = find_dates_with_both_data()
    
    if not both_data_dates:
        print("❌ 沒有找到同時有營造和監造資料的日期")
        return
    
    # 步驟2: 分析資料完整性
    date_analysis = analyze_data_completeness(both_data_dates)
    
    # 步驟3: 推薦測試日期
    recommended_dates = recommend_test_dates(date_analysis)
    
    print(f"\n🚀 準備就緒！")
    print(f"✅ 找到 {len(both_data_dates)} 個有完整資料的日期")
    print(f"🎯 推薦 {len(recommended_dates)} 個最佳測試日期")
    print(f"📊 可以開始100%準確率測試")

if __name__ == "__main__":
    main()