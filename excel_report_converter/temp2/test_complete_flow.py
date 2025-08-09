"""
測試完整的檔案處理流程
"""

import sys
import os

# 添加 src 目錄到 Python 路徑
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')
sys.path.insert(0, src_dir)

from database.models import DatabaseManager
from input_layer.file_identifier import FileTypeIdentifier
from input_layer.excel_parser import ExcelParser
from input_layer.snapshot_generator import SnapshotGenerator
from template_engine.template_manager import TemplateManager
from template_engine.format_comparator import FormatComparator
from template_engine.dynamic_inserter import DynamicInserter


def test_complete_flow():
    """測試完整的檔案處理流程"""
    print("=== 完整檔案處理流程測試 ===")
    
    # 初始化所有組件
    db_manager = DatabaseManager("excel_reports.db")
    file_identifier = FileTypeIdentifier()
    excel_parser = ExcelParser()
    snapshot_generator = SnapshotGenerator(db_manager)
    template_manager = TemplateManager(db_manager)
    format_comparator = FormatComparator(db_manager)
    dynamic_inserter = DynamicInserter(db_manager)
    
    print("✓ 所有組件初始化成功")
    
    # 測試檔案
    test_file = "data/test_daily_write.xlsx"
    
    if not os.path.exists(test_file):
        print(f"✗ 測試檔案不存在: {test_file}")
        return
    
    try:
        # Step 1: 檔案識別
        print("\n--- Step 1: 檔案識別 ---")
        validation = file_identifier.validate_file_format(test_file)
        if not validation['is_valid']:
            print(f"✗ 檔案驗證失敗: {validation['error_message']}")
            return
        
        report_type = file_identifier.identify_report_type(os.path.basename(test_file))
        print(f"✓ 檔案類型識別: {report_type}")
        
        # Step 2: Excel 解析
        print("\n--- Step 2: Excel 解析 ---")
        parsed_data = excel_parser.parse_excel_file(test_file)
        print(f"✓ 解析成功，工作表數: {parsed_data['total_sheets']}")
        
        # 擷取關鍵欄位
        key_fields = excel_parser.extract_key_fields(parsed_data['sheets'])
        print(f"✓ 關鍵欄位擷取: {len([k for k, v in key_fields.items() if v])}")
        
        # Step 3: 生成格式快照
        print("\n--- Step 3: 格式快照生成 ---")
        snapshot = snapshot_generator.generate_snapshot(parsed_data)
        print(f"✓ 快照生成成功，ID: {snapshot['snapshot_id'][:8]}")
        
        # 儲存快照
        snapshot_path = snapshot_generator.save_snapshot(snapshot)
        print(f"✓ 快照已儲存: {snapshot_path}")
        
        # Step 4: 範本匹配
        print("\n--- Step 4: 範本匹配 ---")
        template = template_manager.find_matching_template(report_type)
        if template:
            print(f"✓ 找到匹配範本: {template['template_name']}")
            
            # Step 5: 格式比對
            print("\n--- Step 5: 格式比對 ---")
            comparison_result = format_comparator.compare_with_template(parsed_data, template)
            print(f"✓ 格式比對完成")
            print(f"  - 格式匹配: {comparison_result['format_matched']}")
            print(f"  - 總差異數: {comparison_result['summary']['total_differences']}")
            print(f"  - 缺失欄位: {len(comparison_result['missing_fields'])}")
            print(f"  - 額外欄位: {len(comparison_result['extra_fields'])}")
            
            # Step 6: 動態調整
            if not comparison_result['format_matched']:
                print("\n--- Step 6: 動態格式調整 ---")
                adjusted_data = dynamic_inserter.process_format_differences(
                    parsed_data, template, comparison_result['differences']
                )
                
                insertion_metadata = adjusted_data.get('insertion_metadata', {})
                print(f"✓ 動態調整完成")
                print(f"  - 執行操作數: {insertion_metadata.get('total_actions', 0)}")
                
                for action in insertion_metadata.get('actions', [])[:3]:  # 只顯示前3個
                    print(f"  - {action.get('action')}: {action.get('field_name')}")
        else:
            print("! 未找到匹配的範本")
        
        # Step 7: 摘要資訊
        print("\n--- Step 7: 處理摘要 ---")
        summary = excel_parser.get_sheet_summary(parsed_data['sheets'])
        print(f"✓ 處理摘要:")
        print(f"  - 總工作表數: {summary['total_sheets']}")
        print(f"  - 資料工作表: {summary['data_sheets']}")
        print(f"  - 封面工作表: {summary['cover_sheets']}")
        print(f"  - 總儲存格數: {summary['total_cells']}")
        
        print("\n=== 完整流程測試成功 ===")
        
    except Exception as e:
        print(f"✗ 處理過程中發生錯誤: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_complete_flow()