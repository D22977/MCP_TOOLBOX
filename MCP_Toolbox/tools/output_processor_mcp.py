"""MCP輸出處理器
處理從資料庫到最終輸出檔案的完整流程 - 符合MCP原則
"""

from typing import Dict, List, Any, Optional
from .mcp_tool_registry import MCPToolRegistry


class OutputProcessorMCP:
    """MCP輸出處理器 - 100% MCP工具驅動"""
    
    def __init__(self):
        self.mcp_registry = MCPToolRegistry()
        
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
            format_comparison = self._compare_with_template(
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
        """從資料庫獲取報表資料 - 使用MCP工具"""
        try:
            # 使用MCP資料庫工具獲取基本報表資訊
            db_result = self.mcp_registry.call_tool('database_query', {
                'query_type': 'get_report_by_id',
                'report_id': report_id
            })
            
            if not db_result.get('success'):
                return None
                
            report_info = db_result.get('data')
            if not report_info:
                return None
            
            # 使用MCP時間工具獲取當前時間
            time_result = self.mcp_registry.call_tool('datetime_utils', {
                'operation': 'get_current_iso_time'
            })
            
            # 構建報表資料結構
            report_data = {
                'header': {
                    'report_id': report_id,
                    'report_type': report_info.get('report_type'),
                    'project_name': report_info.get('project_name'),
                    'report_date': report_info.get('report_date'),
                    'reporter': report_info.get('reporter'),
                    'generated_at': time_result.get('timestamp', '')
                },
                'records': [],
                'summary': {},
                'metadata': report_info
            }
            
            # 根據報表類型獲取對應資料
            report_type = report_info.get('report_type')
            if report_type == 'daily':
                report_data['records'] = self._get_daily_records(report_id)
                report_data['daily_records'] = report_data['records']
            elif report_type == 'weekly':
                report_data['records'] = self._get_weekly_records(report_id)
                report_data['weekly_records'] = report_data['records']
            elif report_type == 'monthly':
                report_data['records'] = self._get_monthly_records(report_id)
                report_data['monthly_records'] = report_data['records']
            
            # 計算摘要資料
            report_data['summary'] = self._calculate_summary(report_data['records'])
            
            return report_data
            
        except Exception as e:
            return None
    
    def _get_daily_records(self, report_id: str) -> List[Dict[str, Any]]:
        """獲取日報記錄 - 使用MCP工具"""
        try:
            db_result = self.mcp_registry.call_tool('database_manager', {
                'operation': 'get_daily_records',
                'params': {'report_id': report_id}
            })
            
            if db_result.get('success'):
                return db_result.get('result', [])
            else:
                return []
        except Exception as e:
            return []
    
    def _get_weekly_records(self, report_id: str) -> List[Dict[str, Any]]:
        """獲取週報記錄 - 使用MCP工具"""
        try:
            db_result = self.mcp_registry.call_tool('database_manager', {
                'operation': 'get_weekly_records',
                'params': {'report_id': report_id}
            })
            
            if db_result.get('success'):
                return db_result.get('result', [])
            else:
                return []
        except Exception as e:
            return []
    
    def _get_monthly_records(self, report_id: str) -> List[Dict[str, Any]]:
        """獲取月報記錄 - 使用MCP工具"""
        try:
            db_result = self.mcp_registry.call_tool('database_manager', {
                'operation': 'get_monthly_records',
                'params': {'report_id': report_id}
            })
            
            if db_result.get('success'):
                return db_result.get('result', [])
            else:
                return []
        except Exception as e:
            return []
    
    def _get_original_file_structure(self, report_id: str) -> Dict[str, Any]:
        """獲取原始檔案結構 - 使用MCP工具"""
        try:
            db_result = self.mcp_registry.call_tool('database_manager', {
                'operation': 'get_file_structure_snapshot',
                'params': {'report_id': report_id}
            })
            
            if db_result.get('success'):
                return db_result.get('result', {})
            else:
                return {}
        except Exception as e:
            return {}
    
    def _select_template(self, template_type: str, original_structure: Dict[str, Any]) -> str:
        """選擇適當的範本 - 使用MCP工具"""
        try:
            # 從資料庫獲取範本資訊
            db_result = self.mcp_registry.call_tool('database_manager', {
                'operation': 'get_report_metadata',
                'params': {'report_type': template_type}
            })
            
            if db_result.get('success'):
                metadata = db_result.get('result', {})
                template_path = metadata.get('template_path')
                
                if template_path:
                    # 檢查範本檔案是否存在
                    file_check = self.mcp_registry.call_tool('file_operations', {
                        'operation': 'exists',
                        'path': template_path
                    })
                    
                    if file_check.get('success') and file_check.get('exists'):
                        return template_path
            
            # 如果無法從資料庫獲取或檔案不存在，使用預設範本
            template_mapping = {
                'daily': 'daily_template.xlsx',
                'weekly': 'weekly_template.xlsx', 
                'monthly': 'monthly_template.xlsx'
            }
            
            template_name = template_mapping.get(template_type)
            if template_name:
                file_check = self.mcp_registry.call_tool('file_operations', {
                    'operation': 'check_file_exists',
                    'file_path': f'templates/{template_name}'
                })
                
                if file_check.get('exists'):
                    return file_check.get('full_path')
            
            # 如果標準範本不存在，創建臨時範本
            return self._create_temporary_template(template_type, original_structure)
            
        except Exception as e:
            return self._create_temporary_template(template_type, original_structure)
    
    def _load_template_structure(self, template_path: str) -> Dict[str, Any]:
        """載入範本結構 - 使用MCP工具"""
        try:
            # 使用MCP Excel工具載入範本結構
            excel_result = self.mcp_registry.call_tool('excel_operations', {
                'operation': 'extract_template_structure',
                'file_path': template_path
            })
            return excel_result.get('structure', {})
        except:
            return {}
    
    def _compare_with_template(self, original_structure: Dict[str, Any], 
                             template_structure: Dict[str, Any]) -> Dict[str, Any]:
        """比較原始結構與範本格式 - 使用MCP工具"""
        return self.mcp_registry.call_tool('format_comparator_mcp', {
            'original_structure': original_structure,
            'template_structure': template_structure
        })
    
    def _generate_standard_output(self, template_path: str, report_data: Dict[str, Any], 
                                output_path: str) -> str:
        """生成標準輸出（格式匹配時）- 使用MCP工具"""
        try:
            # 使用MCP Excel工具生成標準輸出
            excel_result = self.mcp_registry.call_tool('excel_operations', {
                'operation': 'generate_standard_output',
                'template_path': template_path,
                'report_data': report_data,
                'output_path': output_path
            })
            
            if excel_result.get('success'):
                return excel_result.get('output_file')
            else:
                raise Exception(excel_result.get('error', '生成標準輸出失敗'))
            
        except Exception as e:
            raise Exception(f'生成標準輸出失敗: {e}')
    
    def _generate_adaptive_output(self, template_path: str, report_data: Dict[str, Any],
                                original_structure: Dict[str, Any], 
                                format_comparison: Dict[str, Any], 
                                output_path: str) -> str:
        """生成適應性輸出（格式不匹配時）- 使用MCP工具"""
        try:
            # 使用自適應插入器調整範本
            adapter_result = self.mcp_registry.call_tool('adaptive_table_inserter_mcp', {
                'template_path': template_path,
                'report_data': report_data,
                'original_structure': original_structure
            })
            
            if not adapter_result.get('success'):
                raise Exception(adapter_result.get('error', '適應性調整失敗'))
            
            adapted_template = adapter_result.get('adapted_template')
            
            # 應用動態插入處理
            if format_comparison.get('differences'):
                dynamic_result = self.mcp_registry.call_tool('dynamic_inserter', {
                    'report_data': report_data,
                    'template_structure': self._load_template_structure(adapted_template),
                    'differences': format_comparison['differences']
                })
                processed_data = dynamic_result.get('processed_data', report_data)
            else:
                processed_data = report_data
            
            # 生成最終輸出
            excel_result = self.mcp_registry.call_tool('excel_operations', {
                'operation': 'generate_adaptive_output',
                'template_path': adapted_template,
                'report_data': processed_data,
                'output_path': output_path
            })
            
            if excel_result.get('success'):
                # 清理臨時檔案
                if adapted_template != template_path:
                    self.mcp_registry.call_tool('file_operations', {
                        'operation': 'delete_file',
                        'file_path': adapted_template
                    })
                
                return excel_result.get('output_file')
            else:
                raise Exception(excel_result.get('error', '生成適應性輸出失敗'))
            
        except Exception as e:
            raise Exception(f'生成適應性輸出失敗: {e}')
    
    def _calculate_summary(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        """計算摘要資料 - 使用MCP工具"""
        if not records:
            return {}
        
        # 使用MCP數據分析工具計算摘要
        analysis_result = self.mcp_registry.call_tool('data_analysis', {
            'operation': 'calculate_summary',
            'data': records
        })
        
        return analysis_result.get('summary', {})
    
    def _create_temporary_template(self, template_type: str, original_structure: Dict[str, Any]) -> str:
        """創建臨時範本 - 使用MCP工具"""
        # 使用MCP Excel工具創建臨時範本
        excel_result = self.mcp_registry.call_tool('excel_operations', {
            'operation': 'create_temporary_template',
            'template_type': template_type,
            'original_structure': original_structure
        })
        
        return excel_result.get('template_path', f'temp_{template_type}_template.xlsx')
    
    def _log_processing_result(self, report_id: str, format_comparison: Dict[str, Any], 
                             output_file: str):
        """記錄處理結果 - 使用MCP工具"""
        try:
            # 使用MCP時間工具獲取當前時間
            time_result = self.mcp_registry.call_tool('datetime_utils', {
                'operation': 'get_current_iso_time'
            })
            
            log_data = {
                'report_id': report_id,
                'processed_at': time_result.get('timestamp', ''),
                'format_matched': format_comparison['format_matched'],
                'differences_count': len(format_comparison.get('differences', [])),
                'output_file': output_file,
                'success': True
            }
            
            # 使用MCP日誌工具記錄
            self.mcp_registry.call_tool('logging', {
                'operation': 'log_processing_result',
                'log_data': log_data
            })
            
        except Exception as e:
            # 使用MCP日誌工具記錄錯誤
            self.mcp_registry.call_tool('logging', {
                'operation': 'log_error',
                'error_message': f'記錄處理結果失敗: {e}'
            })
    
    def _generate_processing_summary(self, format_comparison: Dict[str, Any]) -> Dict[str, Any]:
        """生成處理摘要"""
        return {
            'format_matched': format_comparison['format_matched'],
            'total_differences': len(format_comparison.get('differences', [])),
            'missing_fields': len(format_comparison.get('missing_fields', [])),
            'extra_fields': len(format_comparison.get('extra_fields', [])),
            'adaptations_applied': not format_comparison['format_matched']
        }