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
    
    # 移除所有直接操作 Excel 的方法，改為使用 MCP 工具
    # 這些功能現在通過 excel_operations 和 format_comparator_mcp 工具實現
    
    def _extract_columns_info(self, structure: Dict[str, Any]) -> List[Dict[str, Any]]:
        """提取欄位資訊 - 使用MCP工具"""
        try:
            # 使用MCP工具提取欄位資訊
            extract_result = self.mcp_registry.call_tool('format_comparator_mcp', {
                'operation': 'extract_columns_info',
                'structure': structure
            })
            
            if extract_result.get('success'):
                return extract_result.get('columns', [])
            else:
                self._log_error(f"提取欄位資訊失敗: {extract_result.get('error')}")
                return []
        except Exception as e:
            self._log_error(f"提取欄位資訊異常: {e}")
            return []
    
    def _find_matching_column(self, column: Dict[str, Any], 
                            column_list: List[Dict[str, Any]]) -> bool:
        """找到匹配的欄位 - 使用MCP工具"""
        try:
            # 使用MCP工具進行欄位匹配
            match_result = self.mcp_registry.call_tool('format_comparator_mcp', {
                'operation': 'find_matching_column',
                'target_column': column,
                'column_list': column_list,
                'threshold': self.adaptation_rules.get('column_matching_threshold', 0.8)
            })
            
            return match_result.get('matched', False)
        except Exception as e:
            self._log_error(f"欄位匹配異常: {e}")
            return False
    
    def _extract_table_positions(self, structure: Dict[str, Any]) -> List[Dict[str, Any]]:
        """提取表格位置資訊 - 使用MCP工具"""
        try:
            # 使用MCP工具提取表格位置
            extract_result = self.mcp_registry.call_tool('format_comparator_mcp', {
                'operation': 'extract_table_positions',
                'structure': structure
            })
            
            if extract_result.get('success'):
                return extract_result.get('tables', [])
            else:
                self._log_error(f"提取表格位置失敗: {extract_result.get('error')}")
                return []
        except Exception as e:
            self._log_error(f"提取表格位置異常: {e}")
            return []