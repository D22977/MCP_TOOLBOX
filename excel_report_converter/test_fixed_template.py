#!/usr/bin/env python3
"""
測試修正後的範本檔案
"""

from database_template_comparison import DatabaseTemplateComparison

def test_fixed_template():
    """測試修正後的範本"""
    
    comparator = DatabaseTemplateComparison()
    result = comparator.compare_file_with_database(
        'excel_report_converter/output/fixed_supervision_template.xlsx'
    )
    
    report = comparator.generate_comparison_report(result)
    print(report)
    
    # 儲存報告
    with open('excel_report_converter/output/fixed_template_comparison_report.txt', 'w', encoding='utf-8') as f:
        f.write(report)

if __name__ == '__main__':
    test_fixed_template()