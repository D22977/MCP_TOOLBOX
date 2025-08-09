"""
格式比對引擎
比較輸入檔案與範本的格式差異，識別需要調整的部分
"""

from typing import Dict, List, Any, Tuple
import json

from database.models import DatabaseManager, FormatDifference


class FormatComparator:
    """格式比對引擎"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.difference_model = FormatDifference(db_manager)
    
    def compare_with_template(self, input_data: Dict[str, Any], template: Dict[str, Any]) -> Dict[str, Any]:
        """比較輸入資料與範本格式"""
        comparison_result = {
            'format_matched': True,
            'differences': [],
            'missing_fields': [],
            'extra_fields': [],
            'position_changes': [],
            'summary': {
                'total_differences': 0,
                'critical_differences': 0,
                'minor_differences': 0
            }
        }
        
        try:
            # 獲取範本和輸入的欄位資訊
            template_fields = self._extract_template_fields(template)
            input_fields = self._extract_input_fields(input_data)
            
            # 檢測缺失欄位
            missing_fields = self.detect_missing_fields(input_fields, template_fields)
            comparison_result['missing_fields'] = missing_fields
            
            # 檢測額外欄位
            extra_fields = self.detect_extra_fields(input_fields, template_fields)
            comparison_result['extra_fields'] = extra_fields
            
            # 檢測位置變更
            position_changes = self.detect_position_changes(input_fields, template_fields)
            comparison_result['position_changes'] = position_changes
            
            # 彙總差異
            all_differences = missing_fields + extra_fields + position_changes
            comparison_result['differences'] = all_differences
            comparison_result['summary']['total_differences'] = len(all_differences)
            
            # 判斷是否完全匹配
            if all_differences:
                comparison_result['format_matched'] = False
                
                # 分類差異嚴重程度
                for diff in all_differences:
                    if diff.get('severity') == 'critical':
                        comparison_result['summary']['critical_differences'] += 1
                    else:
                        comparison_result['summary']['minor_differences'] += 1
            
            return comparison_result
            
        except Exception as e:
            raise Exception(f"格式比對失敗: {str(e)}")
    
    def detect_missing_fields(self, input_fields: Dict[str, Any], template_fields: Dict[str, Any]) -> List[Dict[str, Any]]:
        """檢測缺失欄位"""
        missing_fields = []
        
        for field_name, template_info in template_fields.items():
            if field_name not in input_fields:
                missing_fields.append({
                    'type': 'missing_field',
                    'field_name': field_name,
                    'expected_position': template_info.get('position'),
                    'actual_position': None,
                    'severity': self._get_field_severity(field_name),
                    'description': f"範本中的欄位 '{field_name}' 在輸入檔案中未找到"
                })
        
        return missing_fields
    
    def detect_extra_fields(self, input_fields: Dict[str, Any], template_fields: Dict[str, Any]) -> List[Dict[str, Any]]:
        """檢測額外欄位"""
        extra_fields = []
        
        for field_name, input_info in input_fields.items():
            if field_name not in template_fields:
                extra_fields.append({
                    'type': 'extra_field',
                    'field_name': field_name,
                    'expected_position': None,
                    'actual_position': input_info.get('position'),
                    'severity': 'minor',  # 額外欄位通常不是關鍵問題
                    'description': f"輸入檔案中的欄位 '{field_name}' 在範本中未定義"
                })
        
        return extra_fields
    
    def detect_position_changes(self, input_fields: Dict[str, Any], template_fields: Dict[str, Any]) -> List[Dict[str, Any]]:
        """檢測位置變更"""
        position_changes = []
        
        for field_name in set(input_fields.keys()) & set(template_fields.keys()):
            input_pos = input_fields[field_name].get('position')
            template_pos = template_fields[field_name].get('position')
            
            if input_pos != template_pos:
                position_changes.append({
                    'type': 'position_change',
                    'field_name': field_name,
                    'expected_position': template_pos,
                    'actual_position': input_pos,
                    'severity': self._get_field_severity(field_name),
                    'description': f"欄位 '{field_name}' 位置從 {template_pos} 變更為 {input_pos}"
                })
        
        return position_changes
    
    def record_differences(self, source_file_id: int, template_id: int, differences: List[Dict[str, Any]]) -> List[int]:
        """記錄格式差異到資料庫"""
        difference_ids = []
        
        for diff in differences:
            diff_data = {
                'source_file_id': source_file_id,
                'template_id': template_id,
                'difference_type': diff.get('type'),
                'field_name': diff.get('field_name'),
                'expected_position': diff.get('expected_position'),
                'actual_position': diff.get('actual_position'),
                'action_taken': 'detected'  # 初始狀態
            }
            
            diff_id = self.difference_model.create(diff_data)
            difference_ids.append(diff_id)
        
        return difference_ids
    
    def _extract_template_fields(self, template: Dict[str, Any]) -> Dict[str, Any]:
        """從範本中擷取欄位資訊"""
        fields = {}
        
        template_structure = template.get('template_structure', {})
        if isinstance(template_structure, str):
            template_structure = json.loads(template_structure)
        
        for sheet in template_structure.get('sheets', []):
            if not sheet.get('is_cover', False):  # 跳過封面
                field_positions = sheet.get('field_positions', {})
                for field_name, position in field_positions.items():
                    fields[field_name] = {
                        'position': position,
                        'sheet': sheet.get('sheet_name'),
                        'sheet_index': sheet.get('sheet_index')
                    }
        
        return fields
    
    def _extract_input_fields(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """從輸入資料中擷取欄位資訊"""
        fields = {}
        
        for sheet in input_data.get('sheets', []):
            if not sheet.get('is_cover', False):  # 跳過封面
                cell_data = sheet.get('cell_data', {})
                for cell_ref, cell_info in cell_data.items():
                    cell_value = cell_info.get('value', '').strip()
                    if self._is_field_header(cell_value):
                        fields[cell_value] = {
                            'position': cell_ref,
                            'sheet': sheet.get('sheet_name'),
                            'sheet_index': sheet.get('sheet_index')
                        }
        
        return fields
    
    def _is_field_header(self, cell_value: str) -> bool:
        """判斷儲存格是否為欄位標題"""
        if not cell_value or len(cell_value.strip()) == 0:
            return False
        
        # 常見的欄位標題關鍵字
        field_keywords = [
            '日期', '時間', '姓名', '名稱', '編號', '代碼',
            '金額', '數量', '單價', '總價', '費用', '成本',
            '地址', '電話', '郵件', '備註', '說明', '描述',
            '狀態', '類型', '分類', '等級', '優先級',
            '填報', '負責', '工地', '工程', '項目', '進度'
        ]
        
        cell_value_clean = cell_value.strip().replace(':', '').replace('：', '')
        
        # 檢查是否包含關鍵字
        for keyword in field_keywords:
            if keyword in cell_value_clean:
                return True
        
        # 檢查是否為短文字（可能是標題）
        if len(cell_value_clean) <= 10 and not cell_value_clean.isdigit():
            return True
        
        return False
    
    def _get_field_severity(self, field_name: str) -> str:
        """獲取欄位的重要程度"""
        critical_fields = [
            '填報日期', '完工日期', '實際花費',
            '填報人員', '工地負責人', '報表日期'
        ]
        
        for critical_field in critical_fields:
            if critical_field in field_name:
                return 'critical'
        
        return 'minor'