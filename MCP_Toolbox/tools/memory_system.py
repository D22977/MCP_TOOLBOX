#!/usr/bin/env python3
"""
MCP Memory System
完全使用 MCP 工具的記憶系統，用於存儲和檢索處理結果、配置和狀態信息
"""

from typing import Dict, List, Any, Optional
from mcp_tool_registry import MCPToolRegistry

class MCPMemorySystem:
    """使用 MCP 工具的記憶系統"""
    
    def __init__(self):
        self.mcp_registry = MCPToolRegistry()
        self.memory_stats = {
            'operations_count': 0,
            'storage_calls': 0,
            'retrieval_calls': 0,
            'errors_count': 0
        }
    
    def store_processing_result(self, data: Dict[str, Any]) -> bool:
        """存儲處理結果 - 使用MCP工具"""
        try:
            # 生成唯一標識符
            timestamp_result = self.mcp_registry.call_tool('datetime_utils', {
                'operation': 'get_current_timestamp'
            })
            timestamp = timestamp_result.get('timestamp', 0)
            
            # 準備存儲數據
            storage_data = {
                'timestamp': timestamp,
                'type': 'processing_result',
                'data': data
            }
            
            # 使用檔案操作工具存儲
            storage_result = self.mcp_registry.call_tool('file_operations', {
                'operation': 'write_json',
                'file_path': f'memory/processing_results_{timestamp}.json',
                'data': storage_data
            })
            
            if storage_result.get('success'):
                self.memory_stats['storage_calls'] += 1
                self.memory_stats['operations_count'] += 1
                
                # 記錄到日誌
                self.mcp_registry.call_tool('logging', {
                    'level': 'info',
                    'message': f'Stored processing result with timestamp {timestamp}'
                })
                return True
            else:
                self.memory_stats['errors_count'] += 1
                return False
                
        except Exception as e:
            self.memory_stats['errors_count'] += 1
            # 記錄錯誤
            self.mcp_registry.call_tool('logging', {
                'level': 'error',
                'message': f'Failed to store processing result: {str(e)}'
            })
            return False
    
    def retrieve_processing_results(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """檢索處理結果 - 使用MCP工具"""
        try:
            # 使用檔案操作工具列出記憶文件
            list_result = self.mcp_registry.call_tool('file_operations', {
                'operation': 'list_files',
                'directory': 'memory',
                'pattern': 'processing_results_*.json'
            })
            
            if not list_result.get('success'):
                return []
            
            results = []
            files = list_result.get('files', [])
            
            for file_path in files:
                # 讀取每個結果文件
                read_result = self.mcp_registry.call_tool('file_operations', {
                    'operation': 'read_json',
                    'file_path': file_path
                })
                
                if read_result.get('success'):
                    data = read_result.get('data', {})
                    
                    # 應用過濾器
                    if filters:
                        if self._matches_filters(data, filters):
                            results.append(data)
                    else:
                        results.append(data)
            
            self.memory_stats['retrieval_calls'] += 1
            self.memory_stats['operations_count'] += 1
            
            return results
            
        except Exception as e:
            self.memory_stats['errors_count'] += 1
            # 記錄錯誤
            self.mcp_registry.call_tool('logging', {
                'level': 'error',
                'message': f'Failed to retrieve processing results: {str(e)}'
            })
            return []
    
    def store_configuration(self, config_name: str, config_data: Dict[str, Any]) -> bool:
        """存儲配置 - 使用MCP工具"""
        try:
            # 準備配置數據
            timestamp_result = self.mcp_registry.call_tool('datetime_utils', {
                'operation': 'get_current_iso_time'
            })
            
            storage_data = {
                'config_name': config_name,
                'timestamp': timestamp_result.get('timestamp', ''),
                'data': config_data
            }
            
            # 使用檔案操作工具存儲配置
            storage_result = self.mcp_registry.call_tool('file_operations', {
                'operation': 'write_json',
                'file_path': f'memory/config_{config_name}.json',
                'data': storage_data
            })
            
            if storage_result.get('success'):
                self.memory_stats['storage_calls'] += 1
                self.memory_stats['operations_count'] += 1
                return True
            else:
                self.memory_stats['errors_count'] += 1
                return False
                
        except Exception as e:
            self.memory_stats['errors_count'] += 1
            return False
    
    def retrieve_configuration(self, config_name: str) -> Optional[Dict[str, Any]]:
        """檢索配置 - 使用MCP工具"""
        try:
            # 使用檔案操作工具讀取配置
            read_result = self.mcp_registry.call_tool('file_operations', {
                'operation': 'read_json',
                'file_path': f'memory/config_{config_name}.json'
            })
            
            if read_result.get('success'):
                self.memory_stats['retrieval_calls'] += 1
                self.memory_stats['operations_count'] += 1
                return read_result.get('data', {})
            else:
                return None
                
        except Exception as e:
            self.memory_stats['errors_count'] += 1
            return None
    
    def store_session_state(self, session_id: str, state_data: Dict[str, Any]) -> bool:
        """存儲會話狀態 - 使用MCP工具"""
        try:
            # 準備會話數據
            timestamp_result = self.mcp_registry.call_tool('datetime_utils', {
                'operation': 'get_current_iso_time'
            })
            
            storage_data = {
                'session_id': session_id,
                'timestamp': timestamp_result.get('timestamp', ''),
                'state': state_data
            }
            
            # 使用檔案操作工具存儲會話狀態
            storage_result = self.mcp_registry.call_tool('file_operations', {
                'operation': 'write_json',
                'file_path': f'memory/session_{session_id}.json',
                'data': storage_data
            })
            
            if storage_result.get('success'):
                self.memory_stats['storage_calls'] += 1
                self.memory_stats['operations_count'] += 1
                return True
            else:
                self.memory_stats['errors_count'] += 1
                return False
                
        except Exception as e:
            self.memory_stats['errors_count'] += 1
            return False
    
    def retrieve_session_state(self, session_id: str) -> Optional[Dict[str, Any]]:
        """檢索會話狀態 - 使用MCP工具"""
        try:
            # 使用檔案操作工具讀取會話狀態
            read_result = self.mcp_registry.call_tool('file_operations', {
                'operation': 'read_json',
                'file_path': f'memory/session_{session_id}.json'
            })
            
            if read_result.get('success'):
                self.memory_stats['retrieval_calls'] += 1
                self.memory_stats['operations_count'] += 1
                return read_result.get('data', {})
            else:
                return None
                
        except Exception as e:
            self.memory_stats['errors_count'] += 1
            return None
    
    def cleanup_old_data(self, days_to_keep: int = 30) -> bool:
        """清理舊數據 - 使用MCP工具"""
        try:
            # 計算截止時間
            cutoff_result = self.mcp_registry.call_tool('datetime_utils', {
                'operation': 'calculate_past_time',
                'days': days_to_keep
            })
            
            if not cutoff_result.get('success'):
                return False
            
            cutoff_timestamp = cutoff_result.get('timestamp', 0)
            
            # 列出所有記憶文件
            list_result = self.mcp_registry.call_tool('file_operations', {
                'operation': 'list_files',
                'directory': 'memory',
                'pattern': '*.json'
            })
            
            if not list_result.get('success'):
                return False
            
            files_deleted = 0
            for file_path in list_result.get('files', []):
                # 檢查文件時間戳
                file_info_result = self.mcp_registry.call_tool('file_operations', {
                    'operation': 'get_file_info',
                    'file_path': file_path
                })
                
                if file_info_result.get('success'):
                    file_timestamp = file_info_result.get('modified_time', 0)
                    
                    if file_timestamp < cutoff_timestamp:
                        # 刪除舊文件
                        delete_result = self.mcp_registry.call_tool('file_operations', {
                            'operation': 'delete_file',
                            'file_path': file_path
                        })
                        
                        if delete_result.get('success'):
                            files_deleted += 1
            
            # 記錄清理結果
            self.mcp_registry.call_tool('logging', {
                'level': 'info',
                'message': f'Cleaned up {files_deleted} old memory files'
            })
            
            return True
            
        except Exception as e:
            self.memory_stats['errors_count'] += 1
            self.mcp_registry.call_tool('logging', {
                'level': 'error',
                'message': f'Failed to cleanup old data: {str(e)}'
            })
            return False
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """獲取記憶系統統計 - 使用MCP工具"""
        try:
            # 獲取當前時間
            time_result = self.mcp_registry.call_tool('datetime_utils', {
                'operation': 'get_current_iso_time'
            })
            
            # 獲取記憶目錄大小
            size_result = self.mcp_registry.call_tool('file_operations', {
                'operation': 'get_directory_size',
                'directory': 'memory'
            })
            
            stats = {
                **self.memory_stats,
                'current_time': time_result.get('timestamp', ''),
                'memory_size_bytes': size_result.get('size', 0),
                'success_rate': (self.memory_stats['operations_count'] - self.memory_stats['errors_count']) / max(self.memory_stats['operations_count'], 1)
            }
            
            return stats
            
        except Exception as e:
            return {
                **self.memory_stats,
                'current_time': 'unknown',
                'memory_size_bytes': 0,
                'success_rate': 0,
                'error': str(e)
            }
    
    def _matches_filters(self, data: Dict[str, Any], filters: Dict[str, Any]) -> bool:
        """檢查數據是否匹配過濾器"""
        try:
            for key, value in filters.items():
                if key not in data:
                    return False
                
                if isinstance(value, dict) and 'operation' in value:
                    # 支持比較操作
                    operation = value['operation']
                    compare_value = value['value']
                    data_value = data[key]
                    
                    if operation == 'equals' and data_value != compare_value:
                        return False
                    elif operation == 'greater_than' and data_value <= compare_value:
                        return False
                    elif operation == 'less_than' and data_value >= compare_value:
                        return False
                    elif operation == 'contains' and compare_value not in str(data_value):
                        return False
                else:
                    # 簡單相等比較
                    if data[key] != value:
                        return False
            
            return True
            
        except Exception:
            return False

# 全局記憶系統實例
_memory_system = None

def get_memory_system() -> MCPMemorySystem:
    """獲取全局記憶系統實例"""
    global _memory_system
    if _memory_system is None:
        _memory_system = MCPMemorySystem()
    return _memory_system

def store_processing_result(data: Dict[str, Any]) -> bool:
    """便捷函數：存儲處理結果"""
    return get_memory_system().store_processing_result(data)

def retrieve_processing_results(filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """便捷函數：檢索處理結果"""
    return get_memory_system().retrieve_processing_results(filters)

def store_configuration(config_name: str, config_data: Dict[str, Any]) -> bool:
    """便捷函數：存儲配置"""
    return get_memory_system().store_configuration(config_name, config_data)

def retrieve_configuration(config_name: str) -> Optional[Dict[str, Any]]:
    """便捷函數：檢索配置"""
    return get_memory_system().retrieve_configuration(config_name)