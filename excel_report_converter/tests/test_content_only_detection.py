#!/usr/bin/env python3
"""
測試純內容識別（無路徑資訊）
"""

import sys
import os
sys.path.append('src')

from supervision_report_processor_v2 import SupervisionReportProcessorV2

def test_content_only_detection():
    """測試純內容識別"""
    
    processor = SupervisionReportProcessorV2()
    
    test_files = [
        {
            'path': "file_convert/監造日周月報表/監造日報表/2023-11-01~2023-11-30(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
            'filename_only': "2023-11-01~2023-11-30(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
            'expected': '監造日報',
            'description': '監造日報表（僅檔名）'
        },
        {
            'path': "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
            'filename_only': "2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
            'expected': '營造日報',
            'description': '營造日報表（僅檔名）'
        }
    ]
    
    print("🔍 測試純內容識別（無路徑資訊）")
    print("=" * 60)
    
    for i, test_case in enumerate(test_files, 1):
        print(f"\n📄 測試 {i}: {test_case['description']}")
        print(f"   完整路徑: {test_case['path']}")
        print(f"   僅檔名: {test_case['filename_only']}")
        
        if os.path.exists(test_case['path']):
            # 測試僅用檔名的路徑識別（應該是未知）
            path_type = processor._determine_type_by_path(test_case['filename_only'])
            print(f"   路徑識別（僅檔名）: {path_type}")
            
            # 測試內容識別（應該能正確識別）
            content_type = processor._determine_type_by_content(test_case['path'])
            print(f"   內容識別: {content_type}")
            
            # 測試統一識別（應該依賴內容識別）
            unified_type = processor._determine_supervision_type(test_case['filename_only'], test_case['path'])
            print(f"   統一識別: {unified_type}")
            
            # 驗證結果
            is_correct = unified_type == test_case['expected']
            print(f"   預期結果: {test_case['expected']}")
            print(f"   識別正確: {'✅' if is_correct else '❌'}")
            
            # 分析識別依據
            if unified_type == test_case['expected']:
                if path_type == '未知' and content_type == test_case['expected']:
                    print(f"   🎯 成功依賴內容識別！")
                elif path_type == test_case['expected']:
                    print(f"   📁 依賴路徑識別")
            
        else:
            print(f"   ❌ 檔案不存在")
        
        print("-" * 50)

if __name__ == '__main__':
    test_content_only_detection()