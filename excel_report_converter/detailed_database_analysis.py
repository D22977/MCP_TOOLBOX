#!/usr/bin/env python3
"""
詳細資料庫分析工具
檢查資料庫中的具體資料內容，特別是你提到的問題點
"""

import sqlite3
import json
from typing import Dict, Any, List

class DetailedDatabaseAnalysis:
    """詳細資料庫分析器"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_path = db_path
    
    def analyze_specific_cells(self):
        """分析特定儲存格的資料"""
        
        print("🔍 詳細資料庫分析")
        print("=" * 50)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 檢查A1儲存格 - 應該有"公共工程監造報表"
        print("1. 檢查A1儲存格 (應該有'公共工程監造報表'):")
        cursor.execute("""
            SELECT file_name, sheet_name, cell_value 
            FROM complete_cell_data 
            WHERE cell_address = 'A1' 
            ORDER BY file_name, sheet_name
        """)
        
        a1_results = cursor.fetchall()
        for file_name, sheet_name, cell_value in a1_results:
            print(f"  {file_name} - {sheet_name}: '{cell_value}'")
        
        # 檢查H5儲存格 - 預定完工日期
        print("\n2. 檢查H5儲存格 (預定完工日期):")
        cursor.execute("""
            SELECT file_name, sheet_name, cell_value 
            FROM complete_cell_data 
            WHERE cell_address = 'H5' 
            ORDER BY file_name, sheet_name
        """)
        
        h5_results = cursor.fetchall()
        for file_name, sheet_name, cell_value in h5_results:
            print(f"  {file_name} - {sheet_name}: '{cell_value}'")
        
        # 檢查B5, D6, I6儲存格
        print("\n3. 檢查B5, D6, I6儲存格:")
        for cell_addr in ['B5', 'D6', 'I6']:
            cursor.execute("""
                SELECT file_name, sheet_name, cell_value 
                FROM complete_cell_data 
                WHERE cell_address = ? 
                ORDER BY file_name, sheet_name
            """, (cell_addr,))
            
            results = cursor.fetchall()
            print(f"  {cell_addr}:")
            for file_name, sheet_name, cell_value in results:
                print(f"    {file_name} - {sheet_name}: '{cell_value}'")
        
        # 檢查B6儲存格 - 變更次數
        print("\n4. 檢查B6儲存格 (變更次數):")
        cursor.execute("""
            SELECT file_name, sheet_name, cell_value 
            FROM complete_cell_data 
            WHERE cell_address = 'B6' 
            ORDER BY file_name, sheet_name
        """)
        
        b6_results = cursor.fetchall()
        for file_name, sheet_name, cell_value in b6_results:
            print(f"  {file_name} - {sheet_name}: '{cell_value}'")
        
        # 檢查H5的字體資訊
        print("\n5. 檢查H5的字體資訊:")
        cursor.execute("""
            SELECT file_name, sheet_name, font_info 
            FROM complete_cell_data 
            WHERE cell_address = 'H5' 
            ORDER BY file_name, sheet_name
        """)
        
        h5_font_results = cursor.fetchall()
        for file_name, sheet_name, font_info in h5_font_results:
            try:
                font_data = json.loads(font_info)
                print(f"  {file_name} - {sheet_name}:")
                print(f"    字體: {font_data.get('name', 'N/A')}")
                print(f"    大小: {font_data.get('size', 'N/A')}")
                print(f"    粗體: {font_data.get('bold', 'N/A')}")
            except:
                print(f"  {file_name} - {sheet_name}: 字體資訊解析失敗")
        
        # 檢查契約變更資料
        print("\n6. 檢查契約變更資料:")
        cursor.execute("SELECT * FROM contract_versions ORDER BY start_date")
        contract_results = cursor.fetchall()
        
        print("  契約版本:")
        for row in contract_results[:5]:  # 只顯示前5筆
            print(f"    {row[1]}: {row[2]} ~ {row[3]}, 金額: {row[4]}")
        
        # 檢查所有可用的工作表
        print("\n7. 檢查所有可用的工作表:")
        cursor.execute("""
            SELECT DISTINCT file_name, sheet_name, COUNT(*) as cell_count
            FROM complete_cell_data 
            GROUP BY file_name, sheet_name
            ORDER BY file_name, sheet_name
        """)
        
        sheet_results = cursor.fetchall()
        for file_name, sheet_name, cell_count in sheet_results:
            print(f"  {file_name} - {sheet_name}: {cell_count} 個儲存格")
        
        conn.close()
    
    def check_template_structure(self, file_name: str, sheet_name: str):
        """檢查特定範本的結構"""
        
        print(f"\n🔍 檢查範本結構: {file_name} - {sheet_name}")
        print("-" * 50)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 獲取該範本的所有儲存格
        cursor.execute("""
            SELECT cell_address, cell_value 
            FROM complete_cell_data 
            WHERE file_name = ? AND sheet_name = ?
            AND cell_value IS NOT NULL AND cell_value != ''
            ORDER BY cell_address
        """, (file_name, sheet_name))
        
        cells = cursor.fetchall()
        
        print(f"有內容的儲存格 ({len(cells)} 個):")
        for cell_address, cell_value in cells[:20]:  # 只顯示前20個
            print(f"  {cell_address}: '{cell_value}'")
        
        if len(cells) > 20:
            print(f"  ... 還有 {len(cells) - 20} 個儲存格")
        
        conn.close()

def main():
    """主程式"""
    
    analyzer = DetailedDatabaseAnalysis()
    analyzer.analyze_specific_cells()
    
    # 檢查具體的範本結構
    print("\n" + "=" * 50)
    analyzer.check_template_structure(
        "2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_月報表.xlsx", 
        "月報表"
    )

if __name__ == '__main__':
    main()