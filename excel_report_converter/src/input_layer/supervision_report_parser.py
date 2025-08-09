"""
監造報表解析器
專門解析由系統產生的監造報表，提取關鍵資訊
"""

import openpyxl
import re
from typing import Dict, List, Any, Optional

class SupervisionReportParser:
    """監造報表解析器"""

    def __init__(self):
        # 更新正則表達式以匹配實際檔案內容
        self.field_patterns = {
            'report_date': [r'填表日期[:：]?\s*(\d{3,4}年\d{1,2}月\d{1,2}日)'],
            'supervising_unit': [r'監造單位[:：]?'], # 只匹配關鍵字
            'project_progress': [r'施工進度[:：]?\s*([\d\.]+\s*%)'],
            'key_work_items': [r'施工內容[:：]?'],
            'inspections_and_audits': [r'抽查與稽核紀錄']
        }

    def parse(self, filepath: str) -> Dict[str, Any]:
        """
        解析監造報表檔案
        """
        try:
            workbook = openpyxl.load_workbook(filepath, data_only=True)
            
            parsed_data = {
                'source_file_name': filepath,
                'report_date': None,
                'supervising_unit': None,
                'weather': None,
                'project_progress': None,
                'key_work_items': [],
                'inspections_and_audits': []
            }

            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                self._extract_fields_from_sheet(sheet, parsed_data)

            return {'success': True, 'data': parsed_data}

        except Exception as e:
            return {'success': False, 'error': f"解析監造報表失敗: {str(e)}"}

    def _extract_fields_from_sheet(self, sheet, parsed_data):
        """從單一工作表中提取所有欄位"""
        for row_idx, row in enumerate(sheet.iter_rows(), 1):
            for col_idx, cell in enumerate(row, 1):
                if cell.value and isinstance(cell.value, str):
                    cell_text = cell.value.strip()
                    for field, patterns in self.field_patterns.items():
                        if not parsed_data.get(field):
                            for pattern in patterns:
                                match = re.search(pattern, cell_text)
                                if match:
                                    if field in ['key_work_items', 'inspections_and_audits']:
                                        # 表格型資料
                                        table_data = self._extract_table_data(sheet, row_idx, col_idx)
                                        if table_data:
                                            parsed_data[field] = table_data
                                    elif len(match.groups()) > 0:
                                        # 值在正則表達式中
                                        parsed_data[field] = self._clean_value(field, match.group(1))
                                    else:
                                        # 值在旁邊的儲存格
                                        if col_idx < sheet.max_column:
                                            value_cell = sheet.cell(row=row_idx, column=col_idx + 1)
                                            parsed_data[field] = self._clean_value(field, value_cell.value)
                                    break # 找到後就不用再匹配這個欄位了

    def _clean_value(self, field: str, value: Any) -> Any:
        """清理和轉換提取到的值"""
        if value is None:
            return None
        value_str = str(value).strip()
        
        if field == 'project_progress':
            try:
                return float(value_str.replace('%', '').strip())
            except (ValueError, TypeError):
                return 0.0
        
        if field == 'report_date':
            match = re.match(r'(\d{3,4})年(\d{1,2})月(\d{1,2})日', value_str)
            if match:
                year, month, day = match.groups()
                if len(year) == 3:
                    year = int(year) + 1911
                return f"{year}-{int(month):02d}-{int(day):02d}"
        
        return value_str

    def _extract_table_data(self, sheet, start_row: int, start_col: int) -> List[str]:
        """從指定位置開始，提取下方的表格資料"""
        table_data = []
        # 從起始儲存格的下一行開始讀取
        for row_idx in range(start_row + 1, sheet.max_row + 1):
            # 通常工作項目在關鍵字的下一欄，但這裡我們假設它在同一欄或下一欄
            cell_value = sheet.cell(row=row_idx, column=start_col + 1).value
            if not cell_value:
                 cell_value = sheet.cell(row=row_idx, column=start_col).value

            if cell_value and isinstance(cell_value, str) and cell_value.strip():
                table_data.append(cell_value.strip())
            else:
                if len(table_data) > 0:
                    break
        return table_data
