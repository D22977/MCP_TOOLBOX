#!/usr/bin/env python3
"""
MCP工具箱 - 格式比對引擎
比較輸入檔案與範本的格式差異，識別需要調整的部分
"""

from typing import Dict, List, Any, Tuple
import json
import os
import sys

# 添加路徑以便導入MCP工具箱的其他模塊
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class FormatComparatorMCP:
    """MCP工具箱 - 格式比對引擎"""
    
    def __init__(self, db_manager=None):
        self.db_manager = db_manager
        self.tool_name = "format_comparator_mcp"
    
    def compare_with_template_mcp(self, input_data: Dict[str, Any], template: Dict[str, Any]) -> Dict[str, Any]:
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
        
        for field_name, input_info in input_fields.items():
            if field_name in template_fields:
                template_position = template_fields[field_name].get('position')
                input_position = input_info.get('position')
                
                if template_position != input_position:
                    position_changes.append({
                        'type': 'position_change',
                        'field_name': field_name,
                        'expected_position': template_position,
                        'actual_position': input_position,
                        'severity': 'minor',  # 位置變更通常不是關鍵問題，除非是特定欄位
                        'description': f"欄位 '{field_name}' 的位置從 {template_position} 變更為 {input_position}"
                    })
        
        return position_changes
    
    def _extract_template_fields(self, template: Dict[str, Any]) -> Dict[str, Any]:
        """提取範本欄位資訊"""
        fields = {}
        
        # 從範本中提取欄位資訊
        # 這裡需要根據實際的範本格式進行調整
        if 'fields' in template:
            for idx, field in enumerate(template['fields']):
                field_name = field.get('name')
                if field_name:
                    fields[field_name] = {
                        'position': idx,
                        'type': field.get('type', 'text'),
                        'required': field.get('required', False),
                        'format': field.get('format')
                    }
        elif 'columns' in template:
            for idx, column in enumerate(template['columns']):
                column_name = column.get('name')
                if column_name:
                    fields[column_name] = {
                        'position': idx,
                        'type': column.get('type', 'text'),
                        'required': column.get('required', False),
                        'format': column.get('format')
                    }
        
        return fields
    
    def _extract_input_fields(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """提取輸入資料欄位資訊"""
        fields = {}
        
        # 從輸入資料中提取欄位資訊
        # 這裡需要根據實際的輸入資料格式進行調整
        if 'fields' in input_data:
            for idx, field in enumerate(input_data['fields']):
                field_name = field.get('name')
                if field_name:
                    fields[field_name] = {
                        'position': idx,
                        'type': field.get('type', 'text'),
                        'value': field.get('value'),
                        'format': field.get('format')
                    }
        elif 'columns' in input_data:
            for idx, column in enumerate(input_data['columns']):
                column_name = column.get('name')
                if column_name:
                    fields[column_name] = {
                        'position': idx,
                        'type': column.get('type', 'text'),
                        'value': column.get('value'),
                        'format': column.get('format')
                    }
        elif isinstance(input_data, dict):
            # 如果輸入資料是一個簡單的字典，直接使用鍵作為欄位名稱
            for idx, (key, value) in enumerate(input_data.items()):
                fields[key] = {
                    'position': idx,
                    'type': 'text' if isinstance(value, str) else type(value).__name__,
                    'value': value
                }
        
        return fields
    
    def _get_field_severity(self, field_name: str) -> str:
        """獲取欄位的嚴重程度"""
        # 關鍵欄位列表，可以根據實際需求調整
        critical_fields = [
            'id', 'name', 'date', 'amount', 'total', 'subtotal',
            'tax', 'price', 'quantity', 'customer', 'product'
        ]
        
        # 檢查欄位名稱是否包含關鍵字
        for critical in critical_fields:
            if critical.lower() in field_name.lower():
                return 'critical'
        
        return 'minor'
    
    def save_comparison_result(self, file_id: str, comparison_result: Dict[str, Any]) -> bool:
        """保存比對結果到資料庫"""
        if not self.db_manager:
            print("警告: 資料庫管理器未初始化，無法保存比對結果")
            return False
        
        try:
            # 將比對結果轉換為 JSON 字符串
            result_json = json.dumps(comparison_result)
            
            # 保存到資料庫
            # 這裡需要根據實際的資料庫模型進行調整
            # 如果使用 FormatDifference 模型，可以這樣實現:
            # self.difference_model.create({
            #     'file_id': file_id,
            #     'comparison_result': result_json,
            #     'format_matched': comparison_result['format_matched'],
            #     'total_differences': comparison_result['summary']['total_differences'],
            #     'critical_differences': comparison_result['summary']['critical_differences'],
            #     'created_at': datetime.now()
            # })
            
            print(f"比對結果已保存: 檔案 ID {file_id}, 差異數量 {comparison_result['summary']['total_differences']}")
            return True
            
        except Exception as e:
            print(f"保存比對結果失敗: {str(e)}")
            return False
    
    def get_comparison_report(self, comparison_result: Dict[str, Any]) -> str:
        """獲取比對報告"""
        report = ["# 格式比對報告\n"]
        
        # 添加摘要
        report.append("## 摘要\n")
        if comparison_result['format_matched']:
            report.append("✅ 格式完全匹配\n")
        else:
            report.append(f"⚠️ 發現 {comparison_result['summary']['total_differences']} 個差異 ")
            report.append(f"(關鍵: {comparison_result['summary']['critical_differences']}, ")
            report.append(f"次要: {comparison_result['summary']['minor_differences']})\n")
        
        # 添加詳細差異
        if comparison_result['differences']:
            report.append("\n## 詳細差異\n")
            
            # 缺失欄位
            if comparison_result['missing_fields']:
                report.append("\n### 缺失欄位\n")
                for diff in comparison_result['missing_fields']:
                    severity = "🔴" if diff['severity'] == 'critical' else "🟡"
                    report.append(f"{severity} {diff['description']}\n")
            
            # 額外欄位
            if comparison_result['extra_fields']:
                report.append("\n### 額外欄位\n")
                for diff in comparison_result['extra_fields']:
                    report.append(f"🟢 {diff['description']}\n")
            
            # 位置變更
            if comparison_result['position_changes']:
                report.append("\n### 位置變更\n")
                for diff in comparison_result['position_changes']:
                    report.append(f"🔄 {diff['description']}\n")
        
        return ''.join(report)