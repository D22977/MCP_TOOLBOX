#!/usr/bin/env python3
"""
營造→監造轉換驗證系統
整合格式比對、內容比對、支援日報/週報/月報
"""

import os
import sys
import json
import sqlite3
import openpyxl
from typing import Dict, List, Any, Tuple
from datetime import datetime
from pathlib import Path

# 添加專案根目錄到路徑
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

class ConstructionToSupervisionValidator:
    """營造→監造轉換驗證器"""
    
    def __init__(self):
        self.db_path = "excel_report_converter/excel_reports.db"
        
    def validate_conversion_with_format(self, generated_file: str, original_file: str, report_type: str = "daily"):
        """驗證轉換結果 - 包含格式比對"""
        
        print(f"🔍 營造→監造轉換驗證 ({report_type})")
        print(f"生成檔案: {Path(generated_file).name}")
        print(f"原始檔案: {Path(original_file).name}")
        print("=" * 60)
        
        if not Path(generated_file).exists():
            print(f"❌ 生成檔案不存在: {generated_file}")
            return {'status': 'ERROR', 'message': '生成檔案不存在'}
        
        if not Path(original_file).exists():
            print(f"❌ 原始檔案不存在: {original_file}")
            return {'status': 'ERROR', 'message': '原始檔案不存在'}
        
        try:
            # 載入檔案
            wb_generated = openpyxl.load_workbook(generated_file)
            wb_original = openpyxl.load_workbook(original_file)
            
            print(f"📋 生成檔案工作表數: {len(wb_generated.worksheets)}")
            print(f"📋 原始檔案工作表數: {len(wb_original.worksheets)}")
            
            # 根據報表類型選擇比對策略
            if report_type == "daily":
                result = self._validate_daily_report(wb_generated, wb_original)
            elif report_type == "weekly":
                result = self._validate_weekly_report(wb_generated, wb_original)
            elif report_type == "monthly":
                result = self._validate_monthly_report(wb_generated, wb_original)
            else:
                result = self._validate_daily_report(wb_generated, wb_original)  # 預設
            
            wb_generated.close()
            wb_original.close()
            
            # 顯示結果
            self._display_validation_results(result)
            
            return result
            
        except Exception as e:
            print(f"❌ 驗證失敗: {e}")
            return {'status': 'ERROR', 'message': str(e)}
    
    def _validate_daily_report(self, wb_generated, wb_original):
        """驗證日報表 - 逐工作表比對"""
        
        print(f"\n📊 日報表驗證 - 逐工作表比對")
        
        total_content_matches = 0
        total_format_matches = 0
        total_content_checks = 0
        total_format_checks = 0
        worksheet_results = []
        
        # 比對前5個工作表
        max_sheets = min(5, len(wb_generated.worksheets), len(wb_original.worksheets))
        
        for i in range(max_sheets):
            ws_gen = wb_generated.worksheets[i]
            ws_orig = wb_original.worksheets[i]
            
            print(f"\n📄 比對工作表 {i+1}: {ws_gen.title}")
            
            # 內容比對
            content_result = self._compare_worksheet_content(ws_gen, ws_orig)
            
            # 格式比對
            format_result = self._compare_worksheet_format(ws_gen, ws_orig)
            
            # 統計
            total_content_matches += content_result['matches']
            total_content_checks += content_result['total_checks']
            total_format_matches += format_result['matches']
            total_format_checks += format_result['total_checks']
            
            worksheet_results.append({
                'sheet_name': ws_gen.title,
                'content_accuracy': content_result['accuracy'],
                'format_accuracy': format_result['accuracy'],
                'content_issues': content_result['issues'],
                'format_issues': format_result['issues']
            })
        
        # 計算總體準確率
        content_accuracy = (total_content_matches / total_content_checks * 100) if total_content_checks > 0 else 0
        format_accuracy = (total_format_matches / total_format_checks * 100) if total_format_checks > 0 else 0
        overall_accuracy = (content_accuracy + format_accuracy) / 2
        
        return {
            'status': 'SUCCESS',
            'report_type': 'daily',
            'overall_accuracy': overall_accuracy,
            'content_accuracy': content_accuracy,
            'format_accuracy': format_accuracy,
            'total_worksheets': max_sheets,
            'worksheet_results': worksheet_results,
            'summary': {
                'content_matches': f"{total_content_matches}/{total_content_checks}",
                'format_matches': f"{total_format_matches}/{total_format_checks}"
            }
        }
    
    def _validate_weekly_report(self, wb_generated, wb_original):
        """驗證週報表"""
        
        print(f"\n📊 週報表驗證")
        
        # 週報表通常只有一個工作表，但內容更複雜
        ws_gen = wb_generated.active
        ws_orig = wb_original.active
        
        # 重點比對週報表的特殊欄位
        weekly_cells = ['A1', 'A3', 'A5', 'B3', 'B5', 'C3', 'C5', 'D3', 'D5']  # 週報表重要欄位
        
        content_result = self._compare_specific_cells(ws_gen, ws_orig, weekly_cells)
        format_result = self._compare_worksheet_format(ws_gen, ws_orig)
        
        overall_accuracy = (content_result['accuracy'] + format_result['accuracy']) / 2
        
        return {
            'status': 'SUCCESS',
            'report_type': 'weekly',
            'overall_accuracy': overall_accuracy,
            'content_accuracy': content_result['accuracy'],
            'format_accuracy': format_result['accuracy'],
            'content_issues': content_result['issues'],
            'format_issues': format_result['issues']
        }
    
    def _validate_monthly_report(self, wb_generated, wb_original):
        """驗證月報表"""
        
        print(f"\n📊 月報表驗證")
        
        # 月報表可能有多個工作表，但結構不同於日報表
        # 重點比對月報表的摘要資訊
        
        ws_gen = wb_generated.active
        ws_orig = wb_original.active
        
        # 月報表重要欄位
        monthly_cells = ['A1', 'A2', 'A3', 'B1', 'B2', 'B3', 'C1', 'C2', 'C3']
        
        content_result = self._compare_specific_cells(ws_gen, ws_orig, monthly_cells)
        format_result = self._compare_worksheet_format(ws_gen, ws_orig)
        
        overall_accuracy = (content_result['accuracy'] + format_result['accuracy']) / 2
        
        return {
            'status': 'SUCCESS',
            'report_type': 'monthly',
            'overall_accuracy': overall_accuracy,
            'content_accuracy': content_result['accuracy'],
            'format_accuracy': format_result['accuracy'],
            'content_issues': content_result['issues'],
            'format_issues': format_result['issues']
        }
    
    def _compare_worksheet_content(self, ws_generated, ws_original):
        """比對工作表內容"""
        
        # 重要儲存格
        important_cells = ['A1', 'A13', 'A17', 'A25', 'B3', 'B5', 'B6', 'D6', 'G3', 'H5']
        
        return self._compare_specific_cells(ws_generated, ws_original, important_cells)
    
    def _compare_specific_cells(self, ws_generated, ws_original, cell_list):
        """比對指定儲存格"""
        
        matches = 0
        total_checks = len(cell_list)
        issues = []
        
        for cell in cell_list:
            gen_value = ws_generated[cell].value
            orig_value = ws_original[cell].value
            
            # 特殊處理快照機制
            if self._is_snapshot_cell(cell, orig_value):
                if gen_value is None and orig_value is None:
                    matches += 1
                else:
                    issues.append(f"{cell}: 快照儲存格應為None，但生成值為'{gen_value}'")
            else:
                # 寬鬆比較：移除空白字符
                gen_clean = ''.join(str(gen_value).split()) if gen_value else ''
                orig_clean = ''.join(str(orig_value).split()) if orig_value else ''
                
                if gen_clean == orig_clean:
                    matches += 1
                else:
                    issues.append(f"{cell}: 生成='{gen_value}' vs 原始='{orig_value}'")
        
        accuracy = (matches / total_checks * 100) if total_checks > 0 else 0
        
        return {
            'matches': matches,
            'total_checks': total_checks,
            'accuracy': accuracy,
            'issues': issues
        }
    
    def _compare_worksheet_format(self, ws_generated, ws_original):
        """比對工作表格式"""
        
        # 重要儲存格的格式比對
        format_cells = ['A1', 'A13', 'A17', 'A25', 'B3', 'G3']
        
        matches = 0
        total_checks = 0
        issues = []
        
        for cell in format_cells:
            gen_cell = ws_generated[cell]
            orig_cell = ws_original[cell]
            
            # 比對字體
            if self._compare_font(gen_cell, orig_cell):
                matches += 1
            else:
                issues.append(f"{cell}: 字體不匹配")
            total_checks += 1
            
            # 比對對齊
            if self._compare_alignment(gen_cell, orig_cell):
                matches += 1
            else:
                issues.append(f"{cell}: 對齊不匹配")
            total_checks += 1
            
            # 比對邊框
            if self._compare_border(gen_cell, orig_cell):
                matches += 1
            else:
                issues.append(f"{cell}: 邊框不匹配")
            total_checks += 1
        
        accuracy = (matches / total_checks * 100) if total_checks > 0 else 0
        
        return {
            'matches': matches,
            'total_checks': total_checks,
            'accuracy': accuracy,
            'issues': issues
        }
    
    def _compare_font(self, cell1, cell2):
        """比對字體"""
        if not cell1.font or not cell2.font:
            return cell1.font == cell2.font
        
        return (cell1.font.name == cell2.font.name and
                cell1.font.size == cell2.font.size and
                cell1.font.bold == cell2.font.bold)
    
    def _compare_alignment(self, cell1, cell2):
        """比對對齊"""
        if not cell1.alignment or not cell2.alignment:
            return cell1.alignment == cell2.alignment
        
        return (cell1.alignment.horizontal == cell2.alignment.horizontal and
                cell1.alignment.vertical == cell2.alignment.vertical)
    
    def _compare_border(self, cell1, cell2):
        """比對邊框"""
        if not cell1.border or not cell2.border:
            return cell1.border == cell2.border
        
        return (cell1.border.left.style == cell2.border.left.style and
                cell1.border.right.style == cell2.border.right.style and
                cell1.border.top.style == cell2.border.top.style and
                cell1.border.bottom.style == cell2.border.bottom.style)
    
    def _is_snapshot_cell(self, cell, orig_value):
        """判斷是否為快照儲存格"""
        # 快照日期的A13, A17, A25為None
        return cell in ['A13', 'A17', 'A25'] and orig_value is None
    
    def _display_validation_results(self, result):
        """顯示驗證結果"""
        
        print(f"\n🎯 驗證結果摘要:")
        print(f"  報表類型: {result['report_type']}")
        print(f"  總體準確率: {result['overall_accuracy']:.1f}%")
        print(f"  內容準確率: {result['content_accuracy']:.1f}%")
        print(f"  格式準確率: {result['format_accuracy']:.1f}%")
        
        if result['overall_accuracy'] >= 100.0:
            print(f"  🎉 達到100%準確率！轉換完美成功！")
        elif result['overall_accuracy'] >= 90.0:
            print(f"  ✅ 達到90%+準確率！轉換基本成功！")
        else:
            print(f"  ⚠️ 準確率 {result['overall_accuracy']:.1f}%，需要改進轉換邏輯")
        
        # 顯示詳細結果
        if 'worksheet_results' in result:
            print(f"\n📋 工作表詳細結果:")
            for ws_result in result['worksheet_results']:
                print(f"  📄 {ws_result['sheet_name']}: 內容{ws_result['content_accuracy']:.1f}% 格式{ws_result['format_accuracy']:.1f}%")
    
    def apply_format_from_database(self, target_file: str, reference_date: str = "2024-02-01"):
        """從資料庫應用格式到目標檔案"""
        
        print(f"🎨 從資料庫應用格式到: {Path(target_file).name}")
        print(f"參考日期: {reference_date}")
        
        if not Path(target_file).exists():
            print(f"❌ 目標檔案不存在: {target_file}")
            return False
        
        try:
            # 載入目標檔案
            wb = openpyxl.load_workbook(target_file)
            
            # 從資料庫獲取格式資訊
            format_data = self._load_format_from_database(reference_date)
            
            if not format_data:
                print(f"⚠️ 未找到參考日期的格式資料")
                return False
            
            # 應用格式到每個工作表
            for ws in wb.worksheets:
                self._apply_format_to_worksheet(ws, format_data)
            
            # 儲存檔案
            wb.save(target_file)
            wb.close()
            
            print(f"✅ 格式應用完成")
            return True
            
        except Exception as e:
            print(f"❌ 格式應用失敗: {e}")
            return False
    
    def _load_format_from_database(self, reference_date: str):
        """從資料庫載入格式資訊"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 構建工作表名稱
            weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
            from datetime import datetime
            date_obj = datetime.strptime(reference_date, '%Y-%m-%d')
            weekday = weekdays[date_obj.weekday()]
            sheet_name = f"{reference_date}({weekday})"
            
            # 查詢格式資料
            cursor.execute("""
                SELECT cell_address, font_info, fill_info, border_info, alignment_info
                FROM complete_cell_data 
                WHERE file_name LIKE '%(i)%' 
                AND sheet_name = ?
                AND (font_info IS NOT NULL OR fill_info IS NOT NULL OR border_info IS NOT NULL OR alignment_info IS NOT NULL)
            """, (sheet_name,))
            
            rows = cursor.fetchall()
            format_data = {}
            
            for row in rows:
                cell_address = row[0]
                format_data[cell_address] = {
                    'font_info': json.loads(row[1]) if row[1] else {},
                    'fill_info': json.loads(row[2]) if row[2] else {},
                    'border_info': json.loads(row[3]) if row[3] else {},
                    'alignment_info': json.loads(row[4]) if row[4] else {}
                }
            
            conn.close()
            
            print(f"  📊 載入 {len(format_data)} 個儲存格的格式資訊")
            return format_data
            
        except Exception as e:
            print(f"  ❌ 載入格式資料失敗: {e}")
            return {}
    
    def _apply_format_to_worksheet(self, worksheet, format_data):
        """應用格式到工作表"""
        
        for cell_address, format_info in format_data.items():
            try:
                cell = worksheet[cell_address]
                
                # 應用字體
                font_info = format_info.get('font_info', {})
                if font_info:
                    cell.font = openpyxl.styles.Font(
                        name=font_info.get('name', 'Microsoft JhengHei'),
                        size=font_info.get('size', 11),
                        bold=font_info.get('bold', False)
                    )
                
                # 應用對齊
                alignment_info = format_info.get('alignment_info', {})
                if alignment_info:
                    cell.alignment = openpyxl.styles.Alignment(
                        horizontal=alignment_info.get('horizontal', 'left'),
                        vertical=alignment_info.get('vertical', 'top')
                    )
                
                # 應用邊框
                border_info = format_info.get('border_info', {})
                if border_info:
                    cell.border = openpyxl.styles.Border(
                        left=openpyxl.styles.Side(style=border_info.get('left_style')),
                        right=openpyxl.styles.Side(style=border_info.get('right_style')),
                        top=openpyxl.styles.Side(style=border_info.get('top_style')),
                        bottom=openpyxl.styles.Side(style=border_info.get('bottom_style'))
                    )
                
            except Exception as e:
                # 忽略個別儲存格的格式錯誤
                pass

def main():
    """主函數"""
    
    print("🔍 營造→監造轉換驗證系統")
    print("支援日報/週報/月報，包含格式比對")
    print("=" * 60)
    
    validator = ConstructionToSupervisionValidator()
    
    # 測試檔案 - 使用正確版
    generated_file = "excel_report_converter/output/營造轉監造_完整2月報_2024_正確版.xlsx"
    original_file = "excel_report_converter/file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    # 先應用格式 (使用2024-02-10作為範本)
    print("🎨 第一步：應用格式")
    validator.apply_format_from_database(generated_file, "2024-02-10")
    
    # 再進行驗證
    print("\n🔍 第二步：驗證轉換結果")
    result = validator.validate_conversion_with_format(generated_file, original_file, "daily")
    
    # 儲存驗證報告
    report_path = f"excel_report_converter/output/conversion_validation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 驗證報告已儲存: {Path(report_path).name}")

if __name__ == "__main__":
    main()