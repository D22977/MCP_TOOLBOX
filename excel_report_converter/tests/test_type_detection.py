#!/usr/bin/env python3
"""
測試類型識別修正
"""

import sys
sys.path.append('src')

from supervision_report_processor_v2 import SupervisionReportProcessorV2

def test_type_detection():
    """測試類型識別"""
    
    processor = SupervisionReportProcessorV2()
    
    test_files = [
        "file_convert/監造日周月報表/監造日報表/2023-11-01~2023-11-30(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
        "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    ]
    
    print(f"🔍 測試類型識別修正...")
    print("=" * 80)
    
    for file_path in test_files:
        filename = file_path.split('/')[-1]
        detected_type = processor._determine_supervision_type(file_path)
        
        print(f"📄 檔案: {filename}")
        print(f"   路徑: {file_path}")
        print(f"   識別類型: {detected_type}")
        print(f"   預期類型: {'監造日報' if '監造' in file_path else '營造日報'}")
        print(f"   正確: {'✅' if ('監造' in detected_type and '監造' in file_path) or ('營造' in detected_type and '營造' in file_path) else '❌'}")
        print("-" * 60)

if __name__ == '__main__':
    test_type_detection()