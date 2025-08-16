#!/usr/bin/env python3
"""
分析資料庫中的實際資料格式
檢查B7, D7, I6等關鍵欄位的格式問題
"""

import sqlite3
import json
from collections import defaultdict

class DatabaseFormatAnalyzer:
    """資料庫格式分析器"""
    
    def __init__(self):
        self.db_path = "excel_report_converter/excel_reports.db"
        
    def analyze_key_formats(self):
        """分析關鍵欄位的格式"""
        
        print("🔍 分析資料庫中關鍵欄位的實際格式")
        print("=" * 60)
        
        # 關鍵欄位分析
        key_cells = {
            'B7': '預定進度(%)',
            'D7': '實際進度(%)', 
            'I6': '契約金額(應該有"元")',
            'A10': '施工進度(應該是變動內容)',
            'A13': '監督內容',
            'A17': '查核內容',
            'A22': '安全檢查',
            'A25': '其他事項'
        }
        
        results = {}
        
        for cell, description in key_cells.items():
            print(f"\n📊 分析 {cell} ({description}):")
            cell_data = self._analyze_cell_format(cell)
            results[cell] = cell_data
            self._display_cell_analysis(cell, cell_data)
        
        # 分析固定vs變動格式
        print(f"\n🔍 分析固定格式 vs 變動格式:")
        fixed_variable_analysis = self._analyze_fixed_vs_variable()
        
        # 儲存分析結果
        self._save_format_analysis(results, fixed_variable_analysis)
        
        return results
    
    def _analyze_cell_format(self, cell_address):
        """分析單個儲存格的格式"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 查詢該儲存格在所有監造檔案中的值
            cursor.execute("""
                SELECT sheet_name, cell_value, file_name
                FROM complete_cell_data 
                WHERE cell_address = ?
                AND file_name LIKE '%(i)%'
                AND cell_value IS NOT NULL
                AND cell_value != ''
                ORDER BY sheet_name
                LIMIT 20
            """, (cell_address,))
            
            results = cursor.fetchall()
            conn.close()
            
            # 分析格式模式
            values = [result[1] for result in results]
            unique_values = list(set(values))
            
            return {
                'total_records': len(results),
                'unique_values': len(unique_values),
                'sample_values': unique_values[:10],
                'all_records': results[:10],
                'is_consistent': len(unique_values) == 1,
                'format_analysis': self._analyze_value_formats(unique_values)
            }
            
        except Exception as e:
            print(f"❌ 分析失敗: {e}")
            return {}
    
    def _analyze_value_formats(self, values):
        """分析值的格式模式"""
        
        format_patterns = {
            'has_percent': 0,
            'has_currency': 0,
            'is_numeric': 0,
            'is_text': 0,
            'is_empty_like': 0
        }
        
        for value in values:
            value_str = str(value).strip()
            
            if '%' in value_str:
                format_patterns['has_percent'] += 1
            if '元' in value_str or 'NT$' in value_str:
                format_patterns['has_currency'] += 1
            if value_str.replace('.', '').replace(',', '').isdigit():
                format_patterns['is_numeric'] += 1
            if len(value_str) > 10:
                format_patterns['is_text'] += 1
            if value_str in ['', '0', 'None', 'null']:
                format_patterns['is_empty_like'] += 1
        
        return format_patterns
    
    def _display_cell_analysis(self, cell, data):
        """顯示儲存格分析結果"""
        
        if not data:
            print(f"  ❌ 無資料")
            return
        
        print(f"  📊 總記錄: {data['total_records']}")
        print(f"  🔢 唯一值: {data['unique_values']}")
        print(f"  🎯 一致性: {'✅ 固定' if data['is_consistent'] else '❌ 變動'}")
        
        print(f"  📋 範例值:")
        for i, value in enumerate(data['sample_values'][:5], 1):
            value_display = str(value)[:50] + "..." if len(str(value)) > 50 else str(value)
            print(f"    {i}. {value_display}")
        
        # 格式分析
        formats = data['format_analysis']
        print(f"  🎨 格式分析:")
        if formats['has_percent'] > 0:
            print(f"    📊 百分比格式: {formats['has_percent']} 個")
        if formats['has_currency'] > 0:
            print(f"    💰 貨幣格式: {formats['has_currency']} 個")
        if formats['is_numeric'] > 0:
            print(f"    🔢 純數字: {formats['is_numeric']} 個")
        if formats['is_text'] > 0:
            print(f"    📝 文字內容: {formats['is_text']} 個")
    
    def _analyze_fixed_vs_variable(self):
        """分析固定格式 vs 變動格式"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 分析所有儲存格的變動情況
            cursor.execute("""
                SELECT cell_address, COUNT(DISTINCT cell_value) as unique_count, COUNT(*) as total_count
                FROM complete_cell_data 
                WHERE file_name LIKE '%(i)%'
                AND cell_value IS NOT NULL
                AND cell_value != ''
                GROUP BY cell_address
                HAVING total_count >= 5
                ORDER BY unique_count, cell_address
            """)
            
            results = cursor.fetchall()
            conn.close()
            
            # 分類
            fixed_cells = []      # 固定格式 (只有1個值)
            stable_cells = []     # 穩定格式 (2-3個值)
            variable_cells = []   # 變動格式 (4+個值)
            
            for cell_address, unique_count, total_count in results:
                consistency_rate = 1 / unique_count if unique_count > 0 else 0
                
                cell_info = {
                    'cell': cell_address,
                    'unique_count': unique_count,
                    'total_count': total_count,
                    'consistency_rate': consistency_rate
                }
                
                if unique_count == 1:
                    fixed_cells.append(cell_info)
                elif unique_count <= 3:
                    stable_cells.append(cell_info)
                else:
                    variable_cells.append(cell_info)
            
            print(f"🔒 固定格式 ({len(fixed_cells)} 個): 只有1個值")
            for cell in fixed_cells[:10]:
                print(f"  {cell['cell']}: {cell['total_count']} 筆記錄")
            
            print(f"\n📝 穩定格式 ({len(stable_cells)} 個): 2-3個值")
            for cell in stable_cells[:10]:
                print(f"  {cell['cell']}: {cell['unique_count']} 種值, {cell['total_count']} 筆記錄")
            
            print(f"\n🔄 變動格式 ({len(variable_cells)} 個): 4+個值")
            for cell in variable_cells[:10]:
                print(f"  {cell['cell']}: {cell['unique_count']} 種值, {cell['total_count']} 筆記錄")
            
            return {
                'fixed_cells': fixed_cells,
                'stable_cells': stable_cells,
                'variable_cells': variable_cells
            }
            
        except Exception as e:
            print(f"❌ 分析失敗: {e}")
            return {}
    
    def _save_format_analysis(self, results, fixed_variable_analysis):
        """儲存格式分析結果"""
        
        analysis_data = {
            'analysis_time': '2025-08-13T12:00:00',
            'key_cells_analysis': results,
            'fixed_variable_analysis': fixed_variable_analysis,
            'summary': {
                'total_analyzed_cells': len(results),
                'fixed_cells_count': len(fixed_variable_analysis.get('fixed_cells', [])),
                'stable_cells_count': len(fixed_variable_analysis.get('stable_cells', [])),
                'variable_cells_count': len(fixed_variable_analysis.get('variable_cells', []))
            }
        }
        
        output_file = "excel_report_converter/output/analysis/database_format_analysis.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(analysis_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 格式分析結果已儲存: {output_file}")

def main():
    """主函數"""
    
    analyzer = DatabaseFormatAnalyzer()
    results = analyzer.analyze_key_formats()
    
    print(f"\n💡 關鍵發現:")
    print(f"1. 檢查B7, D7是否有百分比格式")
    print(f"2. 檢查I6是否有'元'字")
    print(f"3. 檢查A10是否應該是空格")
    print(f"4. 確認哪些是固定格式，哪些是變動格式")

if __name__ == '__main__':
    main()