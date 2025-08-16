#!/usr/bin/env python3
"""
列印格式分析器
分析營造報表動態內容的列印格式需求
"""

import sqlite3
import openpyxl
from datetime import date
from typing import Dict, List, Any, Tuple
import json

class PrintFormatAnalyzer:
    """列印格式分析器"""
    
    def __init__(self, db_path: str = "excel_report_converter/excel_reports.db"):
        self.db_path = db_path
        
        # 列印格式規則
        self.print_rules = {
            'small_content': {    # ≤30列
                'scale': 100,
                'page_breaks': [],
                'description': '正常大小列印'
            },
            'medium_content': {   # 31-60列
                'scale': 85,
                'page_breaks': [30],
                'description': '縮小到85%，30列分頁'
            },
            'large_content': {    # 61-100列
                'scale': 75,
                'page_breaks': [40, 80],
                'description': '縮小到75%，40列分頁'
            },
            'extra_large_content': {  # >100列
                'scale': 65,
                'page_breaks': [50, 100, 150],
                'description': '縮小到65%，50列分頁'
            }
        }
    
    def analyze_construction_print_requirements(self, target_date: date) -> Dict[str, Any]:
        """分析營造報表的列印需求"""
        
        print(f"🖨️ 分析營造報表列印需求: {target_date}")
        
        # 1. 分析內容行數
        content_rows = self._count_construction_content_rows(target_date)
        
        # 2. 確定列印規則
        print_rule = self._determine_print_rule(content_rows)
        
        # 3. 分析頁面分割需求
        page_analysis = self._analyze_page_breaks(target_date, content_rows)
        
        # 4. 生成列印建議
        recommendations = self._generate_print_recommendations(content_rows, print_rule, page_analysis)
        
        result = {
            'target_date': target_date.isoformat(),
            'content_rows': content_rows,
            'print_rule': print_rule,
            'page_analysis': page_analysis,
            'recommendations': recommendations
        }
        
        self._display_analysis_results(result)
        return result
    
    def _count_construction_content_rows(self, target_date: date) -> int:
        """計算營造內容的行數"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 構建工作表名稱
            weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
            weekday = weekdays[target_date.weekday()]
            sheet_name = f"{target_date.strftime('%Y-%m-%d')}({weekday})"
            
            # 查詢A10以下的內容行數
            cursor.execute("""
                SELECT MAX(CAST(SUBSTR(cell_address, 2) AS INTEGER)) as max_row
                FROM complete_cell_data 
                WHERE file_name LIKE '%(c)%' 
                AND sheet_name = ?
                AND cell_address LIKE 'A%'
                AND CAST(SUBSTR(cell_address, 2) AS INTEGER) >= 10
                AND cell_value IS NOT NULL
                AND cell_value != ''
            """, (sheet_name,))
            
            result = cursor.fetchone()
            max_row = result[0] if result and result[0] else 10
            
            content_rows = max_row - 9  # A10開始，所以減9
            
            conn.close()
            return content_rows
            
        except Exception as e:
            print(f"  ❌ 計算內容行數失敗: {e}")
            return 0
    
    def _determine_print_rule(self, content_rows: int) -> Dict[str, Any]:
        """確定列印規則"""
        
        if content_rows <= 30:
            return self.print_rules['small_content']
        elif content_rows <= 60:
            return self.print_rules['medium_content']
        elif content_rows <= 100:
            return self.print_rules['large_content']
        else:
            return self.print_rules['extra_large_content']
    
    def _analyze_page_breaks(self, target_date: date, content_rows: int) -> Dict[str, Any]:
        """分析頁面分割需求"""
        
        # 標準A4頁面可容納約40-50列
        standard_page_rows = 45
        
        total_pages = (content_rows + standard_page_rows - 1) // standard_page_rows
        
        # 計算最佳分頁點
        optimal_breaks = []
        for page in range(1, total_pages):
            break_point = page * standard_page_rows + 10  # A10開始
            optimal_breaks.append(break_point)
        
        return {
            'total_pages': total_pages,
            'standard_page_rows': standard_page_rows,
            'optimal_breaks': optimal_breaks,
            'break_positions': [f'A{row}' for row in optimal_breaks]
        }
    
    def _generate_print_recommendations(self, content_rows: int, print_rule: Dict, page_analysis: Dict) -> List[str]:
        """生成列印建議"""
        
        recommendations = []
        
        # 基本建議
        recommendations.append(f"內容行數: {content_rows} 列")
        recommendations.append(f"建議縮放: {print_rule['scale']}%")
        recommendations.append(f"列印策略: {print_rule['description']}")
        
        # 分頁建議
        if page_analysis['total_pages'] > 1:
            recommendations.append(f"預計頁數: {page_analysis['total_pages']} 頁")
            recommendations.append(f"建議分頁點: {', '.join(page_analysis['break_positions'])}")
        
        # 特殊建議
        if content_rows > 100:
            recommendations.append("⚠️ 內容過多，建議考慮分割報表")
        elif content_rows < 10:
            recommendations.append("ℹ️ 內容較少，可使用標準列印格式")
        
        return recommendations
    
    def _display_analysis_results(self, result: Dict[str, Any]):
        """顯示分析結果"""
        
        print(f"\n📊 列印格式分析結果:")
        print(f"  📅 目標日期: {result['target_date']}")
        print(f"  📏 內容行數: {result['content_rows']} 列")
        print(f"  🖨️ 建議縮放: {result['print_rule']['scale']}%")
        print(f"  📄 預計頁數: {result['page_analysis']['total_pages']} 頁")
        
        print(f"\n💡 列印建議:")
        for i, rec in enumerate(result['recommendations'], 1):
            print(f"  {i}. {rec}")
    
    def create_dynamic_print_settings(self, workbook: openpyxl.Workbook, content_rows: int):
        """創建動態列印設定"""
        
        print(f"🖨️ 應用動態列印設定 ({content_rows} 列內容)")
        
        # 確定列印規則
        print_rule = self._determine_print_rule(content_rows)
        
        # 應用列印設定到所有工作表
        for ws in workbook.worksheets:
            # 設定縮放比例
            ws.page_setup.scale = print_rule['scale']
            
            # 設定分頁符
            for break_row in print_rule['page_breaks']:
                if break_row < ws.max_row:
                    ws.row_breaks.append(break_row)
            
            # 設定頁面方向 (內容多時使用橫向)
            if content_rows > 60:
                ws.page_setup.orientation = 'landscape'
            else:
                ws.page_setup.orientation = 'portrait'
            
            # 設定邊距
            ws.page_margins.left = 0.5
            ws.page_margins.right = 0.5
            ws.page_margins.top = 0.75
            ws.page_margins.bottom = 0.75
        
        print(f"  ✅ 列印設定應用完成")
        print(f"    縮放比例: {print_rule['scale']}%")
        print(f"    分頁點: {print_rule['page_breaks']}")
        print(f"    頁面方向: {'橫向' if content_rows > 60 else '直向'}")

def main():
    """測試列印格式分析器"""
    
    print("🧪 測試列印格式分析器")
    print("=" * 50)
    
    analyzer = PrintFormatAnalyzer()
    
    # 測試不同日期的列印需求
    test_dates = [
        date(2024, 2, 1),   # 快照日期
        date(2024, 2, 10),  # 一般日期
        date(2024, 2, 15)   # 快照日期
    ]
    
    for test_date in test_dates:
        print(f"\n{'='*20} {test_date} {'='*20}")
        result = analyzer.analyze_construction_print_requirements(test_date)
    
    print(f"\n✅ 列印格式分析完成！")

if __name__ == "__main__":
    main()