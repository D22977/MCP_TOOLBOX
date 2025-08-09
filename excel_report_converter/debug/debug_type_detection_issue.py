#!/usr/bin/env python3
"""
調試類型識別問題
"""

import sys
sys.path.append('src')

from supervision_report_processor_v2 import SupervisionReportProcessorV2

def debug_type_detection():
    """調試類型識別問題"""
    
    processor = SupervisionReportProcessorV2()
    
    filename = "2023-11-01~2023-11-30(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    full_path = "file_convert/監造日周月報表/監造日報表/2023-11-01~2023-11-30(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    print(f"🔍 調試類型識別問題...")
    print("=" * 80)
    
    print(f"📄 檔案名稱: {filename}")
    print(f"📁 完整路徑: {full_path}")
    
    # 測試不同的輸入
    test_cases = [
        ("檔案名稱", filename),
        ("完整路徑", full_path)
    ]
    
    for case_name, test_input in test_cases:
        detected_type = processor._determine_supervision_type(test_input)
        print(f"\n🔍 {case_name}測試:")
        print(f"   輸入: {test_input}")
        print(f"   識別結果: {detected_type}")
        
        # 詳細分析
        filename_lower = test_input.lower()
        
        print(f"   分析:")
        print(f"     包含'營造': {'營造' in test_input}")
        print(f"     包含'construction': {'construction' in filename_lower}")
        print(f"     包含'_write': {'_write' in filename_lower}")
        print(f"     包含'/營造日周月報表/': {'/營造日周月報表/' in test_input}")
        print(f"     包含'/監造日周月報表/': {'/監造日周月報表/' in test_input}")
        print(f"     包含'監造': {'監造' in test_input}")
        print(f"     包含'supervision': {'supervision' in filename_lower}")
        print(f"     包含'_write'且'/監造': {'_write' in filename_lower and '/監造' in test_input}")

if __name__ == '__main__':
    debug_type_detection()