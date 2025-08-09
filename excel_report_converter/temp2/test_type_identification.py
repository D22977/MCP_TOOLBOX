#!/usr/bin/env python3
"""
測試監造報表類型識別
"""

import sys
sys.path.append('.')
sys.path.append('src')

from src.database.database_manager import DatabaseManager

def test_type_identification():
    """測試類型識別功能"""
    db_manager = DatabaseManager()
    
    # 測試檔案名稱
    test_files = [
        "2024-01-01~2024-01-31(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
        "2024-01-01~2024-01-31(i)_海軍馬祖基地指揮部住辦大樓新建工程_月報表.xlsx",
        "2024-01-01~2024-01-07(i)_海軍馬祖基地指揮部住辦大樓新建工程_週報表.xlsx",
        "file_convert/監造日周月報表/監造日報表/2024-01-01~2024-01-31(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
        "file_convert/監造日周月報表/監造週報表/2024-01-01~2024-01-07(i)_海軍馬祖基地指揮部住辦大樓新建工程_週報表.xlsx",
        "file_convert/監造日周月報表/監造月報表/2024-01-01~2024-01-31(i)_海軍馬祖基地指揮部住辦大樓新建工程_月報表.xlsx"
    ]
    
    print("🔍 測試監造報表類型識別")
    print("=" * 60)
    
    for filename in test_files:
        report_type = db_manager._determine_supervision_type(filename)
        print(f"📄 {filename}")
        print(f"   類型: {report_type}")
        print()

if __name__ == '__main__':
    test_type_identification()