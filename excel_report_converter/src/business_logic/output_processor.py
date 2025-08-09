"""
輸出處理器
處理從資料庫到最終輸出檔案的完整流程
"""

from typing import Dict, List, Any, Optional
import os
import json
from datetime import datetime

from ..database.database_manager import DatabaseManager
from ..template_engine.adaptive_table_inserter import AdaptiveTableInserter
from ..template_engine.format_comparator import FormatComparator
from ..template_engine.dynamic_inserter import DynamicInserter


class OutputProcessor:
    """輸出處理器"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.adaptive_inserter = AdaptiveTableInserter(db_manager)
        self.format_comparator = FormatComparator(db_manager)
        self.dynamic_inserter = DynamicInserter(db_manager)
    
    def process_database_to_output(self, report_id: str, template_type: str, 
                                 output_path: str) -> Dict[str, Any]:
        """
        處理從資料庫到輸出檔案的完整流程
        
        Args:
            report_id: 報表ID
            template_type: 範本類型 (daily/weekly/monthly)
            output_path: 輸出檔案路徑
            
        Returns:
            處理結果
        """
        try:
            # 1. 從資料庫獲取報表資料
            report_data = self._get_report_data_from_db(report_id)
            if not report_data:
                return {'success': False, 'error': '找不到報表資料'}
            
            # 2. 獲取原始檔案結構
            original_structure = self._get_original_file_structure(report_id)
            
            # 3. 選擇適當的範本
            template_path = self._select_template(template_type, original_structure)
            
            # 4. 比較原始結構與範本格式
            format_comparison = self.format_comparator.compare_with_template(
                original_structure, 
                self._load_template_structure(template_path)
            )
            
            # 5. 根據比較結果決定處理策略
            if format_comparison['format_matched']:
                # 格式匹配，直接使用範本
                output_file = self._generate_standard_output(
                    template_path, report_data, output_path
                )
            else:
                # 格式不匹配，需要適應性調整
                output_file = self._generate_adaptive_output(
                    template_path, report_data, original_structure, 
                    format_comparison, output_path
                )
            
            # 6. 記錄處理結果
            self._log_processing_result(report_id, format_comparison, output_file)
            
            return {
                'success': True,
                'output_file': output_file,
                'format_matched': format_comparison['format_matched'],
                'adaptations_applied': not format_comparison['format_matched'],
                'processing_summary': self._generate_processing_summary(format_comparison)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'處理失敗: {str(e)}'
            }
    
    def _get_report_data_from_db(self, report_id: str) -> Optional[Dict[str, Any]]:
        """從資料庫獲取報表資料"""
        try:
            # 獲取基本報表資訊
            report_info = self.db_manager.get_report_by_id(report_id)
            if not report_info:
                return None
            
            # 獲取詳細資料
            report_data = {
                'header': {
                    'report_id': report_id,
                    'report_type': report_info.get('report_type'),
                    'project_name': report_info.get('project_name'),
                    'report_date': report_info.get('report_date'),
                    'reporter': report_info.get('reporter'),
                    'generated_at': datetime.now().isoformat()
                },
                'records': [],
                'summary': {},
                'metadata': report_info
            }
            
            # 根據報表類型獲取對應資料
            if report_info.get('report_type') == 'daily':
                report_data['records'] = self._get_daily_records(report_id)
                report_data['daily_records'] = report_data['records']
            elif report_info.get('report_type') == 'weekly':
                report_data['records'] = self._get_weekly_records(report_id)
                report_data['weekly_records'] = report_data['records']
            elif report_info.get('report_type') == 'monthly':
                report_data['records'] = self._get_monthly_records(report_id)
                report_data['monthly_records'] = report_data['records']
            
            # 計算摘要資料
            report_data['summary'] = self._calculate_summary(report_data['records'])
            
            return report_data
            
        except Exception as e:
            print(f"獲取報表資料失敗: {e}")
            return None
    
    def _get_daily_records(self, report_id: str) -> List[Dict[str, Any]]:
        """獲取日報記錄"""
        # 這裡應該調用實際的資料庫查詢
        # 暫時返回示例資料
        return [
            {
                'date': '2024-08-02',
                'work_item': '基礎開挖',
                'progress': '80%',
                'workers': 15,
                'cost': 50000,
                'weather': '晴',
                'remarks': '進度正常'
            }
        ]
    
    def _get_weekly_records(self, report_id: str) -> List[Dict[str, Any]]:
        """獲取週報記錄"""
        return [
            {
                'week_start': '2024-07-29',
                'week_end': '2024-08-04',
                'major_activities': '基礎工程',
                'completion_rate': '75%',
                'total_cost': 300000,
                'issues': '無重大問題'
            }
        ]
    
    def _get_monthly_records(self, report_id: str) -> List[Dict[str, Any]]:
        """獲取月報記錄"""
        return [
            {
                'month': '2024-08',
                'project_phase': '基礎工程',
                'overall_progress': '70%',
                'budget_used': 2000000,
                'milestone_achieved': '基礎開挖完成'
            }
        ]
    
    def _get_original_file_structure(self, report_id: str) -> Dict[str, Any]:
        """獲取原始檔案結構"""
        try:
            # 從資料庫獲取原始檔案的結構快照
            structure = self.db_manager.get_file_structure_snapshot(report_id)
            return structure if structure else {}
        except:
            return {}
    
    def _select_template(self, template_type: str, original_structure: Dict[str, Any]) -> str:
        """選擇適當的範本"""
        template_dir = "C:/dev/excel_report_converter/templates"
        
        template_mapping = {
            'daily': f"{template_dir}/daily_template.xlsx",
            'weekly': f"{template_dir}/weekly_template.xlsx", 
            'monthly': f"{template_dir}/monthly_template.xlsx"
        }
        
        template_path = template_mapping.get(template_type)
        
        # 檢查範本檔案是否存在
        if template_path and os.path.exists(template_path):
            return template_path
        
        # 如果標準範本不存在，嘗試根據原始結構創建臨時範本
        return self._create_temporary_template(template_type, original_structure)
    
    def _load_template_structure(self, template_path: str) -> Dict[str, Any]:
        """載入範本結構"""
        try:
            import openpyxl
            workbook = openpyxl.load_workbook(template_path)
            return self.adaptive_inserter._extract_template_structure(workbook)
        except:
            return {}
    
    def _generate_standard_output(self, template_path: str, report_data: Dict[str, Any], 
                                output_path: str) -> str:
        """生成標準輸出（格式匹配時）"""
        try:
            import openpyxl
            
            # 載入範本
            workbook = openpyxl.load_workbook(template_path)
            
            # 填入資料
            for sheet_name in workbook.sheetnames:
                worksheet = workbook[sheet_name]
                self._fill_worksheet_data(worksheet, report_data)
            
            # 儲存檔案
            workbook.save(output_path)
            return output_path
            
        except Exception as e:
            raise Exception(f"生成標準輸出失敗: {e}")
    
    def _generate_adaptive_output(self, template_path: str, report_data: Dict[str, Any],
                                original_structure: Dict[str, Any], 
                                format_comparison: Dict[str, Any], 
                                output_path: str) -> str:
        """生成適應性輸出（格式不匹配時）"""
        try:
            # 使用自適應插入器調整範本
            adapted_template = self.adaptive_inserter.adapt_template_to_data(
                template_path, report_data, original_structure
            )
            
            # 應用動態插入處理
            if format_comparison.get('differences'):
                processed_data = self.dynamic_inserter.process_format_differences(
                    report_data, 
                    self._load_template_structure(adapted_template),
                    format_comparison['differences']
                )
            else:
                processed_data = report_data
            
            # 生成最終輸出
            import openpyxl
            workbook = openpyxl.load_workbook(adapted_template)
            
            for sheet_name in workbook.sheetnames:
                worksheet = workbook[sheet_name]
                self._fill_worksheet_data(worksheet, processed_data)
            
            workbook.save(output_path)
            
            # 清理臨時檔案
            if adapted_template != template_path:
                os.remove(adapted_template)
            
            return output_path
            
        except Exception as e:
            raise Exception(f"生成適應性輸出失敗: {e}")
    
    def _fill_worksheet_data(self, worksheet, report_data: Dict[str, Any]):
        """填入工作表資料"""
        try:
            # 填入標題資料
            header = report_data.get('header', {})
            self._fill_header_data(worksheet, header)
            
            # 填入記錄資料
            records = report_data.get('records', [])
            self._fill_records_data(worksheet, records)
            
            # 填入摘要資料
            summary = report_data.get('summary', {})
            self._fill_summary_data(worksheet, summary)
            
        except Exception as e:
            print(f"填入工作表資料失敗: {e}")
    
    def _fill_header_data(self, worksheet, header: Dict[str, Any]):
        """填入標題資料"""
        # 尋找標題欄位並填入資料
        header_mappings = {
            '工程名稱': header.get('project_name', ''),
            '報表日期': header.get('report_date', ''),
            '填報人員': header.get('reporter', ''),
            '報表類型': header.get('report_type', '')
        }
        
        for row in range(1, 10):  # 檢查前10行
            for col in range(1, 10):  # 檢查前10欄
                cell = worksheet.cell(row=row, column=col)
                if cell.value:
                    cell_value = str(cell.value).strip()
                    for field_name, field_value in header_mappings.items():
                        if field_name in cell_value:
                            # 在下一個儲存格或同一儲存格填入值
                            target_cell = worksheet.cell(row=row, column=col+1)
                            if not target_cell.value:
                                target_cell.value = field_value
                            break
    
    def _fill_records_data(self, worksheet, records: List[Dict[str, Any]]):
        """填入記錄資料"""
        if not records:
            return
        
        # 尋找資料表格的起始位置
        data_start_row = self._find_data_table_start(worksheet)
        
        if data_start_row:
            # 獲取欄位對應關係
            column_mapping = self._get_column_mapping(worksheet, data_start_row - 1)
            
            # 填入資料
            for i, record in enumerate(records):
                current_row = data_start_row + i
                for field_name, value in record.items():
                    col_position = column_mapping.get(field_name)
                    if col_position:
                        cell = worksheet.cell(row=current_row, column=col_position)
                        cell.value = value
    
    def _find_data_table_start(self, worksheet) -> Optional[int]:
        """尋找資料表格的起始行"""
        # 尋找包含常見欄位標題的行
        keywords = ['日期', '項目', '進度', '金額', '數量', '備註']
        
        for row in range(1, 20):
            found_keywords = 0
            for col in range(1, 10):
                cell = worksheet.cell(row=row, column=col)
                if cell.value:
                    cell_value = str(cell.value)
                    if any(keyword in cell_value for keyword in keywords):
                        found_keywords += 1
            
            if found_keywords >= 2:  # 找到至少2個關鍵字
                return row + 1  # 資料從下一行開始
        
        return None
    
    def _get_column_mapping(self, worksheet, header_row: int) -> Dict[str, int]:
        """獲取欄位對應關係"""
        mapping = {}
        
        for col in range(1, worksheet.max_column + 1):
            cell = worksheet.cell(row=header_row, column=col)
            if cell.value:
                header_text = str(cell.value).strip()
                
                # 建立欄位對應
                field_mappings = {
                    'date': ['日期', '時間'],
                    'work_item': ['項目', '工作項目', '施工項目'],
                    'progress': ['進度', '完成度'],
                    'cost': ['金額', '費用', '成本'],
                    'workers': ['人員', '工人數', '人數'],
                    'remarks': ['備註', '說明', '註記']
                }
                
                for field_key, field_names in field_mappings.items():
                    if any(name in header_text for name in field_names):
                        mapping[field_key] = col
                        break
        
        return mapping
    
    def _fill_summary_data(self, worksheet, summary: Dict[str, Any]):
        """填入摘要資料"""
        # 在工作表底部填入摘要
        if summary:
            start_row = worksheet.max_row + 2
            
            for i, (key, value) in enumerate(summary.items()):
                worksheet.cell(row=start_row + i, column=1, value=f"{key}:")
                worksheet.cell(row=start_row + i, column=2, value=value)
    
    def _calculate_summary(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        """計算摘要資料"""
        if not records:
            return {}
        
        summary = {
            '總記錄數': len(records),
            '處理時間': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 計算數值型欄位的統計
        numeric_fields = ['cost', 'workers']
        for field in numeric_fields:
            values = [record.get(field, 0) for record in records if isinstance(record.get(field), (int, float))]
            if values:
                summary[f'{field}_總計'] = sum(values)
                summary[f'{field}_平均'] = sum(values) / len(values)
        
        return summary
    
    def _create_temporary_template(self, template_type: str, original_structure: Dict[str, Any]) -> str:
        """創建臨時範本"""
        # 這裡可以根據原始結構創建一個基本範本
        # 暫時返回一個預設路徑
        return f"C:/dev/excel_report_converter/templates/{template_type}_template.xlsx"
    
    def _log_processing_result(self, report_id: str, format_comparison: Dict[str, Any], 
                             output_file: str):
        """記錄處理結果"""
        try:
            log_data = {
                'report_id': report_id,
                'processed_at': datetime.now().isoformat(),
                'format_matched': format_comparison['format_matched'],
                'differences_count': len(format_comparison.get('differences', [])),
                'output_file': output_file,
                'success': True
            }
            
            # 這裡可以將日誌寫入資料庫或檔案
            print(f"處理結果已記錄: {json.dumps(log_data, ensure_ascii=False, indent=2)}")
            
        except Exception as e:
            print(f"記錄處理結果失敗: {e}")
    
    def _generate_processing_summary(self, format_comparison: Dict[str, Any]) -> Dict[str, Any]:
        """生成處理摘要"""
        return {
            'format_matched': format_comparison['format_matched'],
            'total_differences': len(format_comparison.get('differences', [])),
            'missing_fields': len(format_comparison.get('missing_fields', [])),
            'extra_fields': len(format_comparison.get('extra_fields', [])),
            'adaptations_applied': not format_comparison['format_matched']
        }