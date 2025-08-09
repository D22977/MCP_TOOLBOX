#!/usr/bin/env python3
"""
測試範本清理器
"""

from src.template_converter.excel_template_cleaner import ExcelTemplateCleaner
from src.database.database_manager import DatabaseManager

def test_cleaner():
    print('🧪 測試Excel範本清理器')
    
    db_manager = DatabaseManager('excel_reports.db')
    cleaner = ExcelTemplateCleaner(db_manager)
    
    # 測試清理
    result = cleaner.clean_excel_to_template(
        'test_sample.xlsx',
        'templates/test_sample_clean_template.xlsx',
        'smart'
    )
    
    if 'error' not in result:
        print(f'✅ 清理成功!')
        cleared_ratio = result['cells_cleared'] / result['cells_total'] * 100
        print(f'📊 清空比例: {result["cells_cleared"]}/{result["cells_total"]} ({cleared_ratio:.1f}%)')
        
        # 顯示詳細結果
        for sheet in result['sheet_details']:
            print(f'📄 工作表 {sheet["sheet_name"]}:')
            print(f'  ✅ 保留固定內容: {sheet["cells_kept"]} 個')
            print(f'  🧹 清空變數內容: {sheet["cells_cleared"]} 個')
            
            if sheet['fixed_content_found']:
                print(f'  📋 保留的固定內容範例:')
                for item in sheet['fixed_content_found'][:5]:
                    print(f'    {item["address"]}: {item["value"]}')
    else:
        print(f'❌ 清理失敗: {result["error"]}')

if __name__ == '__main__':
    test_cleaner()