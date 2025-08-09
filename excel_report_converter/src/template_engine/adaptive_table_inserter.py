"""
自適應表格插入器
當輸出資料與範本不匹配時，自動調整範本並插入表格
"""

from typing import Dict, List, Any, Tuple, Optional
import copy
import json
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment

class AdaptiveTableInserter:
    """自適應表格插入器"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.adaptation_rules = self._load_adaptation_rules()
    
    def adapt_template_to_data(self, template_path: str, output_data: Dict[str, Any], 
                              original_file_structure: Dict[str, Any]) -> str:
        """
        根據原檔案結構和輸出資料自動調整範本
        
        Args:
            template_path: 範本檔案路徑
            output_data: 從資料庫查詢的輸出資料
            original_file_structure: 原始檔案的結構資訊
            
        Returns:
            調整後的檔案路徑
        """
        try:
            # 載入範本
            workbook = openpyxl.load_workbook(template_path)
            
            # 分析原檔案與範本的差異
            differences = self._analyze_structure_differences(
                original_file_structure, 
                self._extract_template_structure(workbook)
            )
            
            # 根據差異調整範本
            if differences['needs_adaptation']:
                workbook = self._apply_adaptations(workbook, differences, output_data)
            
            # 插入資料表格
            workbook = self._insert_data_tables(workbook, output_data, original_file_structure)
            
            # 儲存調整後的檔案
            adapted_path = template_path.replace('.xlsx', '_adapted.xlsx')
            workbook.save(adapted_path)
            
            return adapted_path
            
        except Exception as e:
            print(f"範本適應失敗: {e}")
            return template_path
    
    def _analyze_structure_differences(self, original: Dict[str, Any], 
                                     template: Dict[str, Any]) -> Dict[str, Any]:
        """分析原檔案與範本的結構差異"""
        differences = {
            'needs_adaptation': False,
            'missing_columns': [],
            'extra_columns': [],
            'table_position_changes': [],
            'format_differences': []
        }
        
        # 比較欄位結構
        original_columns = self._extract_columns_info(original)
        template_columns = self._extract_columns_info(template)
        
        # 找出缺失的欄位
        for col in original_columns:
            if not self._find_matching_column(col, template_columns):
                differences['missing_columns'].append(col)
                differences['needs_adaptation'] = True
        
        # 找出多餘的欄位
        for col in template_columns:
            if not self._find_matching_column(col, original_columns):
                differences['extra_columns'].append(col)
        
        # 檢查表格位置變化
        original_tables = self._extract_table_positions(original)
        template_tables = self._extract_table_positions(template)
        
        if len(original_tables) != len(template_tables):
            differences['table_position_changes'] = original_tables
            differences['needs_adaptation'] = True
        
        return differences
    
    def _apply_adaptations(self, workbook: openpyxl.Workbook, 
                          differences: Dict[str, Any], 
                          output_data: Dict[str, Any]) -> openpyxl.Workbook:
        """應用適應性調整"""
        
        for sheet_name in workbook.sheetnames:
            worksheet = workbook[sheet_name]
            
            # 處理缺失欄位
            if differences['missing_columns']:
                worksheet = self._insert_missing_columns(worksheet, differences['missing_columns'])
            
            # 處理表格位置變化
            if differences['table_position_changes']:
                worksheet = self._adjust_table_positions(worksheet, differences['table_position_changes'])
        
        return workbook
    
    def _insert_missing_columns(self, worksheet, missing_columns: List[Dict[str, Any]]):
        """插入缺失的欄位"""
        
        for col_info in missing_columns:
            # 找到適當的插入位置
            insert_position = self._find_best_insert_position(worksheet, col_info)
            
            # 插入欄位
            worksheet.insert_cols(insert_position)
            
            # 設定欄位標題
            header_cell = worksheet.cell(row=col_info.get('header_row', 1), column=insert_position)
            header_cell.value = col_info['name']
            
            # 應用樣式
            self._apply_header_style(header_cell)
            
            print(f"插入欄位: {col_info['name']} 於位置 {insert_position}")
        
        return worksheet
    
    def _insert_data_tables(self, workbook: openpyxl.Workbook, 
                           output_data: Dict[str, Any], 
                           original_structure: Dict[str, Any]) -> openpyxl.Workbook:
        """插入資料表格"""
        
        for sheet_name in workbook.sheetnames:
            worksheet = workbook[sheet_name]
            
            # 根據原始結構找到資料區域
            data_regions = self._identify_data_regions(original_structure, sheet_name)
            
            for region in data_regions:
                # 插入對應的資料
                self._insert_region_data(worksheet, region, output_data)
        
        return workbook
    
    def _insert_region_data(self, worksheet, region: Dict[str, Any], output_data: Dict[str, Any]):
        """插入區域資料"""
        
        region_type = region.get('type', 'table')
        start_row = region.get('start_row', 1)
        start_col = region.get('start_col', 1)
        
        if region_type == 'table':
            self._insert_table_data(worksheet, region, output_data, start_row, start_col)
        elif region_type == 'summary':
            self._insert_summary_data(worksheet, region, output_data, start_row, start_col)
        elif region_type == 'header':
            self._insert_header_data(worksheet, region, output_data, start_row, start_col)
    
    def _insert_table_data(self, worksheet, region: Dict[str, Any], 
                          output_data: Dict[str, Any], start_row: int, start_col: int):
        """插入表格資料"""
        
        # 獲取對應的資料
        table_data = self._get_table_data_for_region(region, output_data)
        
        if not table_data:
            return
        
        current_row = start_row
        
        # 插入資料行
        for row_data in table_data:
            current_col = start_col
            
            for field_name, value in row_data.items():
                # 找到對應的欄位位置
                col_position = self._find_column_position(worksheet, field_name, current_row - 1)
                if col_position:
                    current_col = col_position
                
                # 插入資料
                cell = worksheet.cell(row=current_row, column=current_col)
                cell.value = self._format_cell_value(value, field_name)
                
                # 應用資料樣式
                self._apply_data_style(cell, field_name)
                
                current_col += 1
            
            current_row += 1
        
        print(f"插入了 {len(table_data)} 行資料到區域 {region.get('name', 'unknown')}")
    
    def _get_table_data_for_region(self, region: Dict[str, Any], 
                                  output_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """獲取區域對應的表格資料"""
        
        region_name = region.get('name', '')
        
        # 根據區域名稱匹配資料
        if '日報' in region_name or 'daily' in region_name.lower():
            return output_data.get('daily_records', [])
        elif '週報' in region_name or 'weekly' in region_name.lower():
            return output_data.get('weekly_records', [])
        elif '月報' in region_name or 'monthly' in region_name.lower():
            return output_data.get('monthly_records', [])
        else:
            # 預設返回主要資料
            return output_data.get('records', [])
    
    def _format_cell_value(self, value: Any, field_name: str) -> Any:
        """格式化儲存格值"""
        
        if value is None:
            return ""
        
        # 日期格式化
        if '日期' in field_name and isinstance(value, str):
            try:
                from datetime import datetime
                dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
                return dt.strftime('%Y-%m-%d')
            except:
                return value
        
        # 金額格式化
        if '金額' in field_name or '費用' in field_name:
            try:
                return float(value)
            except:
                return value
        
        return value
    
    def _apply_header_style(self, cell):
        """應用標題樣式"""
        cell.font = Font(name='Arial', size=11, bold=True)
        cell.fill = PatternFill(start_color='E0E0E0', end_color='E0E0E0', fill_type='solid')
        cell.border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    def _apply_data_style(self, cell, field_name: str):
        """應用資料樣式"""
        cell.font = Font(name='Arial', size=10)
        cell.border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # 根據欄位類型設定對齊方式
        if '金額' in field_name or '數量' in field_name:
            cell.alignment = Alignment(horizontal='right', vertical='center')
        else:
            cell.alignment = Alignment(horizontal='left', vertical='center')
    
    def _load_adaptation_rules(self) -> Dict[str, Any]:
        """載入適應規則"""
        return {
            'column_mapping': {
                '填報日期': ['date', 'report_date', '日期'],
                '工程名稱': ['project_name', 'project', '專案'],
                '填報人員': ['reporter', 'author', '負責人'],
                '實際花費': ['actual_cost', 'cost', '金額', '費用']
            },
            'required_columns': [
                '填報日期', '工程名稱', '填報人員'
            ],
            'table_detection_keywords': [
                '施工項目', '工程進度', '材料使用', '人員配置'
            ]
        }
    
    def _extract_columns_info(self, structure: Dict[str, Any]) -> List[Dict[str, Any]]:
        """提取欄位資訊"""
        columns = []
        
        for sheet in structure.get('sheets', []):
            for row_idx, row in enumerate(sheet.get('rows', [])):
                for col_idx, cell in enumerate(row.get('cells', [])):
                    if self._is_column_header(cell):
                        columns.append({
                            'name': cell.get('value', ''),
                            'position': col_idx,
                            'sheet': sheet.get('name', ''),
                            'row': row_idx
                        })
        
        return columns
    
    def _is_column_header(self, cell: Dict[str, Any]) -> bool:
        """判斷是否為欄位標題"""
        value = cell.get('value', '')
        if not value:
            return False
        
        # 檢查是否包含常見的欄位關鍵字
        keywords = ['日期', '名稱', '金額', '數量', '備註', '狀態', '進度']
        return any(keyword in str(value) for keyword in keywords)
    
    def _find_matching_column(self, col: Dict[str, Any], columns: List[Dict[str, Any]]) -> bool:
        """找到匹配的欄位"""
        col_name = col['name']
        
        for other_col in columns:
            if col_name == other_col['name']:
                return True
            
            # 檢查別名匹配
            mapping = self.adaptation_rules.get('column_mapping', {})
            if col_name in mapping:
                for alias in mapping[col_name]:
                    if alias in other_col['name']:
                        return True
        
        return False
    
    def _extract_table_positions(self, structure: Dict[str, Any]) -> List[Dict[str, Any]]:
        """提取表格位置"""
        tables = []
        
        for sheet in structure.get('sheets', []):
            # 簡化的表格檢測邏輯
            tables.append({
                'sheet': sheet.get('name', ''),
                'start_row': 1,
                'start_col': 1,
                'type': 'data_table'
            })
        
        return tables
    
    def _extract_template_structure(self, workbook: openpyxl.Workbook) -> Dict[str, Any]:
        """提取範本結構"""
        structure = {'sheets': []}
        
        for sheet_name in workbook.sheetnames:
            worksheet = workbook[sheet_name]
            sheet_info = {
                'name': sheet_name,
                'rows': []
            }
            
            for row in worksheet.iter_rows(values_only=True):
                row_info = {
                    'cells': [{'value': cell} for cell in row if cell is not None]
                }
                if row_info['cells']:  # 只添加非空行
                    sheet_info['rows'].append(row_info)
            
            structure['sheets'].append(sheet_info)
        
        return structure
    
    def _find_best_insert_position(self, worksheet, col_info: Dict[str, Any]) -> int:
        """找到最佳插入位置"""
        # 簡化邏輯：在最後一欄後插入
        return worksheet.max_column + 1
    
    def _adjust_table_positions(self, worksheet, position_changes: List[Dict[str, Any]]):
        """調整表格位置"""
        # 這裡可以實現更複雜的表格位置調整邏輯
        return worksheet
    
    def _identify_data_regions(self, original_structure: Dict[str, Any], 
                              sheet_name: str) -> List[Dict[str, Any]]:
        """識別資料區域"""
        regions = []
        
        # 簡化的區域識別
        regions.append({
            'name': 'main_data',
            'type': 'table',
            'start_row': 2,  # 假設第一行是標題
            'start_col': 1
        })
        
        return regions
    
    def _find_column_position(self, worksheet, field_name: str, header_row: int) -> Optional[int]:
        """找到欄位位置"""
        for col in range(1, worksheet.max_column + 1):
            cell_value = worksheet.cell(row=header_row, column=col).value
            if cell_value and field_name in str(cell_value):
                return col
        return None
    
    def _insert_summary_data(self, worksheet, region: Dict[str, Any], 
                           output_data: Dict[str, Any], start_row: int, start_col: int):
        """插入摘要資料"""
        summary = output_data.get('summary', {})
        
        for key, value in summary.items():
            cell = worksheet.cell(row=start_row, column=start_col)
            cell.value = f"{key}: {value}"
            start_row += 1
    
    def _insert_header_data(self, worksheet, region: Dict[str, Any], 
                          output_data: Dict[str, Any], start_row: int, start_col: int):
        """插入標題資料"""
        header = output_data.get('header', {})
        
        for key, value in header.items():
            cell = worksheet.cell(row=start_row, column=start_col)
            cell.value = value
            self._apply_header_style(cell)
            start_col += 1