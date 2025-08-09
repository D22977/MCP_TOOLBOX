"""
動態插入處理器
當輸入格式與範本不匹配時，自動調整和插入缺失的欄位
"""

from typing import Dict, List, Any, Tuple
import json
import copy

from database.models import DatabaseManager, FormatDifference


class DynamicInserter:
    """動態插入處理器"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.difference_model = FormatDifference(db_manager)
    
    def process_format_differences(self, input_data: Dict[str, Any], template: Dict[str, Any], 
                                 differences: List[Dict[str, Any]]) -> Dict[str, Any]:
        """處理格式差異，返回調整後的資料"""
        processed_data = copy.deepcopy(input_data)
        insertion_actions = []
        
        try:
            # 處理缺失欄位
            missing_fields = [diff for diff in differences if diff.get('type') == 'missing_field']
            if missing_fields:
                processed_data, missing_actions = self.insert_missing_fields(processed_data, template, missing_fields)
                insertion_actions.extend(missing_actions)
            
            # 處理額外欄位
            extra_fields = [diff for diff in differences if diff.get('type') == 'extra_field']
            if extra_fields:
                processed_data, extra_actions = self.handle_extra_fields(processed_data, extra_fields)
                insertion_actions.extend(extra_actions)
            
            # 調整欄位位置
            position_changes = [diff for diff in differences if diff.get('type') == 'position_change']
            if position_changes:
                processed_data, position_actions = self.adjust_field_positions(processed_data, template, position_changes)
                insertion_actions.extend(position_actions)
            
            # 記錄插入操作
            processed_data['insertion_metadata'] = {
                'total_actions': len(insertion_actions),
                'actions': insertion_actions,
                'processed_at': self._get_current_timestamp()
            }
            
            return processed_data
            
        except Exception as e:
            raise Exception(f"動態插入處理失敗: {str(e)}")
    
    def insert_missing_fields(self, data: Dict[str, Any], template: Dict[str, Any], 
                            missing_fields: List[Dict[str, Any]]) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """插入缺失欄位"""
        actions = []
        
        for missing_field in missing_fields:
            field_name = missing_field.get('field_name')
            expected_position = missing_field.get('expected_position')
            
            if not expected_position:
                continue
            
            # 解析位置 (例如: "B2" -> column=B, row=2)
            column, row = self._parse_cell_position(expected_position)
            
            # 尋找合適的工作表插入
            target_sheet = self._find_target_sheet(data, template, field_name)
            if target_sheet is None:
                continue
            
            # 插入欄位標題
            if expected_position not in target_sheet.get('cell_data', {}):
                target_sheet['cell_data'][expected_position] = {
                    'value': field_name,
                    'font': self._get_default_header_style()['font'],
                    'fill': self._get_default_header_style()['fill'],
                    'border': self._get_default_header_style()['border'],
                    'alignment': self._get_default_header_style()['alignment'],
                    'inserted': True  # 標記為插入的欄位
                }
                
                actions.append({
                    'action': 'insert_field',
                    'field_name': field_name,
                    'position': expected_position,
                    'sheet': target_sheet.get('sheet_name'),
                    'reason': f"根據範本插入缺失欄位 '{field_name}'"
                })
        
        return data, actions
    
    def handle_extra_fields(self, data: Dict[str, Any], extra_fields: List[Dict[str, Any]]) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """處理額外欄位"""
        actions = []
        
        for extra_field in extra_fields:
            field_name = extra_field.get('field_name')
            actual_position = extra_field.get('actual_position')
            
            # 策略：保留額外欄位但標記為非標準
            target_sheet = self._find_sheet_by_position(data, actual_position)
            if target_sheet and actual_position in target_sheet.get('cell_data', {}):
                target_sheet['cell_data'][actual_position]['extra_field'] = True
                
                actions.append({
                    'action': 'mark_extra_field',
                    'field_name': field_name,
                    'position': actual_position,
                    'sheet': target_sheet.get('sheet_name'),
                    'reason': f"標記額外欄位 '{field_name}' 為非標準欄位"
                })
        
        return data, actions
    
    def adjust_field_positions(self, data: Dict[str, Any], template: Dict[str, Any], 
                             position_changes: List[Dict[str, Any]]) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """調整欄位位置"""
        actions = []
        
        for position_change in position_changes:
            field_name = position_change.get('field_name')
            expected_position = position_change.get('expected_position')
            actual_position = position_change.get('actual_position')
            
            if not expected_position or not actual_position:
                continue
            
            # 尋找包含該欄位的工作表
            target_sheet = self._find_sheet_by_position(data, actual_position)
            if target_sheet is None:
                continue
            
            # 記錄位置調整（不實際移動，只記錄差異）
            cell_data = target_sheet.get('cell_data', {})
            if actual_position in cell_data:
                cell_data[actual_position]['position_adjusted'] = {
                    'original_position': actual_position,
                    'expected_position': expected_position,
                    'field_name': field_name
                }
                
                actions.append({
                    'action': 'record_position_change',
                    'field_name': field_name,
                    'expected_position': expected_position,
                    'actual_position': actual_position,
                    'sheet': target_sheet.get('sheet_name'),
                    'reason': f"記錄欄位 '{field_name}' 位置差異"
                })
        
        return data, actions
    
    def record_insertion_actions(self, source_file_id: int, template_id: int, actions: List[Dict[str, Any]]) -> List[int]:
        """記錄插入操作到資料庫"""
        action_ids = []
        
        for action in actions:
            action_data = {
                'source_file_id': source_file_id,
                'template_id': template_id,
                'difference_type': action.get('action'),
                'field_name': action.get('field_name'),
                'expected_position': action.get('expected_position'),
                'actual_position': action.get('actual_position') or action.get('position'),
                'action_taken': action.get('action')
            }
            
            action_id = self.difference_model.create(action_data)
            action_ids.append(action_id)
        
        return action_ids
    
    def _find_target_sheet(self, data: Dict[str, Any], template: Dict[str, Any], field_name: str) -> Dict[str, Any]:
        """尋找插入欄位的目標工作表"""
        # 從範本中找到該欄位應該在哪個工作表
        template_structure = template.get('template_structure', {})
        if isinstance(template_structure, str):
            template_structure = json.loads(template_structure)
        
        target_sheet_name = None
        for sheet in template_structure.get('sheets', []):
            field_positions = sheet.get('field_positions', {})
            if field_name in field_positions:
                target_sheet_name = sheet.get('sheet_name')
                break
        
        if not target_sheet_name:
            # 如果範本中沒有找到，使用第一個非封面工作表
            for sheet in data.get('sheets', []):
                if not sheet.get('is_cover', False):
                    return sheet
            return None
        
        # 在輸入資料中尋找對應的工作表
        for sheet in data.get('sheets', []):
            if sheet.get('sheet_name') == target_sheet_name:
                return sheet
        
        # 如果沒找到對應名稱的工作表，使用第一個非封面工作表
        for sheet in data.get('sheets', []):
            if not sheet.get('is_cover', False):
                return sheet
        
        return None
    
    def _find_sheet_by_position(self, data: Dict[str, Any], position: str) -> Dict[str, Any]:
        """根據位置尋找工作表"""
        for sheet in data.get('sheets', []):
            cell_data = sheet.get('cell_data', {})
            if position in cell_data:
                return sheet
        return None
    
    def _parse_cell_position(self, position: str) -> Tuple[str, int]:
        """解析儲存格位置"""
        import re
        match = re.match(r'([A-Z]+)(\d+)', position)
        if match:
            return match.group(1), int(match.group(2))
        return '', 0
    
    def _get_default_header_style(self) -> Dict[str, Any]:
        """獲取預設標題樣式"""
        return {
            'font': {
                'name': 'Arial',
                'size': 11,
                'bold': True,
                'italic': False,
                'underline': None,
                'color': '000000'
            },
            'fill': {
                'pattern_type': 'solid',
                'fg_color': 'E0E0E0',
                'bg_color': None
            },
            'border': {
                'top': 'thin',
                'bottom': 'thin',
                'left': 'thin',
                'right': 'thin'
            },
            'alignment': {
                'horizontal': 'center',
                'vertical': 'center',
                'wrap_text': False
            }
        }
    
    def _get_current_timestamp(self) -> str:
        """獲取當前時間戳"""
        from datetime import datetime
        return datetime.now().isoformat()