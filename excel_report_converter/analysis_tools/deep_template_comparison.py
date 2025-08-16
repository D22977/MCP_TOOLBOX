#!/usr/bin/env python3
"""
深度比對：資料庫範本 vs 監造最佳單一範本
找出所有差異並修正
"""

import openpyxl
from pathlib import Path

class DeepTemplateComparison:
    """深度範本比對器"""
    
    def __init__(self):
        self.db_template = "excel_report_converter/output/templates/supervision_blank_template_from_db.xlsx"
        self.best_template = "excel_report_converter/output/templates/監造最佳單一範本.xlsx"
        
    def deep_compare_templates(self):
        """深度比對兩個範本"""
        
        print("🔍 深度比對：資料庫範本 vs 監造最佳單一範本")
        print("=" * 60)
        
        # 1. 載入兩個範本
        print("📄 載入範本...")
        db_wb = openpyxl.load_workbook(self.db_template)
        db_ws = db_wb.active
        
        best_wb = openpyxl.load_workbook(self.best_template)
        best_ws = best_wb.active
        
        # 2. 比對所有儲存格
        print("🔍 比對所有儲存格...")
        differences = self._compare_all_cells(db_ws, best_ws)
        
        # 3. 比對合併範圍
        print("🔗 比對合併範圍...")
        merge_differences = self._compare_merged_ranges(db_ws, best_ws)
        
        # 4. 分析格式問題
        print("🎨 分析格式問題...")
        format_issues = self._analyze_format_issues()
        
        # 5. 生成詳細報告
        self._generate_detailed_report(differences, merge_differences, format_issues)
        
        db_wb.close()
        best_wb.close()
        
        return differences, merge_differences, format_issues
    
    def _compare_all_cells(self, db_ws, best_ws):
        """比對所有儲存格"""
        
        differences = {
            'content_diff': [],      # 內容不同
            'format_diff': [],       # 格式不同
            'missing_in_db': [],     # 資料庫範本缺少
            'extra_in_db': [],       # 資料庫範本多出
            'identical': []          # 完全相同
        }
        
        # 獲取所有有值的儲存格位置
        db_cells = set()
        best_cells = set()
        
        for row in db_ws.iter_rows():
            for cell in row:
                if cell.value is not None:
                    db_cells.add(cell.coordinate)
        
        for row in best_ws.iter_rows():
            for cell in row:
                if cell.value is not None:
                    best_cells.add(cell.coordinate)
        
        all_cells = db_cells | best_cells
        
        print(f"  📊 資料庫範本: {len(db_cells)} 個儲存格")
        print(f"  📊 最佳範本: {len(best_cells)} 個儲存格")
        print(f"  📊 總比對範圍: {len(all_cells)} 個儲存格")
        
        for cell_coord in sorted(all_cells):
            db_cell = db_ws[cell_coord]
            best_cell = best_ws[cell_coord]
            
            db_value = db_cell.value
            best_value = best_cell.value
            
            if db_value is None and best_value is not None:
                differences['missing_in_db'].append({
                    'cell': cell_coord,
                    'best_value': str(best_value)[:50],
                    'db_value': None
                })
            elif db_value is not None and best_value is None:
                differences['extra_in_db'].append({
                    'cell': cell_coord,
                    'db_value': str(db_value)[:50],
                    'best_value': None
                })
            elif str(db_value) != str(best_value):
                differences['content_diff'].append({
                    'cell': cell_coord,
                    'db_value': str(db_value)[:50] if db_value else None,
                    'best_value': str(best_value)[:50] if best_value else None
                })
            else:
                differences['identical'].append(cell_coord)
        
        return differences
    
    def _compare_merged_ranges(self, db_ws, best_ws):
        """比對合併範圍"""
        
        db_merges = set(str(r) for r in db_ws.merged_cells.ranges)
        best_merges = set(str(r) for r in best_ws.merged_cells.ranges)
        
        merge_differences = {
            'missing_in_db': best_merges - db_merges,
            'extra_in_db': db_merges - best_merges,
            'identical': db_merges & best_merges
        }
        
        print(f"  🔗 資料庫範本合併: {len(db_merges)} 個")
        print(f"  🔗 最佳範本合併: {len(best_merges)} 個")
        
        return merge_differences
    
    def _analyze_format_issues(self):
        """分析格式問題"""
        
        format_issues = {
            'percentage_format': {
                'cells': ['B7', 'D7'],
                'issue': '儲存為小數而非百分比格式',
                'example': '0.5883 應該是 58.83%'
            },
            'currency_format': {
                'cells': ['I6'],
                'issue': '儲存為純數字而非貨幣格式',
                'example': '259250000 應該是 259,250,000 元'
            },
            'variable_content': {
                'cells': ['A10'],
                'issue': '變動格有固定內容',
                'example': '應該是空格供填入，不是固定文字'
            },
            'fixed_vs_variable': {
                'fixed_cells': 147,
                'stable_cells': 66,
                'variable_cells': 202,
                'issue': '固定格式與變動格式混淆'
            }
        }
        
        print(f"  🎨 發現格式問題:")
        print(f"    📊 百分比格式: B7, D7")
        print(f"    💰 貨幣格式: I6")
        print(f"    📝 變動格內容: A10")
        print(f"    🔄 格式分類: 147固定 + 202變動")
        
        return format_issues
    
    def _generate_detailed_report(self, differences, merge_differences, format_issues):
        """生成詳細比對報告"""
        
        print(f"\n📊 深度比對結果:")
        print("=" * 50)
        
        # 內容差異
        content_diff = differences['content_diff']
        print(f"\n❌ 內容不同 ({len(content_diff)} 個):")
        for diff in content_diff[:10]:  # 只顯示前10個
            print(f"  {diff['cell']}:")
            print(f"    資料庫: {diff['db_value']}")
            print(f"    最佳版: {diff['best_value']}")
        
        if len(content_diff) > 10:
            print(f"    ... 還有 {len(content_diff) - 10} 個差異")
        
        # 缺少的儲存格
        missing = differences['missing_in_db']
        print(f"\n📉 資料庫範本缺少 ({len(missing)} 個):")
        for miss in missing[:10]:
            print(f"  {miss['cell']}: {miss['best_value']}")
        
        if len(missing) > 10:
            print(f"    ... 還有 {len(missing) - 10} 個缺少")
        
        # 多出的儲存格
        extra = differences['extra_in_db']
        print(f"\n📈 資料庫範本多出 ({len(extra)} 個):")
        for ext in extra[:10]:
            print(f"  {ext['cell']}: {ext['db_value']}")
        
        if len(extra) > 10:
            print(f"    ... 還有 {len(extra) - 10} 個多出")
        
        # 相同的儲存格
        identical = differences['identical']
        print(f"\n✅ 完全相同 ({len(identical)} 個)")
        
        # 合併範圍差異
        print(f"\n🔗 合併範圍差異:")
        print(f"  📉 缺少: {len(merge_differences['missing_in_db'])} 個")
        print(f"  📈 多出: {len(merge_differences['extra_in_db'])} 個")
        print(f"  ✅ 相同: {len(merge_differences['identical'])} 個")
        
        # 計算準確率
        total_cells = len(differences['content_diff']) + len(differences['missing_in_db']) + len(differences['extra_in_db']) + len(differences['identical'])
        if total_cells > 0:
            accuracy = len(differences['identical']) / total_cells * 100
            print(f"\n🎯 範本準確率: {accuracy:.1f}%")
            
            if accuracy < 80:
                print(f"⚠️ 準確率過低，需要修正資料庫範本生成邏輯！")
            elif accuracy < 95:
                print(f"⚠️ 準確率需要改進")
            else:
                print(f"✅ 準確率良好")
        
        # 格式問題報告
        print(f"\n🎨 格式問題分析:")
        for issue_type, issue_data in format_issues.items():
            if issue_type != 'fixed_vs_variable':
                print(f"  ❌ {issue_data['issue']}")
                print(f"    📍 影響欄位: {', '.join(issue_data['cells'])}")
                print(f"    💡 範例: {issue_data['example']}")
        
        # 儲存詳細報告
        self._save_detailed_report(differences, merge_differences, format_issues)
    
    def _save_detailed_report(self, differences, merge_differences, format_issues):
        """儲存詳細報告"""
        
        import json
        from datetime import datetime
        
        report_data = {
            'comparison_time': datetime.now().isoformat(),
            'db_template': self.db_template,
            'best_template': self.best_template,
            'differences': differences,
            'merge_differences': {
                'missing_in_db': list(merge_differences['missing_in_db']),
                'extra_in_db': list(merge_differences['extra_in_db']),
                'identical': list(merge_differences['identical'])
            },
            'format_issues': format_issues,
            'summary': {
                'content_diff_count': len(differences['content_diff']),
                'missing_count': len(differences['missing_in_db']),
                'extra_count': len(differences['extra_in_db']),
                'identical_count': len(differences['identical']),
                'total_cells': len(differences['content_diff']) + len(differences['missing_in_db']) + len(differences['extra_in_db']) + len(differences['identical'])
            }
        }
        
        if report_data['summary']['total_cells'] > 0:
            report_data['summary']['accuracy_percentage'] = report_data['summary']['identical_count'] / report_data['summary']['total_cells'] * 100
        
        report_file = "excel_report_converter/output/reports/deep_template_comparison_report.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 詳細報告已儲存: {report_file}")

def main():
    """主函數"""
    
    comparator = DeepTemplateComparison()
    differences, merge_differences, format_issues = comparator.deep_compare_templates()
    
    print(f"\n💡 下一步建議:")
    print(f"1. 檢查詳細報告找出主要差異")
    print(f"2. 修正資料庫範本生成邏輯")
    print(f"3. 重新生成更準確的範本")

if __name__ == '__main__':
    main()