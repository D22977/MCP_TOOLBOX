"""
簡化測試
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    print("測試導入...")
    from database.models import DatabaseManager
    print("✓ DatabaseManager 導入成功")
    
    from input_layer.file_identifier import FileTypeIdentifier
    print("✓ FileTypeIdentifier 導入成功")
    
    from input_layer.excel_parser import ExcelParser
    print("✓ ExcelParser 導入成功")
    
    from template_engine.template_manager import TemplateManager
    print("✓ TemplateManager 導入成功")
    
    # 測試基本功能
    print("\n測試基本功能...")
    db_manager = DatabaseManager("excel_reports.db")
    file_identifier = FileTypeIdentifier()
    excel_parser = ExcelParser()
    template_manager = TemplateManager(db_manager)
    
    print("✓ 所有組件初始化成功")
    
    # 測試檔案識別
    test_filename = "test_daily_write.xlsx"
    report_type = file_identifier.identify_report_type(test_filename)
    print(f"✓ 檔案類型識別: {report_type}")
    
    print("\n=== 所有測試通過 ===")
    
except Exception as e:
    print(f"✗ 錯誤: {str(e)}")
    import traceback
    traceback.print_exc()