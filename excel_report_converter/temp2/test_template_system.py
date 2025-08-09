"""
測試範本管理系統
"""

import sys
import os

# 添加 src 目錄到 Python 路徑
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')
sys.path.insert(0, src_dir)

from database.models import DatabaseManager
from template_engine.template_manager import TemplateManager
from template_engine.format_comparator import FormatComparator
from template_engine.dynamic_inserter import DynamicInserter


def test_template_system():
    """測試範本管理系統"""
    print("=== 測試範本管理系統 ===")
    
    # 初始化
    db_manager = DatabaseManager("excel_reports.db")
    template_manager = TemplateManager(db_manager)
    format_comparator = FormatComparator(db_manager)
    dynamic_inserter = DynamicInserter(db_manager)
    
    print("✓ 系統初始化成功")
    
    # 測試範本管理
    print("\n--- 測試範本管理 ---")
    templates = template_manager.get_all_templates()
    print(f"目前範本數量: {len(templates)}")
    
    # 測試格式比對
    print("\n--- 測試格式比對引擎 ---")
    
    # 模擬輸入資料
    mock_input_data = {
        'sheets': [{
            'sheet_name': 'Sheet1',
            'sheet_index': 0,
            'is_cover': False,
            'cell_data': {
                'A1': {'value': '填報日期'},
                'B1': {'value': '完工日期'},
                'C1': {'value': '實際花費'},
                'D1': {'value': '額外欄位'}  # 這是範本中沒有的
            }
        }]
    }
    
    # 模擬範本資料
    mock_template = {
        'template_structure': {
            'sheets': [{
                'sheet_name': 'Sheet1',
                'sheet_index': 0,
                'is_cover': False,
                'field_positions': {
                    '填報日期': 'A1',
                    '完工日期': 'B1',
                    '實際花費': 'C1',
                    '工地負責人': 'E1'  # 這是輸入中沒有的
                }
            }]
        }
    }
    
    # 執行格式比對
    comparison_result = format_comparator.compare_with_template(mock_input_data, mock_template)
    print(f"格式匹配: {comparison_result['format_matched']}")
    print(f"總差異數: {comparison_result['summary']['total_differences']}")
    print(f"缺失欄位: {len(comparison_result['missing_fields'])}")
    print(f"額外欄位: {len(comparison_result['extra_fields'])}")
    
    # 測試動態插入
    print("\n--- 測試動態插入處理器 ---")
    if comparison_result['differences']:
        processed_data = dynamic_inserter.process_format_differences(
            mock_input_data, mock_template, comparison_result['differences']
        )
        
        insertion_metadata = processed_data.get('insertion_metadata', {})
        print(f"執行操作數: {insertion_metadata.get('total_actions', 0)}")
        
        for action in insertion_metadata.get('actions', []):
            print(f"  - {action.get('action')}: {action.get('field_name')} at {action.get('position')}")
    
    print("\n=== 測試完成 ===")


if __name__ == "__main__":
    test_template_system()