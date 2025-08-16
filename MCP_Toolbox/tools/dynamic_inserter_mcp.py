"""MCP動態插入器
處理格式差異的動態插入邏輯 - 符合MCP原則
"""

from typing import Dict, List, Any, Optional
from .mcp_tool_registry import MCPToolRegistry


class DynamicInserterMCP:
    """MCP動態插入器 - 100% MCP工具驅動"""
    
    def __init__(self):
        self.mcp_registry = MCPToolRegistry()
        
    def process_format_differences(self, report_data: Dict[str, Any], 
                                 template_structure: Dict[str, Any],
                                 differences: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        處理格式差異的動態插入
        
        Args:
            report_data: 報表資料
            template_structure: 範本結構
            differences: 格式差異列表
            
        Returns:
            處理後的資料
        """
        try:
            processed_data = report_data.copy()
            
            # 處理每個差異
            for difference in differences:
                processed_data = self._handle_single_difference(
                    processed_data, template_structure, difference
                )
            
            # 記錄處理結果
            self._log_processing_result(differences, processed_data)
            
            return processed_data
            
        except Exception as e:
            # 使用MCP日誌工具記錄錯誤
            self.mcp_registry.call_tool('logging', {
                'operation': 'log_error',
                'error_message': f'動態插入處理失敗: {e}'
            })
            return report_data
    
    def _handle_single_difference(self, data: Dict[str, Any], 
                                template_structure: Dict[str, Any],
                                difference: Dict[str, Any]) -> Dict[str, Any]:
        """處理單個格式差異"""
        difference_type = difference.get('type')
        
        if difference_type == 'missing_field':
            return self._handle_missing_field(data, difference)
        elif difference_type == 'extra_field':
            return self._handle_extra_field(data, difference)
        elif difference_type == 'position_change':
            return self._handle_position_change(data, difference)
        elif difference_type == 'data_type_mismatch':
            return self._handle_data_type_mismatch(data, difference)
        else:
            return data
    
    def _handle_missing_field(self, data: Dict[str, Any], 
                            difference: Dict[str, Any]) -> Dict[str, Any]:
        """處理缺失欄位"""
        try:
            field_name = difference.get('field_name')
            default_value = difference.get('default_value', '')
            
            if not field_name:
                return data
            
            # 在記錄中添加缺失欄位
            records = data.get('records', [])
            for record in records:
                if field_name not in record:
                    record[field_name] = default_value
            
            # 使用MCP日誌工具記錄
            self.mcp_registry.call_tool('logging', {
                'operation': 'log_processing_result',
                'log_data': {
                    'action': 'add_missing_field',
                    'field_name': field_name,
                    'default_value': default_value,
                    'affected_records': len(records)
                }
            })
            
            return data
            
        except Exception as e:
            self.mcp_registry.call_tool('logging', {
                'operation': 'log_error',
                'error_message': f'處理缺失欄位失敗: {e}'
            })
            return data
    
    def _handle_extra_field(self, data: Dict[str, Any], 
                          difference: Dict[str, Any]) -> Dict[str, Any]:
        """處理額外欄位"""
        try:
            field_name = difference.get('field_name')
            action = difference.get('action', 'keep')  # keep, remove, rename
            
            if not field_name:
                return data
            
            records = data.get('records', [])
            
            if action == 'r
            emove':
                # 移除額外欄位
                for record in records:
                    if field_name in record:
                        del record[field_name]
                        
            elif action == 'rename':
                # 重命名欄位
                new_name = difference.get('new_name', field_name)
                for record in records:
                    if field_name in record:
                        record[new_name] = record.pop(field_name)
            
            # 記錄處理結果
            self.mcp_registry.call_tool('logging', {
                'operation': 'log_processing_result',
                'log_data': {
                    'action': f'handle_extra_field_{action}',
                    'field_name': field_name,
                    'affected_records': len(records)
                }
            })
            
            return data
            
        except Exception as e:
            self.mcp_registry.call_tool('logging', {
                'operation': 'log_error',
                'error_message': f'處理額外欄位失敗: {e}'
            })
            return data
    
    def _handle_position_change(self, data: Dict[str, Any], 
                              difference: Dict[str, Any]) -> Dict[str, Any]:
        """處理位置變更"""
        try:
            field_name = difference.get('field_name')
            old_position = difference.get('old_position')
            new_position = difference.get('new_position')
            
            if not field_name:
                return data
            
            # 位置變更主要影響輸出時的欄位順序
            # 在資料結構中記錄新的位置資訊
            if 'field_positions' not in data:
                data['field_positions'] = {}
            
            data['field_positions'][field_name] = new_position
            
            # 記錄處理結果
            self.mcp_registry.call_tool('logging', {
                'operation': 'log_processing_result',
                'log_data': {
                    'action': 'update_field_position',
                    'field_name': field_name,
                    'old_position': old_position,
                    'new_position': new_position
                }
            })
            
            return data
            
        except Exception as e:
            self.mcp_registry.call_tool('logging', {
                'operation': 'log_error',
                'error_message': f'處理位置變更失敗: {e}'
            })
            return data
    
    def _handle_data_type_mismatch(self, data: Dict[str, Any], 
                                 difference: Dict[str, Any]) -> Dict[str, Any]:
        """處理資料類型不匹配"""
        try:
            field_name = difference.get('field_name')
            expected_type = difference.get('expected_type')
            current_type = difference.get('current_type')
            
            if not field_name or not expected_type:
                return data
            
            records = data.get('records', [])
            converted_count = 0
            
            for record in records:
                if field_name in record:
                    old_value = record[field_name]
                    new_value = self._convert_data_type(old_value, expected_type)
                    
                    if new_value is not None:
                        record[field_name] = new_value
                        converted_count += 1
            
            # 記錄處理結果
            self.mcp_registry.call_tool('logging', {
                'operation': 'log_processing_result',
                'log_data': {
                    'action': 'convert_data_type',
                    'field_name': field_name,
                    'from_type': current_type,
                    'to_type': expected_type,
                    'converted_records': converted_count
                }
            })
            
            return data
            
        except Exception as e:
            self.mcp_registry.call_tool('logging', {
                'operation': 'log_error',
                'error_message': f'處理資料類型不匹配失敗: {e}'
            })
            return data
    
    def _convert_data_type(self, value: Any, target_type: str) -> Any:
        """轉換資料類型"""
        try:
            if target_type == 'string':
                return str(value)
            elif target_type == 'integer':
                if isinstance(value, str):
                    # 移除非數字字符
                    numeric_str = ''.join(c for c in value if c.isdigit() or c == '-')
                    return int(numeric_str) if numeric_str else 0
                return int(float(value))
            elif target_type == 'float':
                if isinstance(value, str):
                    # 移除非數字字符（保留小數點）
                    numeric_str = ''.join(c for c in value if c.isdigit() or c in '.-')
                    return float(numeric_str) if numeric_str else 0.0
                return float(value)
            elif target_type == 'percentage':
                if isinstance(value, str):
                    # 移除百分號並轉換為小數
                    numeric_str = value.replace('%', '').strip()
                    return float(numeric_str) / 100 if numeric_str else 0.0
                return float(value)
            else:
                return value
                
        except (ValueError, TypeError):
            return None
    
    def _log_processing_result(self, differences: List[Dict[str, Any]], 
                             processed_data: Dict[str, Any]):
        """記錄處理結果"""
        try:
            # 使用MCP時間工具獲取當前時間
            time_result = self.mcp_registry.call_tool('datetime_utils', {
                'operation': 'get_current_iso_time'
            })
            
            log_data = {
                'processed_at': time_result.get('timestamp', ''),
                'total_differences': len(differences),
                'difference_types': list(set(d.get('type') for d in differences)),
                'records_processed': len(processed_data.get('records', [])),
                'success': True
            }
            
            # 使用MCP日誌工具記錄
            self.mcp_registry.call_tool('logging', {
                'operation': 'log_processing_result',
                'log_data': log_data
            })
            
        except Exception as e:
            self.mcp_registry.call_tool('logging', {
                'operation': 'log_error',
                'error_message': f'記錄處理結果失敗: {e}'
            })
    
    def get_supported_difference_types(self) -> List[str]:
        """獲取支援的差異類型"""
        return [
            'missing_field',
            'extra_field', 
            'position_change',
            'data_type_mismatch'
        ]
    
    def validate_difference_format(self, difference: Dict[str, Any]) -> bool:
        """驗證差異格式"""
        required_fields = ['type']
        
        # 檢查必要欄位
        for field in required_fields:
            if field not in difference:
                return False
        
        # 檢查差異類型是否支援
        if difference['type'] not in self.get_supported_difference_types():
            return False
        
        return True