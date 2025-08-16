#!/usr/bin/env python3
"""
營造→監造轉換核心模組
基於深度分析的共通計算邏輯，整合現有工具，避免重複造輪子
"""

import sqlite3
import json
from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill

class ConstructionSupervisionConverter:
    """營造→監造轉換核心模組"""
    
    def __init__(self):
        self.db_path = "excel_report_converter/excel_reports.db"
        
        # 基於分析結果的轉換映射表
        self.field_mappings = self._initialize_field_mappings()
        
        # 快照日期定義
        self.snapshot_dates = ['2024-02-01', '2024-02-15', '2024-02-29']
        
        # 共通計算邏輯
        self.calculation_rules = self._initialize_calculation_rules()
        
    def _initialize_field_mappings(self) -> Dict[str, Dict]:
        """初始化欄位映射表 - 基於比對分析結果"""
        
        return {
            # 直接複製欄位 (營造→監造相同)
            'direct_copy': {
                'A2': 'A2',   # 表報編號
                'A3': 'A3',   # 本日天氣  
                'A4': 'A4',   # 工程名稱
                'B3': 'B3',   # 天氣詳細
                'B4': 'B4',   # 工程名稱詳細
                'G4': 'G4',   # 工程地點
                'F5': 'F5',   # 開工日期
                'A9': 'A9',   # 施工項目標題
                'E9': 'E9',   # 單位
                'F9': 'F9',   # 契約數量
                'H9': 'H9',   # 本日完成數量
                'I9': 'I9',   # 累計完成數量
                'J9': 'J9'    # 備註
            },
            
            # 固定轉換欄位 (營造→監造固定值)
            'fixed_conversion': {
                'A1': '公共工程監造報表',  # 營造: 建築物施工日誌 → 監造: 公共工程監造報表
                'A13': '二、監督依照設計圖說及核定施工圖說施工（含約定之檢驗停留點及施工抽查等情形）：',
                'A17': '三、查核材料規格及品質(含約定之檢驗停留點、材料設備管制及檢（試）驗等抽驗情形)：',
                'A25': '五、其他約定監造事項（含重要事項紀錄、主辦機關指示及通知廠商辦理事項等）：'
            },
            
            # 計算轉換欄位 (需要邏輯計算)
            'calculated_conversion': {
                'B5': 'contract_period',      # 契約工期
                'B6': 'change_count',         # 變更次數  
                'D6': 'executed_days',        # 已執行天數
                'H5': 'completion_date',      # 預定完工日期
                'G3': 'report_date'           # 填報日期
            },
            
            # 動態內容轉換 (營造內容→監造格式)
            'dynamic_conversion': {
                'A10': 'construction_item',   # 營造施工項目 → 監造A10(範本中為空)
                'A11': 'construction_detail', # 營造施工內容 → 監造A11
                'A22': 'safety_content'       # 營造A32-A33安全資料 → 監造A22安全檢查
            },
            
            # 快照特殊處理 (快照日期特殊邏輯)
            'snapshot_special': {
                'A13': None,  # 快照日期A13為None
                'A17': None,  # 快照日期A17為None  
                'A25': None   # 快照日期A25為None
            }
        }
    
    def _initialize_calculation_rules(self) -> Dict[str, Any]:
        """初始化計算規則 - 共通計算邏輯"""
        
        return {
            'contract_period': {
                'default': '947 天',
                'calculation': 'from_construction_or_default'
            },
            'change_count': {
                'default': '0 次',
                'calculation': 'fixed_value'
            },
            'executed_days': {
                'base_date': date(2024, 2, 1),
                'base_days': 227,
                'calculation': 'days_from_base'
            },
            'completion_date': {
                'early_date': '113年07月17日',
                'late_date': '113年07月24日', 
                'threshold': date(2024, 2, 5),
                'calculation': 'date_based_selection'
            },
            'report_date': {
                'format': '填報日期： {roc_year}年{month:02d}月{day:02d}日({weekday})',
                'calculation': 'roc_date_format'
            },
            'safety_content': {
                'source_cells': ['A32', 'A33'],
                'target_format': '(一)施工廠商施工前檢查事項辦理情形：□完成□未完成\n    \n(二)其他工地安全衛生督導事項：\n    {content}',
                'calculation': 'safety_data_integration'
            }
        }
    
    def convert_single_date(self, target_date: str, construction_data: Dict[str, Any]) -> Dict[str, Any]:
        """轉換單一日期的營造資料為監造資料"""
        
        print(f"🔄 轉換 {target_date}: 營造 → 監造")
        
        date_obj = date.fromisoformat(target_date)
        is_snapshot = target_date in self.snapshot_dates
        
        supervision_data = {}
        
        # 1. 直接複製欄位
        for const_field, super_field in self.field_mappings['direct_copy'].items():
            if const_field in construction_data:
                supervision_data[super_field] = construction_data[const_field]
        
        # 2. 固定轉換欄位
        for field, fixed_value in self.field_mappings['fixed_conversion'].items():
            if is_snapshot and field in self.field_mappings['snapshot_special']:
                # 快照日期特殊處理
                supervision_data[field] = self.field_mappings['snapshot_special'][field]
            else:
                supervision_data[field] = fixed_value
        
        # 3. 計算轉換欄位
        for field, calc_type in self.field_mappings['calculated_conversion'].items():
            supervision_data[field] = self._calculate_field_value(
                calc_type, construction_data, date_obj
            )
        
        # 4. 動態內容轉換
        supervision_data.update(self._convert_dynamic_content(construction_data, date_obj))
        
        print(f"  ✅ 轉換完成: {len(supervision_data)} 個欄位")
        
        return supervision_data
    
    def _calculate_field_value(self, calc_type: str, construction_data: Dict[str, Any], target_date: date) -> Any:
        """計算欄位值 - 共通計算邏輯"""
        
        rule = self.calculation_rules.get(calc_type, {})
        calculation = rule.get('calculation', 'unknown')
        
        if calculation == 'from_construction_or_default':
            # 從營造資料獲取，或使用預設值
            const_value = construction_data.get('B5')
            return const_value if const_value else rule.get('default')
        
        elif calculation == 'fixed_value':
            # 固定值
            return rule.get('default')
        
        elif calculation == 'days_from_base':
            # 從基準日期計算天數
            base_date = rule.get('base_date')
            base_days = rule.get('base_days')
            if base_date:
                delta_days = (target_date - base_date).days
                return f"{base_days + delta_days} 天"
            return f"{base_days} 天"
        
        elif calculation == 'date_based_selection':
            # 基於日期選擇值
            threshold = rule.get('threshold')
            if target_date <= threshold:
                return rule.get('early_date')
            else:
                return rule.get('late_date')
        
        elif calculation == 'roc_date_format':
            # 民國年日期格式
            roc_year = target_date.year - 1911
            weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
            weekday = weekdays[target_date.weekday()]
            
            format_str = rule.get('format', '')
            return format_str.format(
                roc_year=roc_year,
                month=target_date.month,
                day=target_date.day,
                weekday=weekday
            )
        
        else:
            return None
    
    def _convert_dynamic_content(self, construction_data: Dict[str, Any], target_date: date) -> Dict[str, Any]:
        """轉換動態內容 - A10, A11, A22等"""
        
        dynamic_data = {}
        
        # A10: 施工項目 (範本中為空，實際使用時填入)
        # 注意：在快照範本中A10應該為空，這裡不填入
        
        # A11: 施工內容詳細
        if 'A11' in construction_data:
            dynamic_data['A11'] = construction_data['A11']
        
        # A22: 安全衛生內容 (最複雜的轉換)
        dynamic_data['A22'] = self._convert_safety_content(construction_data)
        
        return dynamic_data
    
    def _convert_safety_content(self, construction_data: Dict[str, Any]) -> str:
        """轉換安全衛生內容 - 營造A32-A33 → 監造A22"""
        
        rule = self.calculation_rules['safety_content']
        source_cells = rule['source_cells']
        target_format = rule['target_format']
        
        # 從營造資料提取安全衛生內容
        safety_content_parts = []
        for cell in source_cells:
            if cell in construction_data:
                content = construction_data[cell]
                if content and len(str(content).strip()) > 0:
                    safety_content_parts.append(str(content).strip())
        
        # 組合安全衛生內容
        if safety_content_parts:
            combined_content = '\n'.join(safety_content_parts)
            return target_format.format(content=combined_content)
        else:
            # 使用標準格式
            return "(一)施工廠商施工前檢查事項辦理情形：□完成□未完成\n    \n(二)其他工地安全衛生督導事項：\n    "
    
    def convert_monthly_data(self, year: int, month: int) -> Dict[int, Dict[str, Any]]:
        """轉換整月的營造資料為監造資料"""
        
        print(f"🗓️ 轉換 {year}年{month}月 營造→監造資料")
        print("=" * 50)
        
        # 1. 從資料庫載入營造資料
        construction_monthly = self._load_construction_monthly_data(year, month)
        
        # 2. 逐日轉換
        supervision_monthly = {}
        
        for day, construction_data in construction_monthly.items():
            target_date = f"{year}-{month:02d}-{day:02d}"
            supervision_data = self.convert_single_date(target_date, construction_data)
            supervision_monthly[day] = supervision_data
        
        print(f"✅ 月度轉換完成: {len(supervision_monthly)} 天")
        
        return supervision_monthly
    
    def _load_construction_monthly_data(self, year: int, month: int) -> Dict[int, Dict[str, Any]]:
        """從資料庫載入營造月度資料"""
        
        print(f"📊 載入營造資料: {year}年{month}月")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            import calendar
            _, last_day = calendar.monthrange(year, month)
            
            monthly_data = {}
            
            for day in range(1, last_day + 1):
                target_date = date(year, month, day)
                weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
                weekday = weekdays[target_date.weekday()]
                sheet_name = f"{target_date.strftime('%Y-%m-%d')}({weekday})"
                
                # 查詢營造資料
                cursor.execute("""
                    SELECT cell_address, cell_value
                    FROM complete_cell_data 
                    WHERE sheet_name = ? 
                    AND file_name LIKE '%(c)%'
                    AND cell_value IS NOT NULL
                    AND cell_value != ''
                """, (sheet_name,))
                
                rows = cursor.fetchall()
                day_data = {cell: value for cell, value in rows}
                
                if day_data:  # 只保存有資料的日期
                    monthly_data[day] = day_data
            
            conn.close()
            
            print(f"  📋 載入完成: {len(monthly_data)} 天有資料")
            
            return monthly_data
            
        except Exception as e:
            print(f"  ❌ 載入失敗: {e}")
            return {}
    
    def create_supervision_excel(self, supervision_monthly: Dict[int, Dict[str, Any]], 
                                year: int, month: int, template_file: Optional[str] = None) -> str:
        """創建監造Excel檔案"""
        
        print(f"📄 創建監造Excel檔案: {year}年{month}月")
        
        # 載入範本或創建新工作簿
        if template_file and Path(template_file).exists():
            print(f"  📋 使用範本: {Path(template_file).name}")
            wb = openpyxl.load_workbook(template_file)
            # 清除現有工作表
            for ws in wb.worksheets[:]:
                wb.remove(ws)
        else:
            print(f"  📋 創建新工作簿")
            wb = openpyxl.Workbook()
            wb.remove(wb.active)
        
        # 為每一天創建工作表
        for day, supervision_data in supervision_monthly.items():
            target_date = date(year, month, day)
            weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
            weekday = weekdays[target_date.weekday()]
            sheet_name = f"{target_date.strftime('%Y-%m-%d')}({weekday})"
            
            print(f"  📄 創建工作表: {sheet_name}")
            
            # 創建工作表
            ws = wb.create_sheet(title=sheet_name)
            
            # 填入轉換後的資料
            for cell_address, cell_value in supervision_data.items():
                if cell_value is not None:
                    ws[cell_address] = cell_value
            
            # 設定基本格式
            self._apply_basic_formatting(ws)
        
        # 儲存檔案
        output_file = f"excel_report_converter/output/營造轉監造_{year}年{month}月_轉換模組版.xlsx"
        wb.save(output_file)
        wb.close()
        
        print(f"  💾 檔案已儲存: {Path(output_file).name}")
        
        return output_file
    
    def _apply_basic_formatting(self, worksheet):
        """套用基本格式"""
        
        # 設定標題格式
        if worksheet['A1'].value:
            worksheet['A1'].font = Font(name='標楷體', size=16, bold=True)
            worksheet['A1'].alignment = Alignment(horizontal='center', vertical='center')
        
        # 設定一般欄位格式
        for row in worksheet.iter_rows():
            for cell in row:
                if cell.value and cell.coordinate != 'A1':
                    cell.font = Font(name='標楷體', size=12)
                    cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
        
        # 設定動態區域行高
        special_rows = {13: 60, 17: 60, 22: 80, 25: 60}
        for row_num, height in special_rows.items():
            worksheet.row_dimensions[row_num].height = height
    
    def validate_conversion(self, generated_file: str, original_file: str) -> Dict[str, Any]:
        """驗證轉換結果"""
        
        print(f"🔍 驗證轉換結果")
        print(f"  生成檔案: {Path(generated_file).name}")
        print(f"  原始檔案: {Path(original_file).name}")
        
        if not Path(generated_file).exists() or not Path(original_file).exists():
            return {'accuracy': 0, 'error': '檔案不存在'}
        
        try:
            wb_gen = openpyxl.load_workbook(generated_file)
            wb_orig = openpyxl.load_workbook(original_file)
            
            total_matches = 0
            total_checks = 0
            worksheet_results = []
            
            # 比對前5個工作表
            max_sheets = min(5, len(wb_gen.worksheets), len(wb_orig.worksheets))
            
            for i in range(max_sheets):
                ws_gen = wb_gen.worksheets[i]
                ws_orig = wb_orig.worksheets[i]
                
                # 比對重要欄位
                important_cells = ['A1', 'A13', 'A17', 'A22', 'A25', 'B3', 'G3', 'H5']
                matches = 0
                
                for cell in important_cells:
                    gen_value = ws_gen[cell].value
                    orig_value = ws_orig[cell].value
                    
                    # 特殊處理快照日期
                    if self._is_snapshot_date(ws_gen.title) and cell in ['A13', 'A17', 'A25']:
                        if gen_value is None and orig_value is None:
                            matches += 1
                    else:
                        # 寬鬆比較
                        gen_clean = ''.join(str(gen_value).split()) if gen_value else ''
                        orig_clean = ''.join(str(orig_value).split()) if orig_value else ''
                        
                        if gen_clean == orig_clean:
                            matches += 1
                
                accuracy = (matches / len(important_cells)) * 100
                worksheet_results.append({
                    'sheet': ws_gen.title,
                    'accuracy': accuracy,
                    'matches': f"{matches}/{len(important_cells)}"
                })
                
                total_matches += matches
                total_checks += len(important_cells)
            
            overall_accuracy = (total_matches / total_checks) * 100 if total_checks > 0 else 0
            
            wb_gen.close()
            wb_orig.close()
            
            print(f"  📊 總體準確率: {overall_accuracy:.1f}%")
            
            return {
                'accuracy': overall_accuracy,
                'total_matches': total_matches,
                'total_checks': total_checks,
                'worksheet_results': worksheet_results
            }
            
        except Exception as e:
            print(f"  ❌ 驗證失敗: {e}")
            return {'accuracy': 0, 'error': str(e)}
    
    def _is_snapshot_date(self, sheet_title: str) -> bool:
        """判斷是否為快照日期"""
        for snapshot_date in self.snapshot_dates:
            if snapshot_date in sheet_title:
                return True
        return False
    
    def get_conversion_statistics(self) -> Dict[str, Any]:
        """獲取轉換統計資訊"""
        
        return {
            'field_mappings': {
                'direct_copy': len(self.field_mappings['direct_copy']),
                'fixed_conversion': len(self.field_mappings['fixed_conversion']),
                'calculated_conversion': len(self.field_mappings['calculated_conversion']),
                'dynamic_conversion': len(self.field_mappings['dynamic_conversion'])
            },
            'calculation_rules': len(self.calculation_rules),
            'snapshot_dates': len(self.snapshot_dates),
            'total_mappings': sum([
                len(self.field_mappings['direct_copy']),
                len(self.field_mappings['fixed_conversion']),
                len(self.field_mappings['calculated_conversion']),
                len(self.field_mappings['dynamic_conversion'])
            ])
        }

