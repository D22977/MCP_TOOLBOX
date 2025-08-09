#!/usr/bin/env python3
"""
資料庫範本比對工具
比對生成的Excel檔案與資料庫中的範本資料，找出差異
"""

import sqlite3
import json
import openpyxl
from pathlib import Path
from typing import Dict, Any, List, Tuple
import os

class DatabaseTemplateComparison:
    """資料庫範本比對器"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_path = db_path
    
    def compare_file_with_database(self, excel_file: str) -> Dict[str, Any]:
        """比對Excel檔案與資料庫範本資料"""
        
        print(f"🔍 比對檔案與資料庫範本資料")
        print(f"檔案: {excel_file}")
        print("=" * 50)
        
        if not os.path.exists(excel_file):
            return {'error': f'檔案不存在: {excel_file}'}
        
        # 載入Excel檔案
        try:
            workbook = openpyxl.load_workbook(excel_file)
            worksheet = workbook.active
            sheet_name = worksheet.title
            
            print(f"📋 工作表: {sheet_name}")
            
        except Exception as e:
            return {'error': f'無法載入Excel檔案: {e}'}
        
        # 從資料庫載入範本資料
        template_data = self._load_template_data_from_db()
        
        if not template_data:
            return {'error': '資料庫中沒有範本資料'}
        
        print(f"📊 資料庫範本資料: {len(template_data)} 個檔案")
        
        # 分析檔案內容
        file_analysis = self._analyze_excel_file(worksheet)
        
        # 尋找最匹配的範本
        best_match = self._find_best_template_match(file_analysis, template_data)
        
        if not best_match:
            return {'error': '找不到匹配的範本'}
        
        print(f"🎯 最佳匹配範本: {best_match['file_name']} - {best_match['sheet_name']}")
        
        # 詳細比對
        comparison_result = self._detailed_comparison(file_analysis, best_match)
        
        return {
            'success': True,
            'file_name': os.path.basename(excel_file),
            'sheet_name': sheet_name,
            'matched_template': {
                'file_name': best_match['file_name'],
                'sheet_name': best_match['sheet_name']
            },
            'comparison': comparison_result
        }
    
    def _load_template_data_from_db(self) -> List[Dict]:
        """從資料庫載入範本資料"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 檢查是否有complete_cell_data表格
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='complete_cell_data'")
        if cursor.fetchone():
            # 使用complete_cell_data表格
            cursor.execute("""
                SELECT file_name, sheet_name, COUNT(*) as cell_count
                FROM complete_cell_data 
                GROUP BY file_name, sheet_name
                ORDER BY cell_count DESC
            """)
            
            template_files = cursor.fetchall()
            template_data = []
            
            for file_name, sheet_name, cell_count in template_files:
                # 載入該範本的詳細資料
                cursor.execute("""
                    SELECT cell_address, cell_value, font_info, fill_info, 
                           border_info, alignment_info, is_merged
                    FROM complete_cell_data 
                    WHERE file_name = ? AND sheet_name = ?
                    ORDER BY cell_address
                """, (file_name, sheet_name))
                
                cells = cursor.fetchall()
                
                template_data.append({
                    'file_name': file_name,
                    'sheet_name': sheet_name,
                    'cell_count': cell_count,
                    'cells': cells
                })
        
        else:
            # 使用其他表格
            cursor.execute("""
                SELECT source_file_name, sheet_name, cell_data
                FROM report_data 
                WHERE cell_data IS NOT NULL
            """)
            
            results = cursor.fetchall()
            template_data = []
            
            for file_name, sheet_name, cell_data in results:
                try:
                    cells_dict = json.loads(cell_data)
                    template_data.append({
                        'file_name': file_name,
                        'sheet_name': sheet_name,
                        'cell_count': len(cells_dict),
                        'cells_dict': cells_dict
                    })
                except:
                    continue
        
        conn.close()
        return template_data
    
    def _analyze_excel_file(self, worksheet) -> Dict[str, Any]:
        """分析Excel檔案內容"""
        
        analysis = {
            'cells': {},
            'cell_count': 0,
            'content_cells': 0,
            'formatted_cells': 0,
            'key_content': []
        }
        
        for row in worksheet.iter_rows():
            for cell in row:
                if cell.value is None and not cell.has_style:
                    continue
                
                analysis['cell_count'] += 1
                
                cell_info = {
                    'address': cell.coordinate,
                    'value': str(cell.value) if cell.value is not None else None,
                    'has_content': cell.value is not None,
                    'has_style': cell.has_style
                }
                
                if cell.value is not None:
                    analysis['content_cells'] += 1
                    
                    # 記錄關鍵內容
                    if isinstance(cell.value, str) and len(cell.value) > 3:
                        analysis['key_content'].append({
                            'address': cell.coordinate,
                            'content': cell.value[:50]  # 只取前50字元
                        })
                
                if cell.has_style:
                    analysis['formatted_cells'] += 1
                
                analysis['cells'][cell.coordinate] = cell_info
        
        return analysis
    
    def _find_best_template_match(self, file_analysis: Dict, template_data: List[Dict]) -> Dict:
        """尋找最佳匹配的範本"""
        
        best_match = None
        best_score = 0
        
        for template in template_data:
            score = 0
            
            # 基於儲存格數量的相似度
            file_cell_count = file_analysis['cell_count']
            template_cell_count = template['cell_count']
            
            if template_cell_count > 0:
                size_similarity = min(file_cell_count, template_cell_count) / max(file_cell_count, template_cell_count)
                score += size_similarity * 30
            
            # 基於內容匹配的相似度
            if 'cells' in template:
                # complete_cell_data格式
                content_matches = 0
                for cell_data in template['cells']:
                    cell_address, cell_value = cell_data[0], cell_data[1]
                    if cell_address in file_analysis['cells']:
                        file_cell = file_analysis['cells'][cell_address]
                        if file_cell['value'] == cell_value:
                            content_matches += 1
                
                if template_cell_count > 0:
                    content_similarity = content_matches / template_cell_count
                    score += content_similarity * 70
            
            elif 'cells_dict' in template:
                # report_data格式
                content_matches = 0
                for cell_address, cell_data in template['cells_dict'].items():
                    if cell_address in file_analysis['cells']:
                        file_cell = file_analysis['cells'][cell_address]
                        template_value = cell_data.get('value')
                        if file_cell['value'] == template_value:
                            content_matches += 1
                
                if template_cell_count > 0:
                    content_similarity = content_matches / template_cell_count
                    score += content_similarity * 70
            
            if score > best_score:
                best_score = score
                best_match = template
        
        print(f"🎯 最佳匹配分數: {best_score:.1f}")
        return best_match
    
    def _detailed_comparison(self, file_analysis: Dict, template: Dict) -> Dict[str, Any]:
        """詳細比對分析"""
        
        comparison = {
            'total_cells_file': file_analysis['cell_count'],
            'total_cells_template': template['cell_count'],
            'content_matches': 0,
            'content_differences': [],
            'missing_in_file': [],
            'extra_in_file': [],
            'format_issues': []
        }
        
        if 'cells' in template:
            # complete_cell_data格式的比對
            template_cells = {}
            for cell_data in template['cells']:
                cell_address = cell_data[0]
                cell_value = cell_data[1]
                template_cells[cell_address] = {
                    'value': cell_value,
                    'font_info': cell_data[2] if len(cell_data) > 2 else '{}',
                    'fill_info': cell_data[3] if len(cell_data) > 3 else '{}',
                    'border_info': cell_data[4] if len(cell_data) > 4 else '{}',
                    'alignment_info': cell_data[5] if len(cell_data) > 5 else '{}'
                }
            
            # 比對每個儲存格
            for address, template_cell in template_cells.items():
                if address in file_analysis['cells']:
                    file_cell = file_analysis['cells'][address]
                    
                    if file_cell['value'] == template_cell['value']:
                        comparison['content_matches'] += 1
                    else:
                        comparison['content_differences'].append({
                            'address': address,
                            'file_value': file_cell['value'],
                            'template_value': template_cell['value']
                        })
                else:
                    comparison['missing_in_file'].append({
                        'address': address,
                        'template_value': template_cell['value']
                    })
            
            # 檢查檔案中多出的儲存格
            for address, file_cell in file_analysis['cells'].items():
                if address not in template_cells and file_cell['has_content']:
                    comparison['extra_in_file'].append({
                        'address': address,
                        'file_value': file_cell['value']
                    })
        
        # 計算準確率
        total_template_cells = template['cell_count']
        if total_template_cells > 0:
            comparison['content_accuracy'] = comparison['content_matches'] / total_template_cells * 100
        else:
            comparison['content_accuracy'] = 0
        
        return comparison
    
    def generate_comparison_report(self, comparison_result: Dict) -> str:
        """生成比對報告"""
        
        if not comparison_result.get('success'):
            return f"❌ 比對失敗: {comparison_result.get('error', '未知錯誤')}"
        
        report = []
        report.append("📊 資料庫範本比對報告")
        report.append("=" * 50)
        
        # 基本資訊
        report.append(f"📁 檔案: {comparison_result['file_name']}")
        report.append(f"📋 工作表: {comparison_result['sheet_name']}")
        report.append(f"🎯 匹配範本: {comparison_result['matched_template']['file_name']} - {comparison_result['matched_template']['sheet_name']}")
        
        # 比對統計
        comp = comparison_result['comparison']
        report.append(f"\n📊 比對統計:")
        report.append(f"  檔案儲存格數: {comp['total_cells_file']}")
        report.append(f"  範本儲存格數: {comp['total_cells_template']}")
        report.append(f"  內容匹配數: {comp['content_matches']}")
        report.append(f"  內容準確率: {comp['content_accuracy']:.1f}%")
        
        # 差異分析
        if comp['content_differences']:
            report.append(f"\n❌ 內容差異 ({len(comp['content_differences'])} 個):")
            for diff in comp['content_differences'][:10]:  # 只顯示前10個
                report.append(f"  {diff['address']}: '{diff['file_value']}' ≠ '{diff['template_value']}'")
            
            if len(comp['content_differences']) > 10:
                report.append(f"  ... 還有 {len(comp['content_differences']) - 10} 個差異")
        
        if comp['missing_in_file']:
            report.append(f"\n⚠️ 檔案中缺失 ({len(comp['missing_in_file'])} 個):")
            for missing in comp['missing_in_file'][:5]:  # 只顯示前5個
                report.append(f"  {missing['address']}: '{missing['template_value']}'")
        
        if comp['extra_in_file']:
            report.append(f"\n➕ 檔案中多出 ({len(comp['extra_in_file'])} 個):")
            for extra in comp['extra_in_file'][:5]:  # 只顯示前5個
                report.append(f"  {extra['address']}: '{extra['file_value']}'")
        
        # 評分
        accuracy = comp['content_accuracy']
        if accuracy >= 95:
            grade = "A+ (優秀)"
        elif accuracy >= 90:
            grade = "A (良好)"
        elif accuracy >= 80:
            grade = "B (普通)"
        elif accuracy >= 70:
            grade = "C (需改進)"
        else:
            grade = "D (不合格)"
        
        report.append(f"\n🎯 評分: {accuracy:.1f}% - {grade}")
        
        return "\n".join(report)

def main():
    """主程式"""
    
    # 比對最終創建的範本檔案
    import glob
    final_templates = glob.glob("excel_report_converter/output/final_supervision_template_*_filled.xlsx")
    
    if final_templates:
        target_file = max(final_templates, key=lambda x: Path(x).stat().st_mtime)
        print(f"📁 使用最終範本: {target_file}")
    else:
        # 備選方案
        new_templates = glob.glob("excel_report_converter/output/correct_supervision_template_*_filled.xlsx")
        if new_templates:
            target_file = max(new_templates, key=lambda x: Path(x).stat().st_mtime)
            print(f"📁 使用新創建的範本: {target_file}")
        else:
            target_file = "excel_report_converter/output/fixed_supervision_template.xlsx"
            print(f"📁 使用原始正確範本: {target_file}")
    
    db_path = "excel_report_converter/excel_reports.db"
    
    comparator = DatabaseTemplateComparison(db_path)
    result = comparator.compare_file_with_database(target_file)
    
    report = comparator.generate_comparison_report(result)
    print(report)
    
    # 儲存報告
    report_file = "excel_report_converter/output/correct_template_analysis_report.txt"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n💾 報告已儲存至: {report_file}")

if __name__ == '__main__':
    main()