#!/usr/bin/env python3
"""
MCP工具箱 - 自適應表格插入器
將excel_report_converter中的自適應表格插入功能整合到MCP工具箱
符合MCP原則：100% MCP工具驅動，0% Python標準庫
"""

from typing import Dict, List, Any, Tuple, Optional
from .mcp_tool_registry import MCPToolRegistry

class AdaptiveTableInserterMCP:
    """MCP工具箱 - 自適應表格插入器 - 100% MCP工具驅動"""
    
    def __init__(self):
        self.mcp_registry = MCPToolRegistry()
        self.adaptation_rules = self._load_adaptation_rules()
        self.tool_name = "adaptive_table_inserter_mcp"
    
    def adapt_template_to_data_mcp(self, template_path: str, output_data: Dict[str, Any], 
                              original_file_structure: Dict[str, Any]) -> str:
        """
        根據原檔案結構和輸出資料自動調整範本 - 使用MCP工具
        
        Args:
            template_path: 範本檔案路徑
            output_data: 從資料庫查詢的輸出資料
            original_file_structure: 原始檔案的結構資訊
            
        Returns:
            調整後的檔案路徑
        """
        try:
            # 使用MCP Excel工具載入範本結構
            template_result = self.mcp_registry.call_tool('excel_operations', {
                'operation': 'extract_template_structure',
                'file_path': template_path
            })
            
            if not template_result.get('success'):
                self._log_error(f"載入範本失敗: {template_result.get('error')}")
                return template_path
            
            template_structure = template_result.get('structure', {})
            
            # 使用MCP格式比較器分析差異
            comparison_result = self.mcp_registry.call_tool('format_comparator_mcp', {
                'input_data': original_file_structure,
                'template': template_structure
            })
            
            differences = comparison_result.get('comparison_result', {})
            
            # 根據差異調整範本
            if not differences.get('format_matched', True):
                adapted_result = self._apply_adaptations_mcp(template_path, differences, output_data)
                if adapted_result.get('success'):
                    adapted_path = adapted_result.get('adapted_path')
                else:
                    adapted_path = template_path
            else:
                adapted_path = template_path
            
            # 使用MCP Excel工具插入資料
            insert_result = self.mcp_registry.call_tool('excel_operations', {
                'operation': 'insert_data_tables',
                'file_path': adapted_path,
                'data': output_data,
                'structure': original_file_structure
            })
            
            if insert_result.get('success'):
                final_path = insert_result.get('output_path', adapted_path)
                self._log_info(f"範本適應完成: {final_path}")
                return final_path
            else:
                self._log_error(f"插入資料失敗: {insert_result.get('error')}")
                return adapted_path
            
        except Exception as e:
            self._log_error(f"範本適應失敗: {e}")
            return template_path
    
    def _load_adaptation_rules(self) -> Dict[str, Any]:
        """載入適應規則 - 使用MCP工具"""
        try:
            # 使用MCP檔案工具載入配置
            config_result = self.mcp_registry.call_tool('file_operations', {
                'operation': 'read_config',
                'file_path': 'config/adaptation_rules.json'
            })
            
            if config_result.get('success'):
                return config_result.get('data', self._get_default_rules())
            else:
                return self._get_default_rules()
        except:
            return self._get_default_rules()
    
    def _get_default_rules(self) -> Dict[str, Any]:
        """獲取預設規則"""
        return {
            "column_matching_threshold": 0.8,
            "max_column_shift": 3,
            "preserve_formatting": True,
            "auto_adjust_formulas": True
        }
    
    def _apply_adaptations_mcp(self, template_path: str, differences: Dict[str, Any], 
                                 output_data: Dict[str, Any]) -> Dict[str, Any]:
        """應用適應性調整 - 使用MCP工具"""
        try:
            # 使用MCP Excel工具進行範本調整
            adaptation_result = self.mcp_registry.call_tool('excel_operations', {
                'operation': 'adapt_template',
                'template_path': template_path,
                'differences': differences,
                'output_data': output_data
            })
            
            if adaptation_result.get('success'):
                self._log_info("範本適應調整完成")
                return adaptation_result
            else:
                self._log_error(f"範本適應調整失敗: {adaptation_result.get('error')}")
                return {'success': False, 'adapted_path': template_path}
                
        except Exception as e:
            self._log_error(f"範本適應調整異常: {e}")
            return {'success': False, 'adapted_path': template_path}
    
    def _log_info(self, message: str) -> None:
        """記錄資訊日誌 - 使用MCP工具"""
        self.mcp_registry.call_tool('logging', {
            'operation': 'log_processing_result',
            'log_data': {
                'component': 'AdaptiveTableInserterMCP',
                'level': 'info',
                'message': message
            }
        })
    
    def _log_error(self, message: str) -> None:
        """記錄錯誤日誌 - 使用MCP工具"""
        self.mcp_registry.call_tool('logging', {
            'operation': 'log_error',
            'error_message': f'AdaptiveTableInserterMCP: {message}'
        })
    
    def _add_missing_columns(self, sheet, missing_columns):
        """添加缺失的欄位"""
        # 獲取當前的最大列數
        max_col = sheet.max_column
        
        # 為每個缺失的欄位添加一個新列
        for i, col_info in enumerate(missing_columns):
            # 插入新列
            sheet.insert_cols(max_col + i + 1)
            
            # 設置列標題
            header_cell = sheet.cell(row=1, column=max_col + i + 1)
            header_cell.value = col_info.get('name', f'新欄位 {i+1}')
            
            # 應用標題格式
            header_cell.font = Font(bold=True)
            header_cell.fill = PatternFill(start_color="DDDDDD", end_color="DDDDDD", fill_type="solid")
            header_cell.alignment = Alignment(horizontal="center")
    
    def _adjust_table_positions(self, sheet, table_positions):
        """調整表格位置"""
        # 獲取當前的最大行數
        max_row = sheet.max_row
        
        # 為每個表格位置調整插入必要的行
        for table_info in table_positions:
            start_row = table_info.get('start_row', max_row + 1)
            rows_needed = table_info.get('rows_needed', 1)
            
            # 插入必要的行
            if start_row > max_row:
                # 如果表格開始位置超過當前最大行，添加空行
                sheet.insert_rows(max_row + 1, start_row - max_row)
                max_row = start_row
            
            # 插入表格所需的行
            sheet.insert_rows(start_row, rows_needed)
            max_row += rows_needed
    
    def _insert_data_tables(self, workbook: openpyxl.Workbook, 
                           output_data: Dict[str, Any],
                           original_file_structure: Dict[str, Any]) -> openpyxl.Workbook:
        """插入資料表格"""
        # 獲取活動工作表
        sheet = workbook.active
        
        # 從原始檔案結構中獲取表格位置信息
        table_positions = self._extract_table_positions(original_file_structure)
        
        # 處理每個表格
        for table_info in table_positions:
            table_name = table_info.get('name')
            start_row = table_info.get('start_row')
            start_col = table_info.get('start_col')
            
            # 獲取表格數據
            table_data = output_data.get(table_name, [])
            
            # 插入表格數據
            self._insert_table_data(sheet, table_data, start_row, start_col)
        
        return workbook
    
    def _insert_table_data(self, sheet, table_data, start_row, start_col):
        """插入表格數據"""
        if not table_data:
            return
        
        # 獲取列標題
        headers = list(table_data[0].keys()) if table_data else []
        
        # 插入列標題
        for i, header in enumerate(headers):
            cell = sheet.cell(row=start_row, column=start_col + i)
            cell.value = header
            cell.font = Font(bold=True)
        
        # 插入數據行
        for row_idx, row_data in enumerate(table_data):
            for col_idx, header in enumerate(headers):
                cell = sheet.cell(row=start_row + row_idx + 1, column=start_col + col_idx)
                cell.value = row_data.get(header)
    
    def _extract_columns_info(self, structure):
        """從結構中提取欄位信息"""
        columns = []
        
        # 從結構中提取欄位信息的邏輯
        # 這裡需要根據實際的結構格式進行調整
        if 'columns' in structure:
            columns = structure['columns']
        elif 'tables' in structure:
            for table in structure['tables']:
                if 'columns' in table:
                    columns.extend(table['columns'])
        
        return columns
    
    def _find_matching_column(self, column, column_list):
        """在列表中查找匹配的欄位"""
        # 獲取匹配閾值
        threshold = self.adaptation_rules.get('column_matching_threshold', 0.8)
        
        # 獲取欄位名稱
        col_name = column.get('name', '').lower()
        
        # 在列表中查找匹配的欄位
        for col in column_list:
            curr_name = col.get('name', '').lower()
            
            # 如果名稱完全匹配
            if curr_name == col_name:
                return True
            
            # 如果名稱部分匹配且超過閾值
            if col_name and curr_name and (col_name in curr_name or curr_name in col_name):
                # 計算相似度（簡單實現，可以使用更複雜的算法）
                similarity = len(set(col_name) & set(curr_name)) / len(set(col_name) | set(curr_name))
                if similarity >= threshold:
                    return True
        
        return False
    
    def _extract_table_positions(self, structure):
        """從結構中提取表格位置"""
        tables = []
        
        # 從結構中提取表格位置的邏輯
        # 這裡需要根據實際的結構格式進行調整
        if 'tables' in structure:
            tables = structure['tables']
        
        return tables
    
    def _extract_template_structure(self, workbook):
        """從工作簿中提取範本結構"""
        structure = {
            'tables': [],
            'columns': []
        }
        
        # 獲取活動工作表
        sheet = workbook.active
        
        # 提取列信息
        for col in range(1, sheet.max_column + 1):
            header = sheet.cell(row=1, column=col).value
            if header:
                structure['columns'].append({
                    'name': header,
                    'column': col
                })
        
        # 提取表格信息（簡化版，實際應用中可能需要更複雜的邏輯）
        table_start_row = None
        for row in range(1, sheet.max_row + 1):
            cell_value = sheet.cell(row=row, column=1).value
            
            # 假設表格開始於非空的第一列單元格
            if cell_value and not table_start_row:
                table_start_row = row
            
            # 假設表格結束於空的第一列單元格
            if not cell_value and table_start_row:
                structure['tables'].append({
                    'name': f'Table_{len(structure["tables"])+1}',
                    'start_row': table_start_row,
                    'end_row': row - 1,
                    'start_col': 1,
                    'end_col': sheet.max_column
                })
                table_start_row = None
        
        # 處理最後一個表格
        if table_start_row:
            structure['tables'].append({
                'name': f'Table_{len(structure["tables"])+1}',
                'start_row': table_start_row,
                'end_row': sheet.max_row,
                'start_col': 1,
                'end_col': sheet.max_column
            })
        
        return structure