def main():
    """主函數 - 展示轉換模組功能"""
    
    print("🔄 營造→監造轉換核心模組")
    print("基於深度分析的共通計算邏輯")
    print("=" * 50)
    
    converter = ConstructionSupervisionConverter()
    
    # 顯示轉換統計
    stats = converter.get_conversion_statistics()
    print(f"📊 轉換模組統計:")
    print(f"  直接複製欄位: {stats['field_mappings']['direct_copy']} 個")
    print(f"  固定轉換欄位: {stats['field_mappings']['fixed_conversion']} 個")
    print(f"  計算轉換欄位: {stats['field_mappings']['calculated_conversion']} 個")
    print(f"  動態轉換欄位: {stats['field_mappings']['dynamic_conversion']} 個")
    print(f"  計算規則: {stats['calculation_rules']} 個")
    print(f"  快照日期: {stats['snapshot_dates']} 個")
    print(f"  總映射數: {stats['total_mappings']} 個")
    
    # 執行轉換
    print(f"\n🚀 執行2024年2月轉換...")
    
    try:
        # 轉換月度資料
        supervision_monthly = converter.convert_monthly_data(2024, 2)
        
        # 使用修正後的快照範本
        template_file = "excel_report_converter/templates/fixed_snapshot_template_20250812.xlsx"
        
        # 創建Excel檔案
        output_file = converter.create_supervision_excel(
            supervision_monthly, 2024, 2, template_file
        )
        
        # 驗證結果
        original_file = "excel_report_converter/file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
        
        if Path(original_file).exists():
            validation_result = converter.validate_conversion(output_file, original_file)
            print(f"\n✅ 轉換完成！")
            print(f"📄 輸出檔案: {Path(output_file).name}")
            print(f"📊 驗證準確率: {validation_result['accuracy']:.1f}%")
        else:
            print(f"\n✅ 轉換完成！")
            print(f"📄 輸出檔案: {Path(output_file).name}")
            print(f"⚠️ 原始檔案不存在，無法驗證")
        
    except Exception as e:
        print(f"❌ 轉換失敗: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()