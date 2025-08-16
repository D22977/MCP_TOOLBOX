#!/usr/bin/env python3
"""
分析範本變動等級
讀取監造最佳單一範本，分析變動等級，與資料庫反向驗證
"""

import sqlite3
import openpyxl
from pathlib import Path
import re
from collections import defaultdict, Counter

class TemplateVariabilityAnalyzer:
    """範本變動等級分析器"""
    
    def __init__(self):
        self.db_path = "excel_report_converter/excel_reports.db"
        self.best_template = "excel_report_converter/templates/fixed_snapshot_template_20250812.xlsx"
        
    def analyze_template_variability_levels(self):
        """分析範本變動等級"""
        
        print("🔍 分析監造最佳單一範本變動等級")
        print("=" * 60)
        
        # 1. 讀取監造最佳單一範本內容
        template_content = self._read_best_template()
        
        # 2. 與資料庫進行反向驗證分析
        database_analysis = self._analyze_database_variability()
        
        # 3. 分析變動等級
        variability_levels = self._classify_variability_levels(template_content, database_analysis)
        
        # 4. 分析監造營造聯繫
        supervision_construction_links = self._analyze_supervision_construction_links()
        
        # 5. 輸出完整分析結果
        self._output_variability_analysis(variability_levels, supervision_construction_links)
        
        return variability_levels
    
    def _read_best_template(self):
        """讀取監造最佳單一範本內容"""
        
        print("�  讀取監造最佳單一範本...")
        
        if not Path(self.best_template).exists():
            print(f"❌ 範本檔案不存在: {self.best_template}")
            return {}
        
        try:
            wb = openpyxl.load_workbook(self.best_template)
            ws = wb.active
            
            template_content = {}
            
            # 讀取所有有值的儲存格
            for row in ws.iter_rows():
                for cell in row:
                    if cell.value is not None:
                        template_content[cell.coordinate] = {
                            'value': str(cell.value).strip(),
                            'font': cell.font.name if cell.font else None,
                            'size': cell.font.size if cell.font else None
                        }
            
            wb.close()
            
            print(f"  ✅ 讀取完成: {len(template_content)} 個儲存格")
            
            # 檢查A30~A34說明格
            a30_a34_cells = [f'A{i}' for i in range(30, 35)]
            found_explanation_cells = [cell for cell in a30_a34_cells if cell in template_content]
            
            if found_explanation_cells:
                print(f"  ✅ 找到說明格: {', '.join(found_explanation_cells)}")
            else:
                print(f"  ⚠️ A30~A34說明格未找到")
            
            return template_content
            
        except Exception as e:
            print(f"❌ 讀取範本失敗: {e}")
            return {}
    
    def _analyze_database_variability(self):
        """與資料庫進行反向驗證分析"""
        
        print("🔍 與資料庫進行反向驗證分析...")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 分析監造資料中每個位置的變動頻率
            cursor.execute("""
                SELECT cell_address, cell_value, COUNT(*) as frequency
                FROM complete_cell_data 
                WHERE file_name LIKE '%(i)%'
                AND cell_value IS NOT NULL
                AND cell_value != ''
                GROUP BY cell_address, cell_value
                ORDER BY cell_address, frequency DESC
            """)
            
            results = cursor.fetchall()
            
            # 統計每個位置的變動情況
            cell_variability = defaultdict(list)
            
            for cell_address, cell_value, frequency in results:
                cell_variability[cell_address].append({
                    'value': cell_value,
                    'frequency': frequency
                })
            
            conn.close()
            
            print(f"  📊 分析了 {len(cell_variability)} 個儲存格位置")
            
            return cell_variability
            
        except Exception as e:
            print(f"❌ 資料庫分析失敗: {e}")
            return {}
    
    def _classify_variability_levels(self, template_content, database_analysis):
        """分析變動等級"""
        
        print("📊 分析變動等級...")
        
        variability_levels = {
            'never_change': [],      # 🔒 不會變動 (固定標題、說明格)
            'rarely_change': [],     # 📝 不常變動 (A22安全檢查格式)
            'sometimes_change': [],  # 🔄 偶爾變動 (某些欄位標題)
            'always_change': []      # ⚡ 常常變動 (日期、數據、內容)
        }
        
        for cell_address, template_info in template_content.items():
            template_value = template_info['value']
            
            # 檢查資料庫中該位置的變動情況
            if cell_address in database_analysis:
                db_variations = database_analysis[cell_address]
                unique_values = len(db_variations)
                total_frequency = sum(var['frequency'] for var in db_variations)
                
                # 計算變動等級
                if unique_values == 1:
                    # 只有一個值 - 不會變動
                    variability_levels['never_change'].append({
                        'cell': cell_address,
                        'template_value': template_value,
                        'db_value': db_variations[0]['value'],
                        'frequency': db_variations[0]['frequency'],
                        'match': template_value == db_variations[0]['value']
                    })
                elif unique_values <= 3:
                    # 2-3個值 - 不常變動
                    variability_levels['rarely_change'].append({
                        'cell': cell_address,
                        'template_value': template_value,
                        'variations': unique_values,
                        'total_frequency': total_frequency,
                        'top_values': [var['value'] for var in db_variations[:3]]
                    })
                elif unique_values <= 10:
                    # 4-10個值 - 偶爾變動
                    variability_levels['sometimes_change'].append({
                        'cell': cell_address,
                        'template_value': template_value,
                        'variations': unique_values,
                        'total_frequency': total_frequency
                    })
                else:
                    # 超過10個值 - 常常變動
                    variability_levels['always_change'].append({
                        'cell': cell_address,
                        'template_value': template_value,
                        'variations': unique_values,
                        'total_frequency': total_frequency
                    })
            else:
                # 資料庫中沒有該位置 - 可能是範本特有的固定內容
                variability_levels['never_change'].append({
                    'cell': cell_address,
                    'template_value': template_value,
                    'db_value': None,
                    'frequency': 0,
                    'match': None,
                    'note': '範本特有內容'
                })
        
        return variability_levels
    
    def _analyze_supervision_construction_links(self):
        """分析監造營造聯繫"""
        
        print("🔗 分析監造營造聯繫...")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 找出相同日期的監造營造資料
            cursor.execute("""
                SELECT DISTINCT 
                    s.sheet_name,
                    s.cell_address,
                    s.cell_value as supervision_value,
                    c.cell_value as construction_value
                FROM complete_cell_data s
                JOIN complete_cell_data c ON s.sheet_name = c.sheet_name 
                    AND s.cell_address = c.cell_address
                WHERE s.file_name LIKE '%(i)%'
                AND c.file_name LIKE '%(c)%'
                AND s.cell_value != c.cell_value
                AND s.cell_value IS NOT NULL
                AND c.cell_value IS NOT NULL
                ORDER BY s.sheet_name, s.cell_address
                LIMIT 20
            """)
            
            links = cursor.fetchall()
            
            supervision_construction_links = []
            
            for sheet_name, cell_address, sup_value, con_value in links:
                links_info = {
                    'sheet': sheet_name,
                    'cell': cell_address,
                    'supervision_value': sup_value,
                    'construction_value': con_value,
                    'relationship': self._analyze_relationship(sup_value, con_value)
                }
                supervision_construction_links.append(links_info)
            
            conn.close()
            
            print(f"  📊 分析了 {len(supervision_construction_links)} 個監造營造聯繫")
            
            return supervision_construction_links
            
        except Exception as e:
            print(f"❌ 聯繫分析失敗: {e}")
            return []
    
    def _analyze_relationship(self, sup_value, con_value):
        """分析監造營造關係"""
        
        sup_str = str(sup_value)
        con_str = str(con_value)
        
        if sup_str == con_str:
            return 'identical'
        elif sup_str in con_str or con_str in sup_str:
            return 'contains'
        elif len(sup_str) > 20 and len(con_str) > 20:
            return 'different_content'
        else:
            return 'different_format'
    
    def _output_variability_analysis(self, variability_levels, supervision_construction_links):
        """輸出變動等級分析結果"""
        
        print("\\n� 變監造最佳單一範本變動等級分析結果")
        print("=" * 60)
        
        # 輸出各等級統計
        for level, items in variability_levels.items():
            level_names = {
                'never_change': '🔒 不會變動',
                'rarely_change': '📝 不常變動', 
                'sometimes_change': '🔄 偶爾變動',
                'always_change': '⚡ 常常變動'
            }
            
            print(f"\\n{level_names[level]} ({len(items)} 個):")
            
            for item in items[:5]:  # 只顯示前5個
                cell = item['cell']
                template_value = item['template_value'][:30] + "..." if len(item['template_value']) > 30 else item['template_value']
                
                if level == 'never_change':
                    match_status = "✅" if item.get('match') else "❌" if item.get('match') is not None else "🆕"
                    print(f"  {cell}: {template_value} {match_status}")
                else:
                    variations = item.get('variations', 0)
                    print(f"  {cell}: {template_value} ({variations} 種變化)")
        
        # 特別關注A22和A30~A34
        print("\\n🎯 重點欄位分析:")
        
        # A22分析
        a22_found = False
        for level, items in variability_levels.items():
            for item in items:
                if item['cell'] == 'A22':
                    level_names = {
                        'never_change': '不會變動',
                        'rarely_change': '不常變動', 
                        'sometimes_change': '偶爾變動',
                        'always_change': '常常變動'
                    }
                    print(f"  A22 (安全檢查): {level_names[level]}")
                    print(f"    範本值: {item['template_value'][:50]}...")
                    a22_found = True
                    break
            if a22_found:
                break
        
        # A30~A34分析
        explanation_cells = []
        for level, items in variability_levels.items():
            for item in items:
                if item['cell'].startswith('A3') and len(item['cell']) == 3:
                    try:
                        row_num = int(item['cell'][1:])
                        if 30 <= row_num <= 34:
                            explanation_cells.append((item['cell'], level, item['template_value']))
                    except:
                        pass
        
        if explanation_cells:
            print(f"  A30~A34 (說明格): 找到 {len(explanation_cells)} 個")
            for cell, level, value in explanation_cells:
                print(f"    {cell}: {value[:30]}...")
        else:
            print(f"  A30~A34 (說明格): ❌ 未找到")
        
        # 監造營造聯繫分析
        print("\\n🔗 監造營造聯繫分析:")
        if supervision_construction_links:
            relationship_counts = Counter(link['relationship'] for link in supervision_construction_links)
            for relationship, count in relationship_counts.items():
                print(f"  {relationship}: {count} 個")
            
            print("\\n  範例聯繫:")
            for link in supervision_construction_links[:3]:
                print(f"    {link['cell']}: {link['relationship']}")
                print(f"      監造: {link['supervision_value'][:30]}...")
                print(f"      營造: {link['construction_value'][:30]}...")
        else:
            print("  ❌ 未找到監造營造聯繫")
        
        # 儲存分析結果
        import json
        analysis_file = "excel_report_converter/output/template_variability_analysis.json"
        
        analysis_data = {
            'variability_levels': variability_levels,
            'supervision_construction_links': supervision_construction_links,
            'summary': {
                'never_change_count': len(variability_levels['never_change']),
                'rarely_change_count': len(variability_levels['rarely_change']),
                'sometimes_change_count': len(variability_levels['sometimes_change']),
                'always_change_count': len(variability_levels['always_change']),
                'total_cells': sum(len(items) for items in variability_levels.values()),
                'links_count': len(supervision_construction_links)
            }
        }
        
        with open(analysis_file, 'w', encoding='utf-8') as f:
            json.dump(analysis_data, f, ensure_ascii=False, indent=2)
        
        print(f"\\n💾 變動等級分析已儲存: {analysis_file}")
    
    def generate_corrected_template_filler(self, mapping_model):
        """生成修正的範本填充器"""
        
        print("\\n🔧 生成修正的範本填充器...")
        
        corrected_code = """#!/usr/bin/env python3
# 修正的範本填充器 - 基於變數映射模型

import sqlite3
import openpyxl
from datetime import datetime, date

class CorrectedTemplateFiller:
    def __init__(self):
        self.db_path = "excel_report_converter/excel_reports.db"
        
    def fill_single_day_template(self, worksheet, target_date: date):
        # 1. 建立固定結構
        self._create_fixed_structure(worksheet)
        # 2. 填入日期變數
        self._fill_daily_variables(worksheet, target_date)
        # 3. 填入專案變數
        self._fill_project_variables(worksheet)
        # 4. 填入進度變數
        self._fill_progress_variables(worksheet, target_date)
        
    def _create_fixed_structure(self, worksheet):
        worksheet['A1'] = '公共工程監造報表'
        worksheet['A3'] = '本日天氣：'
        worksheet['A4'] = '工程名稱：'
        worksheet['F3'] = '填報日期：'
        worksheet['F4'] = '工程地點：'
        
    def _fill_daily_variables(self, worksheet, target_date: date):
        roc_year = target_date.year - 1911
        date_str = f"{roc_year}年{target_date.month}月{target_date.day}日"
        worksheet['H5'] = date_str
        
    def _fill_project_variables(self, worksheet):
        worksheet['B4'] = '海軍馬祖基地指揮部住辦大樓新建工程'
        worksheet['G4'] = '連江縣南竿鄉'
        
    def _fill_progress_variables(self, worksheet, target_date: date):
        progress_data = self._extract_progress_data(target_date)
        if progress_data:
            if 'weather' in progress_data:
                worksheet['B3'] = progress_data['weather']
            if 'progress_b7' in progress_data:
                worksheet['B7'] = progress_data['progress_b7']
            if 'progress_d7' in progress_data:
                worksheet['D7'] = progress_data['progress_d7']
    
    def _extract_progress_data(self, target_date: date):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            sheet_name = f"{target_date.strftime('%Y-%m-%d')}({self._get_weekday_chinese(target_date)})"
            cursor.execute('''
                SELECT cell_address, cell_value
                FROM complete_cell_data 
                WHERE file_name LIKE '%(i)%' 
                AND sheet_name = ?
                AND cell_address IN ('B3', 'B7', 'D7')
            ''', (sheet_name,))
            results = cursor.fetchall()
            conn.close()
            data = {}
            for cell_addr, cell_value in results:
                if cell_addr == 'B3':
                    data['weather'] = cell_value
                elif cell_addr == 'B7':
                    data['progress_b7'] = cell_value
                elif cell_addr == 'D7':
                    data['progress_d7'] = cell_value
            return data
        except Exception as e:
            print(f"資料庫查詢失敗: {e}")
            return {}
    
    def _get_weekday_chinese(self, target_date: date) -> str:
        weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
        return weekdays[target_date.weekday()]
"""
        
        # 儲存修正的程式碼
        corrected_file = "excel_report_converter/corrected_template_filler.py"
        with open(corrected_file, 'w', encoding='utf-8') as f:
            f.write(corrected_code)
        
        print(f"✅ 修正的範本填充器已生成: {corrected_file}")

def main():
    """主函數"""
    
    print("🔍 監造最佳單一範本變動等級分析")
    print("=" * 60)
    
    analyzer = TemplateVariabilityAnalyzer()
    
    # 分析範本變動等級
    variability_levels = analyzer.analyze_template_variability_levels()
    
    if variability_levels:
        print("\\n✅ 變動等級分析完成！")
        
        # 統計結果
        total_cells = sum(len(items) for items in variability_levels.values())
        never_change = len(variability_levels['never_change'])
        rarely_change = len(variability_levels['rarely_change'])
        
        print(f"📊 統計:")
        print(f"  總儲存格: {total_cells}")
        print(f"  不會變動: {never_change} ({never_change/total_cells*100:.1f}%)")
        print(f"  不常變動: {rarely_change} ({rarely_change/total_cells*100:.1f}%)")
        
        print("\\n🎯 下一步建議:")
        print("  1. 基於不會變動的欄位建立標準範本")
        print("  2. 對不常變動欄位建立變化規則")
        print("  3. 建立監造營造轉換映射")
    else:
        print("\\n❌ 分析失敗")

if __name__ == '__main__':
    main()