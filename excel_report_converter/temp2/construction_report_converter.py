#!/usr/bin/env python3
"""
營造報表轉換器
專門處理營造日週月報表轉換為監造報表的系統
"""

import os
import sys
import json
import click
from datetime import datetime
from typing import Dict, List, Any, Optional

# 添加專案路徑
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from input_layer.enhanced_excel_parser import EnhancedExcelParser


class ConstructionReportConverter:
    """營造報表轉換器"""
    
    def __init__(self):
        self.parser = EnhancedExcelParser()
        self.conversion_patterns = {
            'daily': {
                'source_indicators': ['_write.xlsx', '建築物施工日誌'],
                'target_template': '監造日報表',
                'field_mappings': {
                    '填報日期': '工作日期',
                    '工地負責人': '監造工程師',
                    '實際花費': '當日支出',
                    '工程進度': '累計進度'
                }
            },
            'weekly': {
                'source_indicators': ['週報', '週報表'],
                'target_template': '監造週報表',
                'field_mappings': {
                    '填報人員': '工地負責人',
                    '週進度': '累計進度'
                }
            },
            'monthly': {
                'source_indicators': ['月報', '月報表'],
                'target_template': '監造月報表',
                'field_mappings': {
                    '填報人員': '工地負責人',
                    '月進度': '累計進度'
                }
            }
        }
        
        # 營造報表特殊欄位模式
        self.construction_field_patterns = {
            'work_date': [
                r'工作日期', r'施工日期', r'日期', r'星期[一二三四五六日]',
                r'\d{4}-\d{2}-\d{2}', r'\d{3}\.\d{2}\.\d{2}'
            ],
            'weather': [
                r'本日天氣', r'天氣狀況', r'上午.*下午', r'晴天', r'陰天', r'雨天'
            ],
            'work_content': [
                r'工作內容', r'施工項目', r'今日工作', r'主要工作'
            ],
            'progress_rate': [
                r'累計進度', r'完成進度', r'進度百分比', r'實際進度'
            ],
            'supervisor': [
                r'監造工程師', r'現場工程師', r'工地主任', r'專案經理'
            ],
            'contractor_rep': [
                r'承包商代表', r'工地負責人', r'現場負責人'
            ]
        }
    
    def analyze_construction_report(self, filepath: str) -> Dict[str, Any]:
        """分析營造報表結構"""
        print(f"🔍 分析營造報表: {os.path.basename(filepath)}")
        
        # 使用增強版解析器
        analysis_result = self.parser.parse_excel_file_comprehensive(filepath)
        
        # 增強營造報表特定分析
        enhanced_analysis = self.enhance_construction_analysis(analysis_result)
        
        return enhanced_analysis
    
    def enhance_construction_analysis(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """增強營造報表分析"""
        enhanced_result = analysis_result.copy()
        
        # 分析工作表名稱模式
        sheet_patterns = self.analyze_sheet_name_patterns(analysis_result['sheets_analysis'])
        enhanced_result['sheet_patterns'] = sheet_patterns
        
        # 識別營造報表特有欄位
        construction_fields = self.identify_construction_fields(analysis_result['sheets_analysis'])
        enhanced_result['construction_fields'] = construction_fields
        
        # 提取工作日期資訊
        work_dates = self.extract_work_dates(analysis_result['sheets_analysis'])
        enhanced_result['work_dates'] = work_dates
        
        # 分析工作內容
        work_content = self.analyze_work_content(analysis_result['sheets_analysis'])
        enhanced_result['work_content'] = work_content
        
        # 計算轉換建議
        conversion_recommendations = self.generate_conversion_recommendations(enhanced_result)
        enhanced_result['conversion_recommendations'] = conversion_recommendations
        
        return enhanced_result
    
    def analyze_sheet_name_patterns(self, sheets_analysis: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析工作表名稱模式"""
        patterns = {
            'date_sheets': [],
            'cover_sheets': [],
            'summary_sheets': [],
            'total_sheets': len(sheets_analysis)
        }
        
        for sheet in sheets_analysis:
            sheet_name = sheet.get('sheet_name', '')
            
            # 日期工作表模式
            if any(pattern in sheet_name for pattern in ['星期', '2024-', '113.']):
                patterns['date_sheets'].append({
                    'name': sheet_name,
                    'index': sheet.get('sheet_index'),
                    'cell_count': sheet.get('cell_count', 0)
                })
            
            # 封面工作表
            elif sheet.get('is_cover', False):
                patterns['cover_sheets'].append(sheet_name)
            
            # 摘要工作表
            elif any(keyword in sheet_name for keyword in ['摘要', '總計', '統計']):
                patterns['summary_sheets'].append(sheet_name)
        
        return patterns
    
    def identify_construction_fields(self, sheets_analysis: List[Dict[str, Any]]) -> Dict[str, Any]:
        """識別營造報表特有欄位"""
        construction_fields = {}
        
        for field_type, patterns in self.construction_field_patterns.items():
            construction_fields[field_type] = []
            
            for sheet in sheets_analysis:
                if sheet.get('is_cover', False):
                    continue
                
                cell_data = sheet.get('cell_data', {})
                for cell_ref, cell_info in cell_data.items():
                    cell_value = cell_info.get('value', '').strip()
                    
                    for pattern in patterns:
                        import re
                        if re.search(pattern, cell_value, re.IGNORECASE):
                            construction_fields[field_type].append({
                                'sheet': sheet.get('sheet_name'),
                                'position': cell_ref,
                                'value': cell_value,
                                'pattern': pattern
                            })
                            break
        
        return construction_fields
    
    def extract_work_dates(self, sheets_analysis: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """提取工作日期資訊"""
        work_dates = []
        
        for sheet in sheets_analysis:
            sheet_name = sheet.get('sheet_name', '')
            
            # 從工作表名稱提取日期
            import re
            date_match = re.search(r'(\d{4}-\d{2}-\d{2})', sheet_name)
            if date_match:
                work_dates.append({
                    'sheet': sheet_name,
                    'date': date_match.group(1),
                    'source': 'sheet_name',
                    'day_of_week': self.extract_day_of_week(sheet_name)
                })
            
            # 從儲存格內容提取日期
            cell_data = sheet.get('cell_data', {})
            for cell_ref, cell_info in cell_data.items():
                cell_value = cell_info.get('value', '').strip()
                date_match = re.search(r'(\d{4}-\d{2}-\d{2})', cell_value)
                if date_match:
                    work_dates.append({
                        'sheet': sheet_name,
                        'date': date_match.group(1),
                        'source': 'cell_content',
                        'position': cell_ref,
                        'full_text': cell_value
                    })
        
        return work_dates
    
    def extract_day_of_week(self, sheet_name: str) -> Optional[str]:
        """從工作表名稱提取星期"""
        import re
        day_match = re.search(r'星期([一二三四五六日])', sheet_name)
        if day_match:
            return day_match.group(1)
        return None
    
    def analyze_work_content(self, sheets_analysis: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析工作內容"""
        work_content = {
            'total_work_items': 0,
            'work_categories': {},
            'progress_indicators': [],
            'quality_notes': []
        }
        
        for sheet in sheets_analysis:
            if sheet.get('is_cover', False):
                continue
            
            cell_data = sheet.get('cell_data', {})
            for cell_ref, cell_info in cell_data.items():
                cell_value = cell_info.get('value', '').strip()
                
                # 識別工作項目
                if any(keyword in cell_value for keyword in ['施工', '澆置', '組立', '安裝', '檢查']):
                    work_content['total_work_items'] += 1
                    
                    # 分類工作內容
                    category = self.categorize_work_item(cell_value)
                    if category not in work_content['work_categories']:
                        work_content['work_categories'][category] = 0
                    work_content['work_categories'][category] += 1
                
                # 識別進度指標
                if any(keyword in cell_value for keyword in ['%', '進度', '完成']):
                    work_content['progress_indicators'].append({
                        'sheet': sheet.get('sheet_name'),
                        'position': cell_ref,
                        'content': cell_value
                    })
                
                # 識別品質註記
                if any(keyword in cell_value for keyword in ['檢查', '合格', '不合格', '缺失']):
                    work_content['quality_notes'].append({
                        'sheet': sheet.get('sheet_name'),
                        'position': cell_ref,
                        'content': cell_value
                    })
        
        return work_content
    
    def categorize_work_item(self, work_item: str) -> str:
        """分類工作項目"""
        categories = {
            '結構工程': ['鋼筋', '混凝土', '澆置', '模板'],
            '裝修工程': ['粉刷', '油漆', '磁磚', '地板'],
            '機電工程': ['配電', '照明', '空調', '給排水'],
            '其他工程': ['清潔', '整理', '檢查', '測量']
        }
        
        for category, keywords in categories.items():
            if any(keyword in work_item for keyword in keywords):
                return category
        
        return '一般工程'
    
    def generate_conversion_recommendations(self, enhanced_result: Dict[str, Any]) -> Dict[str, Any]:
        """生成轉換建議"""
        recommendations = {
            'conversion_feasibility': 'high',
            'identified_patterns': [],
            'missing_fields': [],
            'suggested_mappings': {},
            'quality_assessment': {}
        }
        
        # 評估轉換可行性
        sheet_patterns = enhanced_result.get('sheet_patterns', {})
        construction_fields = enhanced_result.get('construction_fields', {})
        
        # 檢查必要欄位
        required_fields = ['work_date', 'work_content', 'progress_rate']
        for field in required_fields:
            if field in construction_fields and construction_fields[field]:
                recommendations['identified_patterns'].append(f'{field}: 已識別')
            else:
                recommendations['missing_fields'].append(field)
        
        # 建議欄位對應
        if enhanced_result.get('report_type') == 'daily':
            recommendations['suggested_mappings'] = {
                '工作日期': '從工作表名稱提取',
                '天氣狀況': '從"本日天氣"欄位提取',
                '工作內容': '從施工項目彙整',
                '累計進度': '從進度百分比計算',
                '監造工程師': '需要手動指定或從範本取得'
            }
        
        # 品質評估
        total_sheets = sheet_patterns.get('total_sheets', 0)
        date_sheets = len(sheet_patterns.get('date_sheets', []))
        
        recommendations['quality_assessment'] = {
            'data_completeness': date_sheets / max(1, total_sheets),
            'field_coverage': len(recommendations['identified_patterns']) / len(required_fields),
            'conversion_confidence': 0.8 if len(recommendations['missing_fields']) < 2 else 0.6
        }
        
        return recommendations
    
    def convert_to_supervision_format(self, source_analysis: Dict[str, Any], target_template_path: str) -> Dict[str, Any]:
        """轉換為監造報表格式"""
        print(f"🔄 轉換為監造報表格式...")
        
        conversion_result = {
            'source_file': source_analysis['file_info']['filename'],
            'target_template': target_template_path,
            'conversion_timestamp': datetime.now().isoformat(),
            'converted_data': {},
            'conversion_log': []
        }
        
        # 根據報表類型執行轉換
        report_type = source_analysis.get('report_type', 'unknown')
        
        if report_type == 'daily':
            conversion_result = self.convert_daily_report(source_analysis, conversion_result)
        elif report_type == 'weekly':
            conversion_result = self.convert_weekly_report(source_analysis, conversion_result)
        elif report_type == 'monthly':
            conversion_result = self.convert_monthly_report(source_analysis, conversion_result)
        
        return conversion_result
    
    def convert_daily_report(self, source_analysis: Dict[str, Any], conversion_result: Dict[str, Any]) -> Dict[str, Any]:
        """轉換日報表"""
        work_dates = source_analysis.get('work_dates', [])
        construction_fields = source_analysis.get('construction_fields', {})
        
        converted_entries = []
        
        for work_date in work_dates:
            if work_date.get('source') == 'sheet_name':
                entry = {
                    'work_date': work_date.get('date'),
                    'day_of_week': work_date.get('day_of_week'),
                    'weather': self.extract_weather_info(source_analysis, work_date.get('sheet')),
                    'work_content': self.extract_work_content_for_date(source_analysis, work_date.get('sheet')),
                    'progress': self.extract_progress_for_date(source_analysis, work_date.get('sheet')),
                    'supervisor': '待指定',
                    'notes': self.extract_notes_for_date(source_analysis, work_date.get('sheet'))
                }
                converted_entries.append(entry)
        
        conversion_result['converted_data']['daily_entries'] = converted_entries
        conversion_result['conversion_log'].append(f'轉換了 {len(converted_entries)} 個日報表條目')
        
        return conversion_result
    
    def convert_weekly_report(self, source_analysis: Dict[str, Any], conversion_result: Dict[str, Any]) -> Dict[str, Any]:
        """轉換週報表"""
        # 週報表轉換邏輯
        conversion_result['conversion_log'].append('週報表轉換功能開發中')
        return conversion_result
    
    def convert_monthly_report(self, source_analysis: Dict[str, Any], conversion_result: Dict[str, Any]) -> Dict[str, Any]:
        """轉換月報表"""
        # 月報表轉換邏輯
        conversion_result['conversion_log'].append('月報表轉換功能開發中')
        return conversion_result
    
    def extract_weather_info(self, source_analysis: Dict[str, Any], sheet_name: str) -> str:
        """提取天氣資訊"""
        for sheet in source_analysis.get('sheets_analysis', []):
            if sheet.get('sheet_name') == sheet_name:
                cell_data = sheet.get('cell_data', {})
                for cell_ref, cell_info in cell_data.items():
                    cell_value = cell_info.get('value', '')
                    if '天氣' in cell_value or ('上午' in cell_value and '下午' in cell_value):
                        return cell_value.replace('本日天氣：', '').strip()
        return '未記錄'
    
    def extract_work_content_for_date(self, source_analysis: Dict[str, Any], sheet_name: str) -> List[str]:
        """提取特定日期的工作內容"""
        work_items = []
        
        for sheet in source_analysis.get('sheets_analysis', []):
            if sheet.get('sheet_name') == sheet_name:
                cell_data = sheet.get('cell_data', {})
                for cell_ref, cell_info in cell_data.items():
                    cell_value = cell_info.get('value', '').strip()
                    if any(keyword in cell_value for keyword in ['施工', '澆置', '組立', '安裝', '檢查']):
                        if len(cell_value) > 5:  # 過濾太短的內容
                            work_items.append(cell_value)
        
        return work_items[:10]  # 限制最多10個工作項目
    
    def extract_progress_for_date(self, source_analysis: Dict[str, Any], sheet_name: str) -> Optional[str]:
        """提取特定日期的進度資訊"""
        for sheet in source_analysis.get('sheets_analysis', []):
            if sheet.get('sheet_name') == sheet_name:
                cell_data = sheet.get('cell_data', {})
                for cell_ref, cell_info in cell_data.items():
                    cell_value = cell_info.get('value', '').strip()
                    if '%' in cell_value or '進度' in cell_value:
                        return cell_value
        return None
    
    def extract_notes_for_date(self, source_analysis: Dict[str, Any], sheet_name: str) -> List[str]:
        """提取特定日期的備註"""
        notes = []
        
        for sheet in source_analysis.get('sheets_analysis', []):
            if sheet.get('sheet_name') == sheet_name:
                cell_data = sheet.get('cell_data', {})
                for cell_ref, cell_info in cell_data.items():
                    cell_value = cell_info.get('value', '').strip()
                    if any(keyword in cell_value for keyword in ['注意', '備註', '說明', '問題']):
                        if len(cell_value) > 3:
                            notes.append(cell_value)
        
        return notes[:5]  # 限制最多5個備註


# CLI 命令
@click.group()
@click.version_option(version='1.0.0', prog_name='Construction Report Converter')
def cli():
    """營造報表轉換器 - 將營造日週月報表轉換為監造報表"""
    pass


@cli.command()
@click.argument('source_file', type=click.Path(exists=True))
@click.option('--output', '-o', type=click.Path(), help='輸出分析結果檔案')
@click.option('--verbose', '-v', is_flag=True, help='顯示詳細資訊')
def analyze(source_file, output, verbose):
    """分析營造報表結構"""
    try:
        converter = ConstructionReportConverter()
        
        # 分析報表
        analysis_result = converter.analyze_construction_report(source_file)
        
        if verbose:
            print(f"\n📊 分析結果:")
            print(f"  報表類型: {analysis_result['report_type']}")
            print(f"  工作表數量: {len(analysis_result['sheets_analysis'])}")
            print(f"  品質分數: {analysis_result['quality_score']:.1f}/100")
            
            # 顯示工作日期
            work_dates = analysis_result.get('work_dates', [])
            if work_dates:
                print(f"  工作日期: {len(work_dates)} 個")
                for date_info in work_dates[:5]:  # 顯示前5個
                    print(f"    - {date_info.get('date', 'N/A')} ({date_info.get('sheet', 'N/A')})")
            
            # 顯示轉換建議
            recommendations = analysis_result.get('conversion_recommendations', {})
            if recommendations:
                print(f"  轉換可行性: {recommendations.get('conversion_feasibility', 'unknown')}")
                print(f"  識別模式: {len(recommendations.get('identified_patterns', []))}")
                print(f"  缺失欄位: {len(recommendations.get('missing_fields', []))}")
        
        # 輸出結果
        if output:
            with open(output, 'w', encoding='utf-8') as f:
                json.dump(analysis_result, f, indent=2, ensure_ascii=False, default=str)
            print(f"📄 分析結果已儲存到: {output}")
        
        print(f"✅ 分析完成: {os.path.basename(source_file)}")
        
    except Exception as e:
        click.echo(f"❌ 分析失敗: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('source_file', type=click.Path(exists=True))
@click.argument('template_file', type=click.Path(exists=True))
@click.option('--output', '-o', type=click.Path(), help='輸出轉換結果檔案 (預設: data 目錄)')
@click.option('--verbose', '-v', is_flag=True, help='顯示詳細資訊')
def convert(source_file, template_file, output, verbose):
    """轉換營造報表為監造報表格式"""
    try:
        converter = ConstructionReportConverter()
        
        if verbose:
            print(f"🔍 分析來源檔案: {os.path.basename(source_file)}")
        
        # 分析來源檔案
        source_analysis = converter.analyze_construction_report(source_file)
        
        if verbose:
            print(f"🔄 執行格式轉換...")
        
        # 執行轉換
        conversion_result = converter.convert_to_supervision_format(source_analysis, template_file)
        
        if verbose:
            print(f"\n📊 轉換結果:")
            converted_data = conversion_result.get('converted_data', {})
            if 'daily_entries' in converted_data:
                entries = converted_data['daily_entries']
                print(f"  轉換條目: {len(entries)} 個")
                for entry in entries[:3]:  # 顯示前3個
                    print(f"    - {entry.get('work_date')} ({entry.get('day_of_week', 'N/A')})")
            
            conversion_log = conversion_result.get('conversion_log', [])
            if conversion_log:
                print(f"  轉換日誌:")
                for log_entry in conversion_log:
                    print(f"    • {log_entry}")
        
        # 輸出結果
        if not output:
            # 預設輸出到 data 目錄
            data_dir = os.path.join(os.path.dirname(__file__), 'data')
            os.makedirs(data_dir, exist_ok=True)
            
            source_basename = os.path.splitext(os.path.basename(source_file))[0]
            output = os.path.join(data_dir, f"{source_basename}_conversion_result.json")
        
        with open(output, 'w', encoding='utf-8') as f:
            json.dump(conversion_result, f, indent=2, ensure_ascii=False, default=str)
        print(f"📄 轉換結果已儲存到: {output}")
        
        print(f"✅ 轉換完成: {os.path.basename(source_file)} → 監造報表格式")
        
    except Exception as e:
        click.echo(f"❌ 轉換失敗: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('source_directory', type=click.Path(exists=True, file_okay=False, dir_okay=True))
@click.option('--template', '-t', type=click.Path(exists=True), help='監造報表範本檔案')
@click.option('--output-dir', '-o', type=click.Path(), help='輸出目錄 (預設: data 目錄)')
@click.option('--verbose', '-v', is_flag=True, help='顯示詳細資訊')
def batch_convert(source_directory, template, output_dir, verbose):
    """批次轉換目錄中的營造報表"""
    try:
        converter = ConstructionReportConverter()
        
        # 找到所有 Excel 檔案
        import glob
        excel_files = glob.glob(os.path.join(source_directory, "**/*.xlsx"), recursive=True)
        
        if not excel_files:
            click.echo(f"⚠️  在 {source_directory} 中找不到 Excel 檔案")
            return
        
        if verbose:
            print(f"📁 找到 {len(excel_files)} 個 Excel 檔案")
        
        # 創建輸出目錄
        if not output_dir:
            # 預設輸出到 data 目錄
            output_dir = os.path.join(os.path.dirname(__file__), 'data')
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        conversion_results = []
        
        for i, excel_file in enumerate(excel_files, 1):
            if verbose:
                print(f"\n[{i}/{len(excel_files)}] 處理: {os.path.basename(excel_file)}")
            
            try:
                # 分析檔案
                source_analysis = converter.analyze_construction_report(excel_file)
                
                # 執行轉換
                if template:
                    conversion_result = converter.convert_to_supervision_format(source_analysis, template)
                else:
                    conversion_result = {
                        'source_file': os.path.basename(excel_file),
                        'analysis_only': True,
                        'analysis_result': source_analysis
                    }
                
                conversion_results.append(conversion_result)
                
                if verbose:
                    quality_score = source_analysis.get('quality_score', 0)
                    status = "✅" if quality_score >= 70 else "⚠️"
                    print(f"  {status} 完成 (品質: {quality_score:.1f})")
                
            except Exception as e:
                if verbose:
                    print(f"  ❌ 失敗: {str(e)}")
                conversion_results.append({
                    'source_file': os.path.basename(excel_file),
                    'error': str(e)
                })
        
        # 生成批次報告
        batch_report = {
            'batch_timestamp': datetime.now().isoformat(),
            'source_directory': source_directory,
            'template_file': template,
            'total_files': len(excel_files),
            'successful_conversions': sum(1 for r in conversion_results if 'error' not in r),
            'failed_conversions': sum(1 for r in conversion_results if 'error' in r),
            'results': conversion_results
        }
        
        # 儲存批次報告
        if output_dir:
            report_file = os.path.join(output_dir, f"batch_conversion_report_{int(datetime.now().timestamp())}.json")
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(batch_report, f, indent=2, ensure_ascii=False, default=str)
            print(f"📄 批次報告已儲存到: {report_file}")
        
        # 顯示摘要
        print(f"\n📊 批次轉換完成:")
        print(f"   總檔案數: {batch_report['total_files']}")
        print(f"   ✅ 成功: {batch_report['successful_conversions']}")
        print(f"   ❌ 失敗: {batch_report['failed_conversions']}")
        print(f"   📈 成功率: {batch_report['successful_conversions']/batch_report['total_files']:.1%}")
        
    except Exception as e:
        click.echo(f"❌ 批次轉換失敗: {str(e)}", err=True)
        sys.exit(1)


if __name__ == '__main__':
    cli()